--!strict
-- When a gun may fire again. Times are in seconds.
local Reload = {}

-- A held trigger reaches the server about 10 times a second. A gun that became ready this recently was only waiting
-- for the next message.
local LATE = 0.15
-- A gun with Spin-up starts slower than usual and ends up faster, after this long on the trigger.
local SPIN_TIME = 2
local SPIN_FROM, SPIN_TO = 0.8, 1.25
local OVERCLOCK_SHARE = 0.95

-- How many times as fast as usual a gun with Spin-up fires. `held` is for how long the trigger has been held.
function Reload.spin(held: number): number
	return SPIN_FROM + (SPIN_TO - SPIN_FROM) * math.clamp(held / SPIN_TIME, 0, 1)
end

-- How fast the barrels of such a gun turn, as a share of their full speed. They get there as the gun speeds up, and slow
-- down again in the same time.
function Reload.wind(speed: number, firing: boolean, seconds: number): number
	return math.clamp(speed + (if firing then seconds else -seconds) / SPIN_TIME, 0, 1)
end

-- How fast barrels turn now that were last turned `sinceTurned` seconds ago, when their last shot was `sinceShot`
-- seconds ago. A gun goes on for `still` seconds after a shot, so they may have sped up first and then slowed down.
function Reload.turning(speed: number, sinceTurned: number, sinceShot: number, still: number): number
	local silent = math.clamp(sinceShot - still, 0, sinceTurned)
	-- Guns of one kind take turns, as in Robocraft, instead of firing all at once. When the trigger goes down, the ready ones
	-- line up: the `turn`-th of `count` guns of that kind waits this many seconds of a `length` second reload.
	function Reload.turn(turn: number, count: number, length: number): number
		return (turn - 1) * length / count
	end

	-- As in Robocraft, guns of one kind stop adding fire past this many: more of them only spread the same shots out, and
	-- are spares for the ones that get shot off.
	Reload.MOST_USEFUL = 4

	-- How many times as long each of `count` guns of one kind reloads, so together they fire no faster than MOST_USEFUL.
	function Reload.crowd(count: number): number
		return math.max(1, count / Reload.MOST_USEFUL)
	end

	return Reload.wind(Reload.wind(speed, true, sinceTurned - silent), false, silent)
end

-- How long a gun reloads, without its charge. `rate` is from Reload.spin, and 1 for every other gun.
function Reload.time(cooldown: number, charge: number?, rate: number, overclocked: boolean): number
	local wait = charge or 0
	return (cooldown + wait) * (if overclocked then OVERCLOCK_SHARE else 1) / rate - wait
end

-- When a gun that fires now is ready again. While the trigger is held, the next reload starts when the gun was ready,
-- not when the message came. Otherwise every reload would be rounded up to the next message.
function Reload.next(readyAt: number, now: number, length: number): number
	return (if now - readyAt < LATE then readyAt else now) + length
end

-- Guns of one kind take turns, as in Robocraft, instead of firing all at once. When the trigger goes down, the ready ones
-- line up: the `turn`-th of `count` guns of that kind waits this many seconds of a `length` second reload.
function Reload.turn(turn: number, count: number, length: number): number
	return (turn - 1) * length / count
end

-- As in Robocraft, guns of one kind stop adding fire past this many: more of them only spread the same shots out, and
-- are spares for the ones that get shot off.
Reload.MOST_USEFUL = 4

-- How many times as long each of `count` guns of one kind reloads, so together they fire no faster than MOST_USEFUL.
function Reload.crowd(count: number): number
	return math.max(1, count / Reload.MOST_USEFUL)
end

return Reload
