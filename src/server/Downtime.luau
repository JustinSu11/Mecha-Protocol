--!strict
-- What a player can do at once while the match goes on without them: watch it, or try their mech in a practice arena.
local ClearSpot = require(script.Parent.ClearSpot)
local Docks = require(script.Parent.Docks)
local HangarStops = require(script.Parent.HangarStops)
local Practice = require(script.Parent.Practice)
local Spectators = require(script.Parent.Spectators)

local Downtime = {}

function Downtime.watch(player: Player)
	if HangarStops.canTravel(player) then
		Spectators.sit(player)
	end
end

-- Plugs the player into their mech and puts it in the nearest practice arena.
function Downtime.practice(player: Player)
	local home = Docks.homeOf(player)
	if not home or not HangarStops.canTravel(player) or not Docks.board(player) then
		return
	end
	local mech = Docks.piloted(player)
	if not mech then
		return
	end
	local frame = mech:GetPivot()
	-- It keeps its height above the ground.
	local lift = Vector3.yAxis * (frame.Position.Y - home.Y)
	mech:PivotTo(CFrame.new(ClearSpot.find((Practice.nearest(home))) + lift) * frame.Rotation)
	Docks.handOver(player, mech)
end

return Downtime
