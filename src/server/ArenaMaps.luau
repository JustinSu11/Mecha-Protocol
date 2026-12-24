--!strict
-- The game rotates through the arena maps in ServerStorage.Maps, one for each break. Every map has a place of its own in
-- the world, and `yard.Arena` is always the one being played. Without that folder, the place has its one arena.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Arenas = require(ReplicatedStorage.Shared.Arenas)
local Maps = require(ReplicatedStorage.Shared.Maps)
local Season = require(ReplicatedStorage.Shared.Season)
local ArenaTerrain = require(script.Parent.ArenaTerrain)
local Dome = require(script.Parent.Dome)
local MapRotation = require(script.Parent.MapRotation)

local ArenaMaps = {}

-- How long each frame may spend on writing the ground of a map, in seconds. Claude's choice, to be measured.
local WRITE_BUDGET = 0.004
-- How long each frame may spend on putting a map's pieces into the world, in seconds. Nobody fights in a break, so it
-- may take half a frame. Claude's choice, to be measured.
local PLACE_BUDGET = 0.008

-- The maps of this season that have a folder.
local ids: { string } = {}
local folders: { [string]: Instance } = {}
-- The maps whose ground is in the world.
local written: { [string]: boolean } = {}
-- The maps that are left out, and why was warned about.
local broken: { [string]: boolean } = {}
local rotation: MapRotation.State? = nil

local started = 0

-- Goes on in the next frame when this one has had its share.
local function rest()
	if os.clock() - started > PLACE_BUDGET then
		RunService.Heartbeat:Wait()
		started = os.clock()
	end
end

-- What is missing in a map's folder, or nothing when all is there.
local function problem(map: Instance): string?
	if typeof(map:GetAttribute("Middle")) ~= "Vector3" then
		return "no Middle"
	end
	local scenery, slots = map:FindFirstChild("Scenery"), map:FindFirstChild("Slots")
	if not scenery or not scenery:IsA("Model") then
		return "no Scenery model"
	end
	if not slots or #slots:GetChildren() == 0 then
		return "no Slots"
	end
	for _, slot in slots:GetChildren() do
		if not slot:IsA("BasePart") or not slot.Anchored then
			return `{slot.Name} in Slots isn't an anchored part`
		end
	end
	if not map:FindFirstChild("LiftPads") then
		return "no LiftPads"
	end
	if map:GetAttribute("Saved") ~= true and not map:FindFirstChild("Land") then
		return "no Land"
	end
	return nil
end

local function leaveOut(id: string, why: string)
	broken[id] = true
	warn(`The map {id} is left out: {why}`)
end

-- The maps that can come up.
local function playable(): { string }
	local result: { string } = {}
	for _, id in ids do
		if not broken[id] then
			local why = problem(folders[id])
			if why then
				leaveOut(id, why)
			else
				table.insert(result, id)
			end
		end
	end
	return result
end

local function isReady(id: string): boolean
	return written[id] == true
end

-- The next map whose ground isn't written yet, in the order the maps come.
local function unwritten(state: MapRotation.State): string?
	local left = playable()
	if #left == 0 then
		return nil
	end
	local order = { MapRotation.peek(state, left) }
	table.move(state.queue, 1, #state.queue, #order + 1, order)
	table.move(left, 1, #left, #order + 1, order)
	for _, id in order do
		if not written[id] and table.find(left, id) then
			return id
		end
	end
	return nil
end

local function write(id: string)
	local map = folders[id]
	local ok, why = pcall(function()
		local writer = ArenaTerrain.new(map:FindFirstChild("Land") :: Folder, map:GetAttribute("Middle") :: Vector3)
		repeat
			RunService.Heartbeat:Wait()
		until ArenaTerrain.step(writer, WRITE_BUDGET)
	end)
	if ok then
		written[id] = true
	else
		leaveOut(id, `its ground failed: {why}`)
	end
end

-- Call once, when the server starts. Writes the ground of the maps in the background, the next one first.
function ArenaMaps.start(_yard: Model)
	local storage = ServerStorage:FindFirstChild("Maps")
	if not storage then
		return
	end
	local missing: { string } = {}
	for _, id in Maps.inSeason(Season.on(os.time() // 86400) or 1) do
		local map = storage:FindFirstChild(id)
		if map then
			folders[id] = map
			written[id] = map:GetAttribute("Saved") == true
			table.insert(ids, id)
		else
			table.insert(missing, id)
		end
	end
	if #missing > 0 then
		warn(`ServerStorage.Maps has no folder for {table.concat(missing, ", ")}`)
	end
	local first = playable()
	if #first == 0 then
		return
	end
	local random = Random.new()
	local state = MapRotation.new(first, function(count: number): number
		return random:NextInteger(1, count)
	end)
	rotation = state
	task.spawn(function()
		while true do
			local id = unwritten(state)
			if not id then
				break
			end
			write(id)
		end
	end)
end

-- Moves every piece of `item`, which stands around the middle of the world, over to `by`.
local function shift(item: Instance, by: Vector3)
	if item:IsA("PVInstance") then
		item:PivotTo(item:GetPivot() + by)
	else
		for _, child in item:GetChildren() do
			shift(child, by)
		end
	end
end

local function clear(arena: Instance, name: string)
	local old = arena:FindFirstChild(name)
	while old do
		for _, piece in old:GetChildren() do
			piece:Destroy()
			rest()
		end
		old:Destroy()
		old = arena:FindFirstChild(name)
	end
end

-- Puts a copy of `template` into the arena as `name`, piece by piece, so the server never stops for all of it at once.
local function put(template: Instance, arena: Instance, name: string, middle: Vector3)
	local copy = template:Clone()
	local pieces = copy:GetChildren()
	for _, piece in pieces do
		piece.Parent = nil
	end
	copy.Name = name
	copy.Parent = arena
	for _, piece in pieces do
		shift(piece, middle)
		piece.Parent = copy
		rest()
	end
end

-- Call at the start of each break, when nobody is in the arena. Returns when the next map stands, which may be the same
-- one while no other is ready.
function ArenaMaps.switch(yard: Model)
	local state = rotation
	if not state then
		return
	end
	local left = playable()
	if #left == 0 then
		return
	end
	local id = MapRotation.take(state, left, isReady)
	if not id or id == Arenas.map(yard) then
		return
	end
	local arena = yard:FindFirstChild("Arena")
	assert(arena, `{yard.Name} has no Arena`)
	local map = folders[id]
	local middle = map:GetAttribute("Middle") :: Vector3
	local wall = ServerStorage:FindFirstChild("ArenaWall")
	arena:SetAttribute("Middle", middle)
	arena:SetAttribute("Map", id)
	started = os.clock()
	for _, name in { "Landmarks", "ModuleSlots", "LiftPads", "ArenaWall" } do
		clear(arena, name)
	end
	put(map:FindFirstChild("Scenery") :: Instance, arena, "Landmarks", middle)
	put(map:FindFirstChild("Slots") :: Instance, arena, "ModuleSlots", middle)
	put(map:FindFirstChild("LiftPads") :: Instance, arena, "LiftPads", middle)
	if wall then
		put(wall, arena, "ArenaWall", middle)
	end
	Dome.move(Arenas.frame(yard))
end

return ArenaMaps
