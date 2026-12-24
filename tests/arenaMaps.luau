--!strict
-- The game rotates through the arena maps: a different one for every break, all of them before one comes back, and
-- everything of the arena moves to the new map's place. The real modules run on Lune's Roblox objects.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Instance, CFrame, Vector3 = roblox.Instance, roblox.CFrame, roblox.Vector3

-- Lune has no pivots. A model's is its PrimaryPart, or the middle of the world, and moving it moves all it holds.
local function pivotOf(item: any): any
	if item:IsA("BasePart") then
		return item.CFrame
	end
	return if item.PrimaryPart then item.PrimaryPart.CFrame else CFrame.new()
end
local function pivotTo(item: any, target: any)
	local delta = target * pivotOf(item):Inverse()
	local parts = item:GetDescendants()
	table.insert(parts, item)
	for _, part in parts do
		if part:IsA("BasePart") then
			part.CFrame = delta * part.CFrame
			-- Lune doesn't keep the two together.
			part.Position = part.CFrame.Position
		end
	end
end
for _, class in { "Model", "BasePart", "Part", "WedgePart" } do
	roblox.implementMethod(class, "GetPivot", pivotOf)
	roblox.implementMethod(class, "PivotTo", pivotTo)
end

-- A folder stands in for Lighting, so it takes what a sky sets.
for _, name in { "ClockTime", "Brightness", "Ambient", "OutdoorAmbient", "ExposureCompensation" } do
	roblox.implementProperty("Folder", name, function()
		return 0
	end, function() end)
end
for _, name in { "EnvironmentDiffuseScale", "EnvironmentSpecularScale" } do
	roblox.implementProperty("Folder", name, function()
		return 0
	end, function() end)
end

local function make(class: string, name: string, parent: any?): any
	local made: any = Instance.new(class)
	made.Name = name
	made.Parent = parent
	return made
end

local function part(name: string, parent: any, x: number, y: number, z: number): any
	local made = make("Part", name, parent)
	made.Anchored = true
	made.CFrame = CFrame.new(x, y, z)
	made.Position = made.CFrame.Position
	return made
end

-- The 8 maps of season 1.
local SEASON_1 = { "Mechyard", "DryDock", "Glacier", "Crevasse", "Fairground", "WatchHill", "Caldera", "SlagWorks" }
-- From the middle of one arena to the next.
local APART = 16200

local function middleOf(at: number): any
	return Vector3.new(at * APART, 0, -at * 100)
end

-- A map's folder, standing around the middle of the world. Each map's pieces are at their own places.
local function mapFolder(storage: any, id: string, at: number, saved: boolean): any
	local map = make("Folder", id, storage)
	map:SetAttribute("Middle", middleOf(at))
	if saved then
		map:SetAttribute("Saved", true)
	else
		make("Folder", "Land", map)
	end
	local scenery = make("Model", "Scenery", map)
	part(`{id} Landmark`, scenery, at, 10, 0)
	part(`{id} Rock`, make("Folder", "Rocks", scenery), 0, 5, at)
	local slots = make("Folder", "Slots", map)
	part("Slot1", slots, 100 + at, 0, 100)
	part("Slot2", slots, -100, 0, -100 - at)
	part(`{id} Pad`, make("Folder", "LiftPads", map), 0, at, 300)
	return map
end

type Setup = {
	-- Which of the season's maps have a folder. Without it, the place has no ServerStorage.Maps.
	maps: { string }?,
	saved: string?,
	-- How many frames the ground of a map takes.
	frames: number?,
	stuck: { [string]: boolean }?,
	failing: { [string]: boolean }?,
	maplist: string?,
	season: number?,
}

local function server(setup: Setup): any
	local world: any = { warnings = {}, writes = {}, done = 0, stuck = setup.stuck or {}, spots = {} }
	local waiting: { thread } = {}
	local spawned: { [thread]: boolean } = {}

	local yard = make("Model", "SoloYard", nil)
	yard:SetAttribute("ArenaApothem", 3200)
	yard:SetAttribute("SlotSize", 400)
	yard:SetAttribute("Airlocks", 0)
	yard:SetAttribute("LiftDepth", 200)
	local arena = make("Folder", "Arena", yard)
	make("Folder", "Shafts", arena)
	make("Folder", "Foundations", yard)
	part("Old landmark", make("Model", "Landmarks", arena), 1, 1, 1)
	local ring = make("Model", "HangarRing", yard)
	make("Model", "Airlocks", ring)

	local storage = make("Folder", "ServerStorage", nil)
	if setup.maps then
		local folder = make("Folder", "Maps", storage)
		for at, id in setup.maps do
			mapFolder(folder, id, at, id == setup.saved)
		end
		part("Wall piece", make("Model", "ArenaWall", storage), 0, 50, 3200)
	end

	local modules: any = {}
	local services: any = {
		ServerStorage = storage,
		Lighting = make("Folder", "Lighting", nil),
		RunService = {
			Heartbeat = {
				Wait = function()
					local thread = coroutine.running()
					if spawned[thread] then
						table.insert(waiting, thread)
						coroutine.yield()
					end
					return 1 / 60
				end,
			},
		},
		TweenService = {
			Create = function()
				return { Play = function() end }
			end,
		},
		CollectionService = {},
		ReplicatedStorage = {
			Shared = {
				Arenas = "shared/Arenas",
				Maps = "shared/Maps",
				MechSize = "shared/MechSize",
				Season = "shared/Season",
				Skies = "shared/Skies",
			},
		},
	}
	local function spawn(run: any, ...: any)
		local thread = coroutine.create(run)
		spawned[thread] = true
		local ok, why = coroutine.resume(thread, ...)
		assert(ok, why)
	end
	-- One frame of the server.
	function world.frame()
		local due = table.clone(waiting)
		table.clear(waiting)
		for _, thread in due do
			local ok, why = coroutine.resume(thread)
			assert(ok, why)
		end
	end
	function world.frames(count: number)
		for _ = 1, count do
			world.frame()
		end
	end

	modules["server/ArenaTerrain"] = {
		new = function(land: any, middle: any)
			local id = land.Parent.Name
			assert(middle == land.Parent:GetAttribute("Middle"), `{id} is written at the wrong place`)
			table.insert(world.writes, id)
			return { id = id, left = setup.frames or 1 }
		end,
		step = function(writer: any, seconds: number): boolean
			assert(seconds > 0 and seconds < 1 / 60, "Writing takes more than a frame")
			if setup.failing and setup.failing[writer.id] then
				error("bad land")
			end
			if world.stuck[writer.id] then
				return false
			end
			writer.left -= 1
			if writer.left == 0 then
				world.done += 1
			end
			return writer.left <= 0
		end,
		progress = function()
			return 0
		end,
	}

	local script = setmetatable({}, {
		__index = function()
			return nil
		end,
	})
	local loaded: { [string]: any } = {}
	local environment: any
	function world.load(path: string): any
		if modules[path] ~= nil then
			return modules[path]
		end
		if loaded[path] == nil then
			local own = table.clone(environment)
			local folder = string.match(path, "^(.*)/") :: string
			own.script = {
				Parent = setmetatable({}, {
					__index = function(_, name: string)
						return `{folder}/{name}`
					end,
				}),
			}
			local source = if path == "shared/Maps" and setup.maplist
				then setup.maplist
				else fs.readFile(`src/{path}.luau`)
			loaded[path] = luau.load(source, { debugName = path, environment = own, injectGlobals = true })()
		end
		return loaded[path]
	end
	local seed = 1
	environment = {
		script = script,
		require = function(path: string)
			return world.load(path)
		end,
		game = {
			GetService = function(_, name: string)
				return assert(services[name], `No stand-in for {name}`)
			end,
		},
		workspace = { Terrain = make("Folder", "Terrain", nil) },
		task = { spawn = spawn, wait = function() end },
		warn = function(message: string)
			table.insert(world.warnings, message)
		end,
		os = {
			clock = function()
				return 0
			end,
			time = function()
				return 1800000000
			end,
		},
		Random = {
			new = function()
				return {
					NextInteger = function(_, low: number, high: number)
						seed = (seed * 48271) % 2147483647
						return low + seed % (high - low + 1)
					end,
				}
			end,
		},
		Instance = Instance,
		CFrame = CFrame,
		Vector3 = Vector3,
		Color3 = roblox.Color3,
		Enum = roblox.Enum,
		TweenInfo = {
			new = function()
				return {}
			end,
		},
	}
	if setup.season then
		modules["shared/Season"] = {
			on = function()
				return setup.season
			end,
		}
	end
	world.yard, world.arena, world.storage, world.modules = yard, arena, storage, modules
	world.Arenas = world.load("shared/Arenas")
	return world
end

local function start(setup: Setup): any
	local world = server(setup)
	world.maps = world.load("server/ArenaMaps")
	world.maps.start(world.yard)
	return world
end

local function switch(world: any): string
	world.maps.switch(world.yard)
	return world.Arenas.map(world.yard)
end

local function names(folder: any): { string }
	local found: { string } = {}
	for _, item in folder:GetDescendants() do
		if item:IsA("BasePart") then
			table.insert(found, item.Name)
		end
	end
	table.sort(found)
	return found
end

-- The arena holds exactly the pieces of `id`, at its own place.
local function check(world: any, id: string, at: number)
	local arena, middle = world.arena, middleOf(at)
	assert(arena:GetAttribute("Middle") == middle and arena:GetAttribute("Map") == id)
	assert(world.Arenas.middle(world.yard) == middle)
	local count: { [string]: number } = {}
	for _, child in arena:GetChildren() do
		count[child.Name] = (count[child.Name] or 0) + 1
	end
	for _, name in { "Shafts", "Landmarks", "ModuleSlots", "LiftPads", "ArenaWall" } do
		assert(count[name] == 1, `{count[name] or 0} times {name} in the arena`)
	end
	local expected = { "Slot1", "Slot2", "Wall piece", `{id} Landmark`, `{id} Pad`, `{id} Rock` }
	table.sort(expected)
	local found = names(arena)
	assert(table.concat(found, ",") == table.concat(expected, ","), `The arena holds {table.concat(found, ", ")}`)
	local places = {
		[`{id} Landmark`] = Vector3.new(at, 10, 0),
		[`{id} Rock`] = Vector3.new(0, 5, at),
		[`{id} Pad`] = Vector3.new(0, at, 300),
		["Slot1"] = Vector3.new(100 + at, 0, 100),
		["Slot2"] = Vector3.new(-100, 0, -100 - at),
		["Wall piece"] = Vector3.new(0, 50, 3200),
	}
	for name, place in places do
		local item = arena:FindFirstChild(name, true)
		assert(item.Position == middle + place, `{name} of {id} stands at {item.Position}`)
	end
end

-- Today's place has no maps: nothing changes, and nothing is written.
local today = start({})
today.frames(10)
local before = names(today.arena)
for _ = 1, 3 do
	today.maps.switch(today.yard)
end
assert(table.concat(names(today.arena)) == table.concat(before))
assert(today.arena:GetAttribute("Middle") == nil and today.arena:GetAttribute("Map") == nil)
assert(#today.writes == 0 and #today.warnings == 0)

-- 8 maps, one saved in the place. The others are written once each, and then 200 breaks show a different map every
-- time, all 8 before one comes back.
local world = start({ maps = SEASON_1, saved = "Mechyard" })
world.frames(20)
assert(#world.writes == 7 and not table.find(world.writes, "Mechyard"), "Wrote the saved map, or missed one")
local played: { string } = {}
for index = 1, 200 do
	local map = switch(world)
	assert(map ~= played[index - 1], `{map} twice in a row`)
	check(world, map, table.find(SEASON_1, map) :: number)
	table.insert(played, map)
end
for first = 1, 200, 8 do
	local seen: { [string]: boolean } = {}
	for at = first, first + 7 do
		assert(not seen[played[at]], `{played[at]} came back before every map came`)
		seen[played[at]] = true
	end
end
assert(#world.warnings == 0, table.concat(world.warnings, "\n"))
-- The templates stay where they are.
assert(world.storage.Maps.DryDock.Scenery["DryDock Landmark"].Position == Vector3.new(2, 10, 0))

-- While the ground is still being written, no break waits, and a second map is never played twice in a row.
local slow = start({ maps = SEASON_1, saved = "Mechyard", frames = 5 })
local last: string? = nil
for _ = 1, 100 do
	slow.frames(2)
	-- The saved map is ready from the start.
	local ready = 1 + slow.done
	local map = switch(slow)
	assert(map, "A break without an arena")
	assert(ready == 1 or map ~= last, `{map} stayed while {ready} maps were ready`)
	last = map
end
assert(#slow.writes == 7)

-- A map whose ground isn't ready is passed over, and comes next as soon as it is. The only ready map stays.
local stuck: { [string]: boolean } = {}
for _, id in SEASON_1 do
	stuck[id] = id ~= "Mechyard"
end
local waits = start({ maps = SEASON_1, saved = "Mechyard", stuck = stuck })
waits.frames(3)
local late = waits.writes[1]
assert(late and late ~= "Mechyard")
assert(switch(waits) == "Mechyard")
local landmark = waits.arena:FindFirstChild("Mechyard Landmark", true)
for _ = 1, 5 do
	assert(switch(waits) == "Mechyard", "Left the only ready map")
end
assert(waits.arena:FindFirstChild("Mechyard Landmark", true) == landmark, "The map that stays was built again")
stuck[late] = false
waits.frames(2)
assert(switch(waits) == late, `{late} didn't come as soon as it was ready`)
check(waits, late, table.find(SEASON_1, late) :: number)

-- A map with an error while it is written is left out, and the server goes on.
local failing = start({ maps = SEASON_1, saved = "Mechyard", failing = { Caldera = true } })
failing.frames(20)
assert(#failing.writes == 7)
assert(#failing.warnings == 1 and string.find(failing.warnings[1], "Caldera"), "No warning about the failed map")
local shown: { [string]: number } = {}
for _ = 1, 70 do
	local map = switch(failing)
	shown[map] = (shown[map] or 0) + 1
end
assert(not shown.Caldera, "Played a map without its ground")
for _, id in SEASON_1 do
	assert(id == "Caldera" or shown[id] == 10, `{id} came {shown[id]} times in 70 matches`)
end

-- A map without a folder is left out with one warning.
local fewer = start({ maps = { "Mechyard", "DryDock" }, saved = "Mechyard" })
fewer.frames(5)
assert(#fewer.warnings == 1 and string.find(fewer.warnings[1], "Glacier"))
local one = switch(fewer)
assert(switch(fewer) ~= one)

-- A broken map folder leaves the old arena standing.
for _, breakIt in
	{
		function(map: any)
			map.Scenery:Destroy()
		end,
		function(map: any)
			map.Slots:ClearAllChildren()
		end,
		function(map: any)
			map.LiftPads:Destroy()
		end,
		function(map: any)
			map:SetAttribute("Middle", nil)
		end,
	}
do
	local broken = start({ maps = { "Mechyard", "DryDock" }, saved = "Mechyard" })
	broken.frames(5)
	local stands = switch(broken)
	local other = if stands == "Mechyard" then "DryDock" else "Mechyard"
	local parts = names(broken.arena)
	breakIt(broken.storage.Maps[other])
	assert(switch(broken) == stands)
	assert(table.concat(names(broken.arena)) == table.concat(parts), "A broken map removed the arena")
	assert(string.find(table.concat(broken.warnings), other))
end

-- A new season's maps are lines added to the list, and nothing else.
local added = { "NewA", "NewB", "NewC" }
local source = fs.readFile("src/shared/Maps.luau")
local lines = ""
for _, id in added do
	lines ..= `\t\{ id = "{id}", name = "{id}", season = 2 },\n`
end
local longer, count = string.gsub(source, "}%) :: { Map }", function()
	return lines .. "}) :: { Map }"
end)
assert(count == 1)
local all = table.clone(SEASON_1)
table.move(added, 1, 3, 9, all)
for _, season in { 1, 2 } do
	local next = start({ maps = all, saved = "Mechyard", maplist = longer, season = season })
	next.frames(30)
	local round: { [string]: boolean } = {}
	local came = 0
	for _ = 1, 8 + (season - 1) * 3 do
		local map = switch(next)
		assert(not round[map])
		round[map] = true
		came += 1
	end
	assert(came == (if season == 1 then 8 else 11))
	assert((round.NewC == true) == (season == 2))
end

-- The dome goes to the arena being played, and so does what counts as inside it.
local domed = server({ maps = SEASON_1, saved = "Mechyard" })
local Dome = domed.load("server/Dome")
Dome.build(domed.yard)
assert(Dome.holds(Vector3.new(0, 100, 0), true))
local parts = domed.yard.Dome:GetChildren()
local stood = parts[1].CFrame.Position
domed.maps = domed.load("server/ArenaMaps")
domed.maps.start(domed.yard)
domed.frames(20)
for _ = 1, 3 do
	local map = switch(domed)
	local middle = middleOf(table.find(SEASON_1, map) :: number)
	assert((parts[1].CFrame.Position - (stood + middle)).Magnitude < 0.1, "The dome didn't move with the arena")
	local function holds(offset: Vector3): boolean
		return Dome.holds(middle + offset, true)
	end
	assert(holds(Vector3.new(0, 100, 0)) and holds(Vector3.new(3000, 100, 0)))
	-- Under the dome's foot the wall keeps mechs in, so these are above it.
	assert(not holds(Vector3.new(3400, 1000, 0)) and not Dome.holds(Vector3.new(0, 1000, 0), true))
	assert(Dome.isUnder(middle - Vector3.new(0, 1000, 0), true) and not Dome.isUnder(middle, true))
	-- The light and the sounds take everything farther away from here for the hangar.
	assert(domed.yard:GetAttribute("Middle") == middle, "Devices don't know where the arena is")
end

-- A break builds the modules at the new map's slots, around its middle. The launch measures from there, too.
local breaking = server({ maps = SEASON_1, saved = "Mechyard" })
local kit = make("Folder", "ScrapyardKit", breaking.storage)
local templates = make("Folder", "Modules", kit)
for _, name in { "Cranes", "Tanks" } do
	local template = make("Model", name, templates)
	template.PrimaryPart = part("Pivot", template, 0, 0, 0)
	part("Spot", make("Folder", "ScrapSpots", template), 0, 1, 0)
end
local layout = make("Folder", "Layout", breaking.arena)
layout:SetAttribute("Sky", "Clear")
breaking.yard:SetAttribute("Airlocks", 0)
local sites: { any } = {}
breaking.modules["server/LiftSites"] = {
	find = function()
		return sites
	end,
}
breaking.modules["server/Lifts"] = {
	take = function()
		return { { half = Vector3.new(50, 100, 50) } }
	end,
	remove = function() end,
}
breaking.modules["server/SpawnPlan"] = {
	spread = function(spots: { any })
		breaking.spots = spots
		return { 1 }
	end,
}
breaking.modules["server/ReadyCheck"] = {}
breaking.maps = breaking.load("server/ArenaMaps")
breaking.maps.start(breaking.yard)
breaking.frames(20)
local Rotation = breaking.load("server/ArenaRotation")
local Launch = breaking.load("server/ArenaLaunch")
local previous: string? = nil
for _ = 1, 3 do
	sites = {}
	for at = 1, 8 do
		sites[at] = CFrame.new(middleOf(at) + Vector3.new(500, 0, 700))
	end
	-- The search of this stand-in only knows the arena once it stands.
	local find = breaking.modules["server/LiftSites"]
	function find.find()
		return { CFrame.new(breaking.Arenas.middle(breaking.yard) + Vector3.new(500, 0, 700)) }
	end
	Rotation.prepareBreak(breaking.yard)
	local map = breaking.Arenas.map(breaking.yard)
	assert(map and map ~= previous)
	previous = map
	local at = table.find(SEASON_1, map) :: number
	local slots = layout:GetChildren()
	assert(#slots == 2, `{#slots} modules`)
	for _, slot in slots do
		local mark = breaking.arena.ModuleSlots:FindFirstChild(if slot.Name == "Slot01" then "Slot1" else "Slot2")
		assert((slot.PrimaryPart.Position - mark.Position).Magnitude < 0.01, "A module isn't at its slot")
		assert((mark.Position - middleOf(at)).Magnitude < 200)
	end
	-- An airlock that isn't the yard's stops the launch right after it has picked the places.
	assert(not pcall(Launch.launch, breaking.yard, { { airlock = make("Model", "Other", nil), riders = {} } }, print))
	local spot = breaking.spots[1]
	assert(math.abs(spot.x - 500) < 0.01 and math.abs(spot.z - 700) < 0.01, "Lifts aren't measured from the arena")
end

print("ok: arena maps, a different one every break, all of them before a repeat, and everything moves with them")
