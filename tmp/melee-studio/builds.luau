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

local ready = {}
for _, entry in ReadyBuilds.list do
	ready[string.lower(entry.name)] = entry.build
end
local builds: { [string]: any } = {
	starter = StarterKit.build,
	guns = guns(),
	full = LoadTestBuild(400),
	buzzsaw = ready.buzzsaw,
	gorilla = ready.gorilla,
	buzzsawCloak = with(ready.buzzsaw, "JunkCloak"),
	gorillaCloak = with(ready.gorilla, "JunkCloak"),
}
for _, grade in GRADES do
	builds["look" .. grade] = with(starter(), grade .. "Cloak")
end
return builds
