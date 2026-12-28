--!strict
-- Gives a player their parts, build and color schemes for the builder, and saves the ones they change if they pass
-- every check.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local ColorLocks = require(ReplicatedStorage.Shared.ColorLocks)
local Levels = require(ReplicatedStorage.Shared.Levels)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local OldPads = require(ReplicatedStorage.Shared.OldPads)
local Paint = require(ReplicatedStorage.Shared.Paint)
local SaveRecord = require(ReplicatedStorage.Shared.SaveRecord)
local Docks = require(script.Parent.Parent.Docks)
local Funnels = require(script.Parent.Parent.Funnels)
local PlayerData = require(script.Parent.Parent.PlayerData)

local Hangar = {}

local SHORTEST_GAP = 0.5
-- Each answer to LoadBuild sends the whole build. A player gets this many seconds' worth at once, and then one every
-- `LOAD_GAP` seconds.
local LOAD_GAP, LOAD_AHEAD = 0.2, 2

local function progressOf(data: SaveRecord.Save): ColorLocks.Progress
	return { level = Levels.at(data.xp), feats = data.feats, extras = data.extras }
end

function Hangar.start()
	local load = Instance.new("RemoteFunction")
	load.Name = "LoadBuild"
	load.Parent = ReplicatedStorage
	local save = Instance.new("RemoteFunction")
	save.Name = "SaveBuild"
	save.Parent = ReplicatedStorage
	local saveSchemes = Instance.new("RemoteFunction")
	saveSchemes.Name = "SaveSchemes"
	saveSchemes.Parent = ReplicatedStorage
	local selectMech = Instance.new("RemoteFunction")
	selectMech.Name = "SelectMech"
	selectMech.Parent = ReplicatedStorage

	-- When each player's answers so far are paid off.
	local loaded: { [Player]: number } = {}
	load.OnServerInvoke = function(player: Player): ({ [string]: number }?, BuildRules.Build?, { Paint.Coat }?)
		local now = os.clock()
		local paid = math.max(loaded[player] or 0, now)
		if paid - now >= LOAD_AHEAD then
			return nil, nil, nil
		end
		loaded[player] = paid + LOAD_GAP
		local data = PlayerData.wait(player)
		if not data then
			return nil, nil, nil
		end
		return data.owned, data.builds[data.selected], data.schemes
	end

	local last: { [Player]: number } = {}
	local lastSchemes: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
		lastSchemes[player] = nil
		loaded[player] = nil
	end)
	-- Returns what is wrong with the build. An empty list means it was saved.
	save.OnServerInvoke = function(player: Player, raw: unknown): { string }
		local now = os.clock()
		local data = PlayerData.get(player)
		if not data or now - (last[player] or 0) < SHORTEST_GAP then
			return { "Please try again in a moment" }
		end
		last[player] = now
		if not Docks.isDocked(player) then
			return { "Your mech has to be in its dock" }
		end
		-- `MechLayout.read` leaves hover pads out of old saves. A client that sends one is refused instead.
		for _, placed in BuildRules.read(raw) or {} do
			if OldPads.rotor(placed.id) then
				return { "That isn't a build" }
			end
		end
		local build = MechLayout.read(raw)
		if not build then
			return { "That isn't a build" }
		end
		local problems = BuildRules.problems(build, data.owned)
		-- The layout can only be worked out once every part is attached properly.
		if #problems == 0 then
			problems = MechLayout.problems(build)
		end
		if #problems == 0 then
			problems = ColorLocks.problems(build, progressOf(data))
		end
		if #problems == 0 then
			data.builds[data.selected] = build
			PlayerData.markBuilt(player)
			Docks.dock(player)
			Funnels.savedBuild(player)
		else
			Funnels.refusedBuild(player, problems)
		end
		return problems
	end
	-- Switches to another saved mech. Returns whether it worked, and why not.
	selectMech.OnServerInvoke = function(player: Player, index: unknown): (boolean, string?)
		local now = os.clock()
		local data = PlayerData.get(player)
		if not data or type(index) ~= "number" or not data.builds[index] then
			return false, "You don't have that mech"
		end
		if now - (last[player] or 0) < SHORTEST_GAP then
			return false, "Please try again in a moment"
		end
		if not Docks.isDocked(player) then
			return false, "Your mech has to be in its dock"
		end
		last[player] = now
		data.selected = index
		Docks.dock(player)
		return true, nil
	end
	-- Every saved mech for the Mechs page, which one is in the dock, and the player's parts to check them against.
	local lastList: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		lastList[player] = nil
	end)
	local listMechs = Instance.new("RemoteFunction")
	listMechs.Name = "ListMechs"
	listMechs.Parent = ReplicatedStorage
	listMechs.OnServerInvoke = function(player: Player): ({ BuildRules.Build }?, number?, { [string]: number }?)
		local now = os.clock()
		local data = PlayerData.get(player)
		if not data or now - (lastList[player] or 0) < SHORTEST_GAP then
			return nil, nil, nil
		end
		lastList[player] = now
		return data.builds, data.selected, data.owned
	end
	-- Replaces all of the player's color schemes. Returns whether it worked.
	saveSchemes.OnServerInvoke = function(player: Player, raw: unknown): boolean
		local now = os.clock()
		local data = PlayerData.get(player)
		if not data or now - (lastSchemes[player] or 0) < SHORTEST_GAP then
			return false
		end
		lastSchemes[player] = now
		local schemes = Paint.readSchemes(raw)
		if not schemes then
			return false
		end
		for _, coat in schemes do
			if not ColorLocks.allOpen(coat, progressOf(data)) then
				return false
			end
		end
		data.schemes = schemes
		return true
	end
end

return Hangar
