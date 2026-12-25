--!nocheck
-- Test only. Loads the part of the hangar that the test camera looks at, and gives the player a history and other mechs, so
-- the big screens in the yard have somebody to show.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Server = script.Parent:WaitForChild("Server")
local Builds = require(ReplicatedStorage.HangarPlay.builds)
local Plan = require(ReplicatedStorage.HangarPlay.giant_plan)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local PlayerData = require(Server.PlayerData)

local yard = workspace:WaitForChild("SoloYard")
local focus = Instance.new("Part")
focus.Name, focus.Anchored, focus.CanCollide, focus.CanQuery = "PlayFocus", true, false, false
focus.Transparency, focus.Size = 1, Vector3.one
focus.Parent = workspace

local ask = Instance.new("RemoteFunction")
ask.Name = "HangarPlayAsk"
ask.OnServerInvoke = function(player, what, slot, out)
	if what == "look" then
		focus.CFrame = Plan.axes(yard, slot) * CFrame.new(0, 100, out)
		player.ReplicationFocus = focus
		return true
	end
	local save = PlayerData.get(player)
	if not save then
		return false
	end
	if what == "history" then
		save.feats.Fights, save.feats.Kills, save.feats.Wins, save.deaths = 60, 412, 38, 105
	elseif what == "mech" then
		-- The size limit of today's version is 12 cubes, and this one has 33.
		MechLayout.problems = function()
			return {}
		end
		save.builds[save.selected] = Builds[slot]
	end
	return true
end
ask.Parent = ReplicatedStorage
