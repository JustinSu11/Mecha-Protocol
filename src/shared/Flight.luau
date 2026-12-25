--!strict
-- How thrusters that push up, rotors and wings carry a mech, and how fast it may fall. Justin chose on 2026-12-24 that a flyer holds its
-- height, that one too heavy for what lifts it sinks, and that flying has a top. The numbers are Claude's choice, to
-- tune in playtests.
local Flight = {}

-- The fastest thrusters lift a mech, in studs per second. The server allows climbing at this speed.
Flight.MAX_RISE = 60
-- How fast a flyer goes down while its pilot holds the sink key, in studs per second.
Flight.SINK = 60
-- A mech never falls faster than this, in studs per second, or it could end up below the ground.
Flight.MAX_FALL = 200
-- Lift is what pushes the mech up, divided by its weight. With less than this it is too heavy to fly.
Flight.LEAST_LIFT = 20
-- How long the jump key has to be held to fly off the ground, in seconds. A shorter press is only a jump.
Flight.TAP = 0.25
-- How far over the arena's floor a mech can fly, in studs, so flak on the ground always reaches it. Lift fades over the
-- last FADE studs.
Flight.CEILING = 1800
local FADE = 100
-- How fast a mech that is too heavy to fly sinks, in studs per second: one that just misses it, and one with no lift.
local LEAST_DROP, MOST_DROP = 10, 100
-- How hard thrusters catch a falling mech, on top of carrying its weight, in studs per second squared.
local CATCH = 160
-- The same for a mech that is held up by a roof, or it would be pressed onto it too hard to fly along it.
local PRESS = 20

-- Whether this much lift takes a mech off the ground and holds it there.
function Flight.canFly(lift: number): boolean
	return lift >= Flight.LEAST_LIFT
end

-- Whether what carries a mech is at work, for the flames and sounds that other players get: while it flies, and from the
-- moment its pilot holds jump. A mech too heavy to fly shows none, also while its jump counts as flying.
function Flight.lifting(lift: number, jumping: boolean, sinking: boolean, flying: boolean): boolean
	return Flight.canFly(lift) and (flying or jumping and not sinking)
end

-- How fast a flying mech should go up, or down if negative. `room` is how far its feet are under the highest place it
-- can fly.
function Flight.aim(lift: number, up: boolean, down: boolean, room: number): number
	if not Flight.canFly(lift) then
		local drop = MOST_DROP + (LEAST_DROP - MOST_DROP) * lift / Flight.LEAST_LIFT
		return -(if down then math.max(drop, Flight.SINK) else drop)
	elseif down then
		return -Flight.SINK
	elseif room < 0 then
		return math.max(room, -Flight.SINK)
	end
	return if up then lift * math.min(room / FADE, 1) else 0
end

-- How fast a mech on wings climbs, or dives if negative, when the way its pilot looks takes it at `climb`. `room` is as
-- for `aim`.
function Flight.glide(climb: number, room: number): number
	return math.clamp(climb, -2 * Flight.SINK, Flight.MAX_RISE * math.clamp(room / FADE, 0, 1))
end

-- `speed` is how fast the mech rises now and `aim` how fast it should, or -MAX_FALL while nothing carries it.
-- `seconds` is how long until the next call, so gravity is caught before it takes the mech below that speed.
-- `isStopped` is whether something over the mech keeps it from rising.
-- Returns the most acceleration to use to get there. None leaves it to gravity.
function Flight.pull(speed: number, aim: number, gravity: number, seconds: number, isStopped: boolean?): number
	-- A jump starts faster than the thrusters lift, and gravity slows it down to their speed.
	return if speed - gravity * seconds < aim then gravity + (if isStopped then PRESS else CATCH) else 0
end

return Flight
