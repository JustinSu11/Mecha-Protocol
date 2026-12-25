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

local function give(player: Player, name: any)
	local data = PlayerData.get(player)
	local build = builds[name] and MechLayout.read(builds[name])
	if not data or not build or not Docks.isDocked(player) then
		print("GIVE not possible:", player.Name, name, `build {build ~= nil}, in the dock {Docks.isDocked(player)}`)
		return
	end
	data.builds[data.selected] = build
	Docks.dock(player)
	print("GIVE", player.Name, name, #build, "parts")
end
-- With two players in the test, set the attribute on the player instead.
local function watch(on: Instance, who: () -> Player?)
	on:GetAttributeChangedSignal("GiveBuild"):Connect(function()
		local name, player = on:GetAttribute("GiveBuild"), who()
		if name and player then
			on:SetAttribute("GiveBuild", nil)
			give(player, name)
		end
	end)
end
watch(workspace, function()
	return Players:GetPlayers()[1]
end)
local function join(player: Player)
	watch(player, function()
		return player
	end)
end
Players.PlayerAdded:Connect(join)
for _, player in Players:GetPlayers() do
	join(player)
end
local names = {}
for name in builds do
	table.insert(names, name)
end
table.sort(names)
print("GIVE ready:", table.concat(names, " "))
