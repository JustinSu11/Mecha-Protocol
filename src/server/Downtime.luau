--!strict
-- What a player can do at once while the match goes on without them: watch it, or try their mech in a practice arena.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local ClearSpot = require(script.Parent.ClearSpot)
local Docks = require(script.Parent.Docks)
local HangarStops = require(script.Parent.HangarStops)
local Practice = require(script.Parent.Practice)
local Spectators = require(script.Parent.Spectators)

local Downtime = {}

-- The card with these choices can show before the new clone is back at its dock, which takes up to this many seconds.
local LONGEST_WAIT = 8

-- Waits until the player can be moved. Returns whether they can. Someone who got into their mech meanwhile chose that
-- instead, and must not be moved once they leave it.
local function isReady(player: Player): boolean
	local waited = 0
	while not HangarStops.canTravel(player) and not Docks.piloted(player) and player.Parent and waited < LONGEST_WAIT do
		waited += task.wait(0.1)
	end
	return HangarStops.canTravel(player)
end

function Downtime.watch(player: Player)
	if isReady(player) then
		Spectators.sit(player)
	end
end

-- Plugs the player into their mech and puts it in the nearest practice arena.
function Downtime.practice(player: Player)
	local home = Docks.homeOf(player)
	if not home or not isReady(player) or not Docks.board(player) then
		return
	end
	local mech = Docks.piloted(player)
	if not mech then
		return
	end
	local frame = mech:GetPivot()
	-- It keeps its height above the ground.
	local lift = Vector3.yAxis * (frame.Position.Y - home.Y)
	local zone = Practice.nearest(home)
	mech:PivotTo(CFrame.new(ClearSpot.find(zone, MechSize.beyond(mech)) + lift) * frame.Rotation)
	Docks.handOver(player, mech)
end

return Downtime
