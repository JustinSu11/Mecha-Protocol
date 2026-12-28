--!strict
-- Tells a player whose mech was destroyed in a match who did it, and which kill banner that player bought. The closing
-- arena counts as somebody.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Banners = require(ReplicatedStorage.Shared.Banners)

local WreckNotice = {}

local event = Instance.new("RemoteEvent")
event.Name = "Wrecked"
event.Parent = ReplicatedStorage

-- Call before the mech is gone. `victim` is nothing for a bot's mech, and `attacker` is nothing when nobody shot it.
function WreckNotice.send(victim: Player?, mech: Model, attacker: Model?)
	if not victim or attacker == mech or mech:GetAttribute("InMatch") ~= true then
		return
	end
	if not attacker then
		-- See ArenaStorm.
		if mech:GetAttribute("Outside") == true then
			event:FireClient(victim, "The closing arena", nil)
		end
		return
	end
	local name = attacker:GetAttribute("Pilot")
	if typeof(name) ~= "string" then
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
