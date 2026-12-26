--!nocheck
-- Every mech of the balance test, as plain tables. Runs in Lune.
local BuildRules = require("../../src/shared/BuildRules")
local LoadTestBuild = require("../../src/shared/LoadTestBuild")
local MechLayout = require("../../src/shared/MechLayout")
local StarterKit = require("../../src/shared/StarterKit")

local function starter(): { any }
	local build = {}
	for _, placed in StarterKit.build do
		if placed.id ~= "JunkCannon" then
			table.insert(build, table.clone(placed))
		end
	end
	return build
end
-- A starter mech with one more frame on its head and four guns of a kind, two on each side.
local function four(id: string): { any }
	local build = starter()
	table.insert(build, { id = "JunkFrame", parent = 4, cell = { x = -1, y = 3, z = 0 }, face = 1 })
	local top = #build
	table.insert(build, { id = id, parent = 4, cell = { x = 1, y = 2, z = 0 }, face = 4 })
	table.insert(build, { id = id, parent = 4, cell = { x = -2, y = 2, z = 0 }, face = 3, turn = 2 })
	table.insert(build, { id = id, parent = top, cell = { x = 1, y = 4, z = 0 }, face = 4 })
	table.insert(build, { id = id, parent = top, cell = { x = -2, y = 4, z = 0 }, face = 3, turn = 2 })
	return build
end
-- Four blades in front, one on each column of the chest.
local function saw(): { any }
	local build = starter()
	table.insert(build, { id = "JunkFrame", parent = 2, cell = { x = 1, y = 1, z = 0 }, face = 1 })
	local right = #build
	table.insert(build, { id = "JunkFrame", parent = 3, cell = { x = -3, y = 1, z = 0 }, face = 1 })
	local left = #build
	for _, spot in { { right, 2, 1 }, { left, -3, 1 }, { 4, 0, 1 }, { 4, -1, 1 } } do
		table.insert(
			build,
			{ id = "JunkBlade", parent = spot[1], cell = { x = spot[2], y = spot[3], z = -1 }, face = 5 }
		)
	end
	return build
end
-- The starter mech grown with frames, 20 studs each, on both sides or only on its right.
local function blob(count: number, lopsided: boolean): { any }
	local build = starter()
	local _, owner = MechLayout.cells(build)
	local queue, seen, at, added = { { x = -1, y = -1, z = 0 } }, { ["-1,-1,0"] = true }, 1, 0
	while queue[at] and added < count do
		local c = queue[at]
		for _, o in { { 2, 0, 0 }, { -2, 0, 0 }, { 0, 2, 0 }, { 0, 0, 2 }, { 0, 0, -2 } } do
			local cell = { x = c.x + o[1], y = c.y + o[2], z = c.z + o[3] }
			local key = `{cell.x},{cell.y},{cell.z}`
			local low = if lopsided then -1 else -10
			if
				seen[key]
				or cell.x < low
				or cell.x > (if lopsided then 19 else 10)
				or math.abs(cell.z) > 10
				or cell.y >= 20
			then
				continue
			end
			seen[key] = true
			table.insert(queue, cell)
			local free, cells = true, {}
			for dx = 0, 1 do
				for dy = 0, 1 do
					for dz = 0, 1 do
						local k = MechLayout.cellKey({ x = cell.x + dx, y = cell.y + dy, z = cell.z + dz })
						table.insert(cells, k)
						free = free and not owner[k]
					end
				end
			end
			if free and added < count then
				table.insert(build, { id = "JunkFrame", cell = cell, face = 1 })
				added += 1
				for _, k in cells do
					owner[k] = #build
				end
			end
		end
		at += 1
	end
	return (MechLayout.tidy(build))
end

local builds = { saw = saw(), full = LoadTestBuild(), huge = blob(230, false), lopsided = blob(150, true) }
builds.starter = table.clone(StarterKit.build)
-- The flyers of the flying test and the giants of the yard's test.
local Grades = require("../../src/shared/Grades")
for name, build in require("./flyers")(MechLayout, Grades) do
	if not string.find(name, "^grade") then
		builds[name] = build
	end
end
for name, build in require("./giants") do
	builds["yard" .. name] = build
end
-- The biggest that anyone may build, 33 cubes each way: a cross of frames on six legs, with a gun at each tip.
do
	local build = { { id = "JunkFrame", cell = { x = -1, y = 0, z = -1 }, face = 1, grid = 10 } }
	local function frame(x, y, z)
		table.insert(build, { id = "JunkFrame", cell = { x = x, y = y, z = z }, face = 1 })
	end
	for step = 1, 7 do
		for _, side in { 1, -1 } do
			frame(-1 + 2 * step * side, 0, -1)
			frame(-1, 0, -1 + 2 * step * side)
		end
	end
	for step = 1, 12 do
		frame(-1, 2 * step, -1)
	end
	for _, spot in { { -5, -1 }, { 4, -1 }, { -9, -1 }, { 8, -1 }, { -13, -1 }, { 12, -1 } } do
		table.insert(build, { id = "JunkLeg", cell = { x = spot[1], y = -1, z = spot[2] }, face = 2 })
	end
	table.insert(build, { id = "JunkCannon", cell = { x = 15, y = 0, z = -1 }, face = 4 })
	table.insert(build, { id = "JunkCannon", cell = { x = -16, y = 0, z = -1 }, face = 3 })
	table.insert(build, { id = "JunkMachineGun", cell = { x = 1, y = 24, z = -1 }, face = 4 })
	builds.cross = build
end
-- `huge` has no weapon, so the game turns it down for a match. This one has a cannon high up and two thrusters behind.
do
	local build = table.clone(builds.huge)
	local many = setmetatable({}, {
		__index = function()
			return 1000
		end,
	})
	local function add(id: string, high: boolean, faces: { number })
		local cells = {}
		for _, placed in builds.huge do
			if placed.id == "JunkFrame" then
				table.insert(cells, placed.cell)
			end
		end
		table.sort(cells, function(a, b)
			return if high then a.y > b.y else a.z > b.z
		end)
		for _, cell in cells do
			for _, face in faces do
				for _, off in { { 2, 0, 0 }, { -1, 0, 0 }, { 0, 2, 0 }, { 0, 0, -1 }, { 0, 0, 2 } } do
					local try = table.clone(build)
					table.insert(
						try,
						{
							id = id,
							cell = { x = cell.x + off[1], y = cell.y + off[2], z = cell.z + off[3] },
							face = face,
						}
					)
					if #BuildRules.problems(try, many) == 0 and #MechLayout.problems(try) == 0 then
						build = try
						return
					end
				end
			end
		end
		print("no room for", id)
	end
	add("JunkCannon", true, { 4, 3, 5 })
	add("JunkThruster", false, { 6, 5, 4, 3 })
	add("JunkThruster", false, { 6, 5, 4, 3 })
	builds.hugegun = build
end
local jobs = {}
for _, job in
	{ "MachineGun", "Cannon", "Railgun", "Scattergun", "Launcher", "Mortar", "Flak", "Missile", "Seeker", "Fist" }
do
	builds[job] = four(`Junk{job}`)
	table.insert(jobs, job)
end
-- Whether a player could build it, apart from what they own and the size limit.
local owned = setmetatable({}, {
	__index = function()
		return 1000
	end,
})
for name, build in builds do
	print(
		name,
		#build,
		"parts",
		BuildRules.power(build),
		"Power",
		table.concat(BuildRules.problems(build, owned), " / "),
		if #BuildRules.problems(build, owned) == 0 then table.concat(MechLayout.problems(build), " / ") else ""
	)
end
return builds
