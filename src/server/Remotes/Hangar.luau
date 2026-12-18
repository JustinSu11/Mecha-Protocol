--!strict
-- Gives a player their parts and build for the builder, and saves a changed build if it passes every check.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local Docks = require(script.Parent.Parent.Docks)
local PlayerData = require(script.Parent.Parent.PlayerData)

local Hangar = {}

local SHORTEST_GAP = 0.5

function Hangar.start()
	local load = Instance.new("RemoteFunction")
	load.Name = "LoadBuild"
	load.Parent = ReplicatedStorage
	local save = Instance.new("RemoteFunction")
	save.Name = "SaveBuild"
	save.Parent = ReplicatedStorage

	load.OnServerInvoke = function(player: Player): ({ [string]: number }?, BuildRules.Build?)
		local data = PlayerData.wait(player)
		if not data then
			return nil, nil
		end
		return data.owned, data.builds[data.selected]
	end

	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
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
		local build = BuildRules.read(raw)
		if not build then
			return { "That isn't a build" }
		end
		local problems = BuildRules.problems(build, data.owned)
		-- The layout can only be worked out once every part is attached properly.
		if #problems == 0 then
			problems = MechLayout.problems(build)
		end
		if #problems == 0 then
			data.builds[data.selected] = build
			Docks.dock(player)
		end
		return problems
	end
end

return Hangar
