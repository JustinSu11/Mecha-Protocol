--!strict
-- Gets a player into their mech for a match, from wherever they are in the hangar: on foot, on the stage or in a spectator's seat.
local Docks = require(script.Parent.Docks)
local Spectators = require(script.Parent.Spectators)

local Muster = {}

-- The longest wait for someone to be out of their seat, in seconds. Roblox needs a moment for that.
local STAND_UP = 1

local function humanoidOf(player: Player): Humanoid?
	local character = player.Character
	return if character then character:FindFirstChildOfClass("Humanoid") else nil
end

local function isSeated(player: Player): boolean
	local humanoid = humanoidOf(player)
	return player:GetAttribute("Watching") ~= nil or (humanoid ~= nil and humanoid.SeatPart ~= nil)
end

-- Returns whether the player is in their mech now. That takes up to a second, so call it for each player in a thread of its own
-- before the launch. It doesn't work while their pilot is dead or their mech isn't built yet.
function Muster.seat(player: Player): boolean
	if Docks.piloted(player) then
		return true
	end
	if isSeated(player) then
		Spectators.leave(player)
		local humanoid = humanoidOf(player)
		if humanoid then
			humanoid.Sit = false
		end
		local waited = 0
		while isSeated(player) and waited < STAND_UP do
			waited += task.wait()
		end
	end
	return Docks.board(player)
end

return Muster
