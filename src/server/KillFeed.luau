--!strict
-- Tells everyone in a match, and those who watch it, that a mech was destroyed and who did it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = require(ReplicatedStorage.Shared.KillFeed)
local Squads = require(script.Parent.Squads)

local KillFeed = {}

local event = Instance.new("RemoteEvent")
event.Name = "KillFeed"
event.Parent = ReplicatedStorage

-- Call before the mech is gone. Without an attacker there is nobody to blame. A player's mech is named after their
-- user ID. `Pilot` is the display name, or the bot's name.
function KillFeed.send(mech: Model, attacker: Model?)
	local victim = mech:GetAttribute("Pilot")
	-- A mech that is already gone was told about then. One that isn't armed isn't fighting yet.
	if not mech.Parent or mech:GetAttribute("InMatch") ~= true or mech:GetAttribute("Armed") ~= true then
		return
	end
	if typeof(victim) ~= "string" then
		return
	end
	local by = if attacker ~= mech then attacker else nil
	local name = by and by:GetAttribute("Pilot")
	local killer = if typeof(name) == "string" then name else nil
	local mechs = workspace:FindFirstChild("Mechs")
	for _, player in Players:GetPlayers() do
		local own = mechs and mechs:FindFirstChild(tostring(player.UserId))
		local watching = player:GetAttribute("Watching")
		local squad: unknown
		if own and own:GetAttribute("InMatch") == true then
			squad = own:GetAttribute("Squad")
		elseif typeof(watching) == "string" and watching ~= "" then
			squad = Squads.side(player)
		else
			continue
		end
		local function side(of: Model): Shared.Side
			return Shared.side(of.Name, of:GetAttribute("Squad"), player.UserId, squad)
		end
		event:FireClient(player, victim, side(mech), killer, if killer and by then side(by) else nil)
	end
end

return KillFeed
