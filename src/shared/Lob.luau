--!strict
-- The way a lobbed shell flies: up out of the tube, over, and straight down on its spot. Only for looks, because the
-- server decides what it hits when it lands.
local Lob = {}

-- How high the curve pulls the shell over both ends, in studs: half of how far it goes, within these limits.
local LOWEST, HIGHEST = 170, 800

-- `share` goes from 0 when it is fired to 1 when it lands.
function Lob.at(from: Vector3, to: Vector3, share: number): Vector3
	local up = Vector3.yAxis * math.clamp((to - from).Magnitude / 2, LOWEST, HIGHEST)
	local left = 1 - share
	return from * left ^ 3 + (from + up) * (3 * left ^ 2 * share) + (to + up) * (3 * left * share ^ 2) + to * share ^ 3
end

-- A shell follows its tube for this many studs, and is on its curve after this many.
local LEAVES, JOINS = 5, 24

-- Where a shell shows and which way its nose points. It leaves along `pipe`, the direction of the tube, and then bends
-- into its curve.
function Lob.show(from: Vector3, to: Vector3, share: number, pipe: Vector3): (Vector3, Vector3)
	local at = Lob.at(from, to, share)
	-- The last bit of the curve stands in for the way it flies when it lands.
	local ahead = Lob.at(from, to, share + 0.01) - at
	-- A shell that lands where it was fired stands still for a moment at the top.
	local way = if ahead.Magnitude < 1e-3 then -Vector3.yAxis else ahead.Unit
	local flown = (at - from).Magnitude
	if share > 0.5 or flown >= JOINS then
		return at, way
	end
	local turned = math.clamp((flown - LEAVES) / (JOINS - LEAVES), 0, 1)
	turned = turned * turned * (3 - 2 * turned)
	return (from + pipe * flown):Lerp(at, turned), pipe:Lerp(way, turned).Unit
end

-- What a landing mark tells a pilot: whose shell it is, how far the burst reaches, where it lands and when.
export type Warning = { friendly: boolean, radius: number, to: Vector3, landsAt: number }

-- Shells that land this close together, in studs and seconds, come from one salvo.
local SAME_SPOT, SAME_TIME = 1, 0.05

-- Whether one mark can stand for both shells. It can't when they differ in anything a pilot would act on.
function Lob.isSame(one: Warning, other: Warning): boolean
	return one.friendly == other.friendly
		and one.radius == other.radius
		and (one.to - other.to).Magnitude < SAME_SPOT
		and math.abs(one.landsAt - other.landsAt) < SAME_TIME
end

-- One mark for every shell that gives the same warning. It stays until the last of them lands.
export type Mark = { warning: Warning, landsAt: number }

-- Lets a mark stand for one more shell, if it can. Returns whether it does.
function Lob.join(mark: Mark, warning: Warning): boolean
	if not Lob.isSame(mark.warning, warning) then
		return false
	end
	mark.landsAt = math.max(mark.landsAt, warning.landsAt)
	return true
end

return Lob
