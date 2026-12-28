--!strict
-- The arena maps get their Roblox places by name, and a server never waits long for that. Runs the real MapPlaces.
local StandIns = require("./lib/standIns")

local HANGAR = 125952188173765

-- `pages` is what Roblox answers. `tries` counts how often it was asked.
local function server(answer: (world: any) -> { { any } }): any
	local world = StandIns.server({})
	world.tries = 0
	world.services.AssetService = {
		GetGamePlacesAsync = function()
			world.tries += 1
			local pages = answer(world)
			local at = 1
			local made: any = { IsFinished = #pages == 1 }
			function made.GetCurrentPage()
				return pages[at]
			end
			function made.AdvanceToNextPageAsync()
				at += 1
				made.IsFinished = at == #pages
			end
			return made
		end,
	}
	local places = world.load("server/MapPlaces")
	world.maps = world.load("shared/Maps")
	function world.find()
		local ok, problem = coroutine.resume(coroutine.create(function()
			world.found = places.find()
		end))
		assert(ok, problem)
	end
	return world
end

local function playable(world: any): string
	return table.concat(world.maps.playable(1), " ")
end

local dryDock = { Name = "Dry Dock", PlaceId = HANGAR + 5 }
local hangar = { Name = "Mecha Protocol", PlaceId = HANGAR }

-- Every page counts. Another place of the game, or one with nearly the same name, is no map.
local world = server(function()
	return { { hangar, { Name = "Dry Dock old", PlaceId = 7 } }, { dryDock } }
end)
world.find()
assert(world.found == true and playable(world) == "Mechyard DryDock")
assert(world.maps.get("DryDock").place == HANGAR + 5 and world.maps.on(HANGAR).id == "Mechyard")

-- Without its place there is only the first map, also if the hangar's place is called like it.
world = server(function()
	return { { { Name = "The Mechyard", PlaceId = HANGAR } } }
end)
world.find()
assert(world.found == false and playable(world) == "Mechyard")
assert(world.maps.at(HANGAR) == nil, "The hangar's place counts as one that is only for matches")

-- One failure isn't the end of it, and three are.
world = server(function(asked)
	if asked.tries < 3 then
		error("Roblox is busy")
	end
	return { { hangar, dryDock } }
end)
world.find()
world.pass(5)
assert(world.found == true and world.tries == 3)
world = server(function()
	error("Roblox is down")
end)
world.find()
world.pass(5)
assert(world.found == false and world.tries == 3 and playable(world) == "Mechyard")

-- No answer at all holds a new server up for 8 seconds at most.
world = server(function(asked)
	asked.wait(1000)
	return { { hangar, dryDock } }
end)
world.find()
world.pass(7)
assert(world.found == nil)
world.pass(2)
assert(world.found == false, "The server still waits for the places")
print("ok: the maps' places are found by name, and never waited for long")
