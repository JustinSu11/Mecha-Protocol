--!strict
-- Tells everyone who isn't in a match when a player gets something good from a crate or by fusing.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Crates = require(ReplicatedStorage.Shared.Crates)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Docks = require(script.Parent.Docks)

local Alerts = {}

local FUSED_FROM_GRADE = 7

local event = Instance.new("RemoteEvent")
event.Name = "Alert"
event.Parent = ReplicatedStorage

-- A destroyed pilot is neither docked nor piloting until they wake up in the hangar.
local function canSee(player: Player): boolean
	local mech = Docks.piloted(player)
	return Docks.isDocked(player) or (mech ~= nil and mech:GetAttribute("InMatch") ~= true)
end

local function send(owner: Player, partId: string, crateId: string?)
	for _, player in Players:GetPlayers() do
		if canSee(player) then
			event:FireClient(player, owner.DisplayName, partId, crateId)
		end
	end
end

-- Call after a crate was opened, with its main part.
function Alerts.opened(owner: Player, crateId: string, partId: string)
	if Crates.deservesAlert(Crates.list[crateId], Parts.list[partId].grade) then
		send(owner, partId, crateId)
	end
end

function Alerts.fused(owner: Player, partId: string)
	if Parts.list[partId].grade >= FUSED_FROM_GRADE then
		send(owner, partId, nil)
	end
end

return Alerts
