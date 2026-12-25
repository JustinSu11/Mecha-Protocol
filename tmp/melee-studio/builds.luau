--!nocheck
-- Every mech of the melee test, as plain tables. Runs in Lune.
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local BotBuilds = require("../../src/server/BotBuilds")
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

-- Mechs with four machine guns on the bodies of the melee mechs, with cubes for the rest, so that they have as much Power.
-- The simulation in `sim` made them: `gunCarBig` and `gunWalkerBig` for Buzzsaw, `gunCar` and `gunWalker` for Gorilla.
local enemies = serde.decode("json", fs.readFile("tmp/melee-studio/enemies.json"))

local ready = {}
for _, entry in ReadyBuilds.list do
	ready[string.lower(entry.name)] = entry.build
end
local builds: { [string]: any } = {
	starter = StarterKit.build,
	guns = guns(),
	matchBuzzsaw = BotBuilds.strong[1],
	botOne = BotBuilds.list[2],
	botTwo = BotBuilds.list[3],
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
for name, build in enemies do
	assert(#MechLayout.problems(build) == 0 and #MechLayout.tidy(build) == #build, name)
	builds[name] = build
end
builds.lookRailgun = with(starter(), "ForbiddenRailgun")
builds.lookSeeker = with(starter(), "CataclysmSeeker")
builds.lookHuge = huge()
builds.lookLopsided = with(lopsided(), "JunkCloak")
return builds
