--!nocheck
-- Every mech of the melee test, as plain tables. Runs in Lune.
local LoadTestBuild = require("../../src/shared/LoadTestBuild")
local MechLayout = require("../../src/shared/MechLayout")
local ReadyBuilds = require("../../src/shared/ReadyBuilds")
local StarterKit = require("../../src/shared/StarterKit")

local GRADES = {
	"Junk",
	"Salvage",
	"Street",
	"Riot",
	"Military",
	"Siege",
	"Warlord",
	"Colossus",
	"Cataclysm",
	"Extinction",
	"God",
	"Forbidden",
}

local function starter(): { any }
	local build = {}
	for _, placed in StarterKit.build do
		if placed.id ~= "JunkCannon" then
			table.insert(build, table.clone(placed))
		end
	end
	return build
end
-- A starter mech with one more frame on its head and four machine guns, two on each side.
local function guns(): { any }
	local build = starter()
	table.insert(build, { id = "JunkFrame", parent = 4, cell = { x = -1, y = 3, z = 0 }, face = 1 })
	local top, id = #build, "JunkMachineGun"
	table.insert(build, { id = id, parent = 4, cell = { x = 1, y = 2, z = 0 }, face = 4 })
	table.insert(build, { id = id, parent = 4, cell = { x = -2, y = 2, z = 0 }, face = 3, turn = 2 })
	table.insert(build, { id = id, parent = top, cell = { x = 1, y = 4, z = 0 }, face = 4 })
	table.insert(build, { id = id, parent = top, cell = { x = -2, y = 4, z = 0 }, face = 3, turn = 2 })
	return build
end
-- A starter mech with a long heavy arm on its left side only, and all four machine guns out there.
local function lopsided(): { any }
	local build = starter()
	local id = "JunkMachineGun"
	table.insert(build, { id = "JunkFrame", parent = 3, cell = { x = -4, y = -1, z = 0 }, face = 3 })
	local out = #build
	table.insert(build, { id = "JunkFrame", parent = out, cell = { x = -5, y = 1, z = 0 }, face = 1 })
	table.insert(build, { id = "JunkFrame", parent = #build, cell = { x = -5, y = 3, z = 0 }, face = 1 })
	local top = #build
	table.insert(build, { id = id, parent = out, cell = { x = -6, y = 0, z = 0 }, face = 3, turn = 2 })
	table.insert(build, { id = id, parent = out + 1, cell = { x = -6, y = 2, z = 0 }, face = 3, turn = 2 })
	table.insert(build, { id = id, parent = top, cell = { x = -6, y = 4, z = 0 }, face = 3, turn = 2 })
	table.insert(build, { id = id, parent = top, cell = { x = -4, y = 5, z = 0 }, face = 1 })
	return build
end
-- The 400-part mech without its outer cubes on top, and a cloaking part up there instead.
local function huge(): { any }
	local build, top, best = {}, nil, -math.huge
	for _, placed in LoadTestBuild() do
		if not (placed.id == "JunkCube" and placed.cell.y >= 4) then
			table.insert(build, placed)
			if placed.id == "JunkCube" and placed.cell.x == 0 and placed.cell.z == 0 and placed.cell.y > best then
				top, best = #build, placed.cell.y
			end
		end
	end
	table.insert(build, { id = "JunkCloak", parent = top, cell = { x = 0, y = best + 1, z = 0 }, face = 1 })
	return build
end
-- A copy of the build with `id` on the first free spot on top of it, the closest to its middle.
local function with(build: { any }, id: string): { any }
	local best, near = nil, math.huge
	for parent, holder in build do
		if not MechLayout.holds(holder.id) then
			continue
		end
		for x = -2, 1 do
			for y = 0, 6 do
				for z = -3, 3 do
					local try = table.clone(build)
					table.insert(
						try,
						{ id = id, parent = parent, cell = { x = x, y = y, z = z }, face = 1, paint = build[1].paint }
					)
					local isRead, problems = pcall(MechLayout.problems, try)
					if isRead and #problems == 0 then
						local at = MechLayout.place(try)[#try].position
						local far = math.abs(at.x) + math.abs(at.z) - at.y / 10
						if far < near then
							best, near = try, far
						end
					end
				end
			end
		end
	end
	assert(best, `no spot for {id}`)
	-- Joins every part to one it really touches.
	local tidy = MechLayout.tidy(best)
	assert(#tidy == #best, `{id} would come off`)
	return tidy
end

-- The same mech with four machine guns instead of its blades or arms, the strongest four guns of this grade up close, and
-- cubes on `tops`, so that it has about as much Power. `at` has the cells of the cubes that carry the guns, on the right.
local function gunned(build: { any }, at: { { number } }, tops: { { number } }): { any }
	local new, moved = {}, {}
	for index, placed in build do
		if placed.id ~= "JunkBlade" and placed.id ~= "JunkFist" then
			local copy = table.clone(placed)
			copy.parent = placed.parent and assert(moved[placed.parent], "held by a weapon")
			table.insert(new, copy)
			moved[index] = #new
		end
	end
	local function find(x: number, y: number, z: number): number?
		for index, placed in new do
			local wide = if string.find(placed.id, "Frame") then 1 else 0
			local cell = placed.cell
			local isIn = x >= cell.x and x <= cell.x + wide and y >= cell.y and y <= cell.y + wide
			if isIn and z >= cell.z - wide and z <= cell.z and MechLayout.holds(placed.id) then
				return index
			end
		end
		return nil
	end
	for _, cell in tops do
		local x, y, z = table.unpack(cell)
		local under = assert(find(x, y - 1, z), `nothing under {x} {y} {z}`)
		table.insert(new, { id = "CompactJunkCube", parent = under, cell = { x = x, y = y, z = z }, face = 1 })
	end
	for _, cell in at do
		local x, y, z = table.unpack(cell)
		-- On Gorilla the shoulders carry them, its fifth and sixth part.
		local right = assert(find(x, y, z) or 5, `nothing at {x} {y} {z}`)
		local left = assert(find(-1 - x, y, z) or 6, `nothing at {-1 - x} {y} {z}`)
		local id = "JunkMachineGun"
		table.insert(new, { id = id, parent = right, cell = { x = x + 1, y = y, z = z }, face = 4 })
		table.insert(new, { id = id, parent = left, cell = { x = -2 - x, y = y, z = z }, face = 3, turn = 2 })
	end
	local problems = MechLayout.problems(new)
	assert(#problems == 0, table.concat(problems, ", "))
	assert(#MechLayout.tidy(new) == #new, "a part would come off")
	return new
end

local ready = {}
for _, entry in ReadyBuilds.list do
	ready[string.lower(entry.name)] = entry.build
end
local builds: { [string]: any } = {
	starter = StarterKit.build,
	guns = guns(),
	full = LoadTestBuild(),
	lopsided = lopsided(),
	buzzsaw = ready.buzzsaw,
	gorilla = ready.gorilla,
	buzzsawCloak = with(ready.buzzsaw, "JunkCloak"),
	gorillaCloak = with(ready.gorilla, "JunkCloak"),
}
for _, grade in GRADES do
	builds["look" .. grade] = with(starter(), grade .. "Cloak")
end
local tops = {}
for _, z in { 0, 1, 2 } do
	for y = 1, 3 do
		table.insert(tops, { 0, y, z })
		table.insert(tops, { -1, y, z })
	end
end
builds.gunCar = gunned(ready.buzzsaw, { { 0, 5, -3 }, { 0, 2, 1 } }, tops)
builds.gunWalker = gunned(ready.gorilla, { { 2, 1, 0 }, { 2, 2, 0 } }, {})
builds.lookRailgun = with(starter(), "ForbiddenRailgun")
builds.lookSeeker = with(starter(), "CataclysmSeeker")
builds.lookHuge = huge()
builds.lookLopsided = with(lopsided(), "JunkCloak")
return builds
