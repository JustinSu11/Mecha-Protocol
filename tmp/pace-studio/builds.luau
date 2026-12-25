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
		table.concat(BuildRules.problems(build, owned), " / ")
	)
end
return builds
