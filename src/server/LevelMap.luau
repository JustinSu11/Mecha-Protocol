--!strict
-- Turns the Solo map into the Duo or Trio one when a server starts, with the kits in ServerStorage.LevelKits. The ground
-- is terrain, the same for every level, so a kit's own Flats and Washes stay unused.
local ServerStorage = game:GetService("ServerStorage")
local GameConfig = require(game:GetService("ReplicatedStorage").Shared.GameConfig)

local LevelMap = {}

-- Where each piece of a kit goes inside SoloYard. It replaces the piece with the same name there.
local PLACES: { [string]: { string } } = {
	HangarRing = {},
	SpawnPoints = {},
	Perimeter = {},
	["Distant foundry"] = {},
	Shafts = { "Arena" },
	Shields = { "Arena" },
}
local ATTRIBUTES = { "Mode", "Airlocks", "SquadSize", "LaneSpacing" }

local function child(parent: Instance, name: string): Instance
	local found = parent:FindFirstChild(name)
	assert(found, `Missing {parent:GetFullName()}.{name}`)
	return found
end

-- The level this server runs: the Level attribute on Workspace, or Solo without one.
function LevelMap.level(): string
	local level = workspace:GetAttribute("Level")
	if level == nil then
		return "Solo"
	end
	assert(typeof(level) == "string" and GameConfig.Levels[level], `There is no level {level}`)
	return level
end

-- Call before anything reads the map.
function LevelMap.load(yard: Model, level: string)
	if level ~= "Solo" then
		local kit = child(child(ServerStorage, "LevelKits"), level)
		-- Checks everything first, so a broken kit never leaves half a map behind.
		local moves: { { piece: Instance, old: Instance, parent: Instance } } = {}
		for name, path in PLACES do
			local parent: Instance = yard
			for _, step in path do
				parent = child(parent, step)
			end
			table.insert(moves, { piece = child(kit, name), old = child(parent, name), parent = parent })
		end
		for _, name in ATTRIBUTES do
			assert(kit:GetAttribute(name) ~= nil, `Missing attribute {name} on the {level} kit`)
		end
		assert(
			kit:GetAttribute("SquadSize") == GameConfig.Levels[level].squadSize,
			`The {level} kit has the wrong SquadSize`
		)
		-- A kit only has an elevator if it stands somewhere else than in Solo.
		local elevator, oldElevator = kit:FindFirstChild("Elevator"), yard:FindFirstChild("Elevator")
		for _, name in ATTRIBUTES do
			yard:SetAttribute(name, kit:GetAttribute(name))
		end
		for _, move in moves do
			move.old:Destroy()
			move.piece.Parent = move.parent
		end
		if elevator then
			if oldElevator then
				oldElevator:Destroy()
			end
			elevator.Parent = yard
		end
		-- It would stick out into the smaller ring.
		local start = workspace:FindFirstChild("WalkthroughStart")
		if start and start:IsA("BasePart") then
			start.CanCollide = false
		end
	end
	local kits = ServerStorage:FindFirstChild("LevelKits")
	if kits then
		kits:Destroy()
	end
end

return LevelMap
