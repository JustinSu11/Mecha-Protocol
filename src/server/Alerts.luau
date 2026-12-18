--!strict
-- Tells everyone who isn't in a match when a player gets something good from a crate.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Crates = require(ReplicatedStorage.Shared.Crates)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Docks = require(script.Parent.Docks)

local Alerts = {}

local event = Instance.new("RemoteEvent")
event.Name = "Alert"
event.Parent = ReplicatedStorage

-- A destroyed pilot is neither docked nor piloting until they wake up in the hangar.
local function canSee(player: Player): boolean
	local mech = Docks.piloted(player)
	return Docks.isDocked(player) or (mech ~= nil and mech:GetAttribute("InMatch") ~= true)
end

-- Call after a crate was opened, with its main part.
function Alerts.opened(opener: Player, crateId: string, partId: string)
	if not Crates.deservesAlert(Crates.list[crateId], Parts.list[partId].grade) then
		return
	end
	for _, player in Players:GetPlayers() do
		if canSee(player) then
			event:FireClient(player, opener.DisplayName, crateId, partId)
		end
	end
end

return Alerts
