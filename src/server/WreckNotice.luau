--!strict
-- Tells a player whose mech was destroyed in a match who did it, and which kill banner that player bought.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Banners = require(ReplicatedStorage.Shared.Banners)

local WreckNotice = {}

local event = Instance.new("RemoteEvent")
event.Name = "Wrecked"
event.Parent = ReplicatedStorage

-- Call before the mech is gone. `victim` is nothing for a bot's mech.
function WreckNotice.send(victim: Player?, mech: Model, attacker: Model)
	local name = attacker:GetAttribute("Pilot")
	if not victim or attacker == mech or mech:GetAttribute("InMatch") ~= true or typeof(name) ~= "string" then
		return
	end
	-- A player's mech is named after their user ID. A bot has no banner, so it gets the plain plate.
	local id = tonumber(attacker.Name)
	local killer = if id then Players:GetPlayerByUserId(id) else nil
	local banner = if killer
		then Banners.shown(function(key)
			return killer:GetAttribute(key)
		end)
		else nil
	event:FireClient(victim, name, banner)
end

return WreckNotice
