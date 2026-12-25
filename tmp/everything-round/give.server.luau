--!strict
-- For a local copy only. `workspace:SetAttribute("GiveBuild", "giant")` puts that test mech into the first player's selected
-- slot and into the dock. It prints lines that start with GIVE.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local Server = game:GetService("ServerScriptService"):WaitForChild("Server") :: any
local Docks = require(Server.Docks) :: any
local PlayerData = require(Server.PlayerData) :: any
local MechLayout = require(game:GetService("ReplicatedStorage").Shared.MechLayout) :: any
local builds = HttpService:JSONDecode((script:WaitForChild("Builds") :: StringValue).Value)

workspace:GetAttributeChangedSignal("GiveBuild"):Connect(function()
	local name = workspace:GetAttribute("GiveBuild")
	local player = Players:GetPlayers()[1]
	if not name or not player then
		return
	end
	workspace:SetAttribute("GiveBuild", nil)
	local data = PlayerData.get(player)
	local build = builds[name] and MechLayout.read(builds[name])
	if not data or not build or not Docks.isDocked(player) then
		print("GIVE not possible:", name, `build {build ~= nil}, in the dock {Docks.isDocked(player)}`)
		return
	end
	data.builds[data.selected] = build
	Docks.dock(player)
	print("GIVE", name, #build, "parts")
end)
local names = {}
for name in builds do
	table.insert(names, name)
end
table.sort(names)
print("GIVE ready:", table.concat(names, " "))
