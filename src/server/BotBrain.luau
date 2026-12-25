--!strict
-- What a bot decides: who it fights, how well it aims, and where it walks. No Roblox objects, so Lune can test it.
local BotBrain = {}

-- `miss` is how far off a bot's aim can be, in degrees. `reaction` is for how many seconds it sees a mech before it
-- fires. `holds` is for how many seconds a melee bot stays on its enemy before it backs out and comes again, because blades
-- can't miss. `lag` is how many seconds late one on wheels or tracks sees what its enemy does, as a pilot needs a moment too.
export type Skill = { miss: number, reaction: number, holds: number, lag: number }
-- What this needs to know about a part on a mech, from `Parts.list`.
export type Fitted = { cut: number?, gun: { range: number, punch: boolean?, mend: boolean? }? }

-- Starting values to tune in playtests. The easiest one is for the first fight's target.
BotBrain.EASIEST = { miss = 8, reaction = 1.5, holds = 0.3, lag = 0.4 } :: Skill
BotBrain.HARDEST = { miss = 2, reaction = 0.4, holds = 4, lag = 0.22 } :: Skill

-- How much of the way to the hardest an easy bot can be.
local EASY_SHARE = 1 / 4
-- A bot only leaves the mech it is fighting for one that is much closer, so it doesn't switch back and forth.
local MUCH_CLOSER = 0.6
-- However far its guns reach, a bot fights as if they reached this many studs. Its aim is off by degrees, so from
-- farther away almost nothing would hit.
local FIGHTS_WITHIN = 1200
-- The shares of its range that a bot stays between.
local NEAR, FAR = 0.4, 0.8
-- How far off its target a bot on wheels or tracks points while it weaves, in degrees. Up to 45, no gun is blocked by
-- the mech's own parts.
local WEAVE = 40
-- It drives backward once it is the first share of its range away, so it stays about as far off as a walking bot that
-- circles, and ahead again from the second one, so it can still brake inside its range.
local WEAVE_NEAR, WEAVE_FAR = 0.7, 0.74
-- With this share of its Power left or less, a bot looks for a weak enemy: a kill repairs it.
local HURT = 0.6
-- How close a mech gets for its blades to touch, and one without any weapon.
BotBrain.TOUCHING = 10
-- A bot against its enemy that last used a weapon within this many seconds is fighting, and isn't stuck.
local HIT_LATELY = 2
-- A melee bot boosts until the closest part of its enemy is this many studs away, or on wheels or tracks, which take longer
-- to turn back, until its middle is this many. It starts with at least this share of its meter.
local BOOSTS_BEYOND, DRIVES_BEYOND, BOOSTS_FROM = 60, 375, 0.5
-- How many seconds ahead a melee bot reckons with the way of its enemy: on wheels or tracks, and the most for any other.
local DRIVES_AHEAD, WALKS_AHEAD = 0.25, 1
-- On wheels or tracks it chases an enemy that goes faster than this share of its own speed, and lines up with any other.
-- Closer than this many studs it points more and more at one that can't step sideways.
BotBrain.CHASES_FROM = 0.15
local POINTS_WITHIN = 700
-- Its body follows its steering this many seconds late, so it steers that far ahead, and its own lag on top of that. It doesn't
-- count on more than this many radians a second.
BotBrain.LATE = 0.45
local FASTEST_TURN = 2
-- An enemy runs when it gets away at more than this share of the bot's own speed.
local RUNS = 0.3
-- A melee bot on wheels or tracks backs up when its enemy is more than this many studs inside the tightest circle it can
-- drive, until it points at it as closely as this, in radians.
local INSIDE, LINED_UP = 10, math.rad(20)
-- A flying bot wants its feet this many studs over the ground, each one a bit differently, and lets them be this far
-- off before it rises or sinks. It stays this far under its ceiling.
local CRUISE_LOW, CRUISE_HIGH, CRUISE_SLACK = 100, 140, 10
local HEADROOM = 200
-- Its feet are at least this far over the ground ahead by the time it gets there.
local CLEAR = 20

-- `roll` goes from 0 to 1, so the bots in one match differ a little.
function BotBrain.skill(roll: number): Skill
	local easiest, hardest = BotBrain.EASIEST, BotBrain.HARDEST
	return {
		miss = easiest.miss + (hardest.miss - easiest.miss) * roll,
		reaction = easiest.reaction + (hardest.reaction - easiest.reaction) * roll,
		holds = easiest.holds + (hardest.holds - easiest.holds) * roll,
		lag = easiest.lag + (hardest.lag - easiest.lag) * roll,
	}
end

-- The bots of a match with a new player in it stay at the easy end of the scale, and still differ a little.
function BotBrain.easySkill(roll: number): Skill
	return BotBrain.skill(roll * EASY_SHARE)
end

-- Which mech to fight, from how far away each one is. `current` is the one it fights now.
function BotBrain.pick<Mech>(distances: { [Mech]: number }, current: Mech?): Mech?
	local best: Mech? = nil
	local least = math.huge
	for mech, distance in distances do
		if distance < least then
			best, least = mech, distance
		end
	end
	local now = if current ~= nil then distances[current] else nil
	return if now and least > now * MUCH_CLOSER then current else best
end

-- How far a shot goes past its target, in studs. `roll` goes from -1 to 1.
function BotBrain.miss(skill: Skill, distance: number, roll: number): number
	return math.tan(math.rad(skill.miss)) * distance * roll
end

-- How far away an enemy counts for a bot, in studs. A hurt bot counts a weak one as closer, because destroying that one
-- repairs it. `own` and `theirs` are how much of their Power each has left, from 0 to 1.
function BotBrain.feelsLike(distance: number, own: number, theirs: number): number
	return if own <= HURT then distance * theirs else distance
end

-- The range a bot keeps its distance by, from how far all its guns reach.
function BotBrain.distance(reach: number): number
	return math.min(reach, FIGHTS_WITHIN)
end

-- How far off a bot wants to be, in studs, for the parts its mech still has, and whether it fights up close. It does
-- while its blades and punching arms are at least as many as its other guns, and then has to get as close as the one with
-- the shortest reach needs. Otherwise it stands where all its guns hit, and not farther than the bot can aim.
function BotBrain.range(parts: { Fitted }): (number, boolean)
	local melee, guns = 0, 0
	local close, all = math.huge, math.huge
	for _, part in parts do
		local gun = part.gun
		if gun then
			all = math.min(all, gun.range)
		end
		if part.cut then
			melee += 1
			close = math.min(close, BotBrain.TOUCHING)
		elseif gun and gun.punch then
			melee += 1
			close = math.min(close, gun.range)
		elseif gun and not gun.mend then
			guns += 1
		end
	end
	if melee > 0 and melee >= guns then
		return close, true
	end
	return if all == math.huge then BotBrain.TOUCHING else BotBrain.distance(all), false
end

-- Whether a melee bot that is against its enemy is fighting there, and so doesn't count as stuck. `sinceHit` is how many
-- seconds ago it last cut, punched or fired. One that gets nowhere there backs out and comes again.
function BotBrain.isHitting(isMelee: boolean, sinceHit: number): boolean
	return isMelee and sinceHit < HIT_LATELY
end

-- How high over the ground a flying bot wants to be, in studs. `roll` goes from 0 to 1.
function BotBrain.cruise(roll: number): number
	return CRUISE_LOW + (CRUISE_HIGH - CRUISE_LOW) * roll
end

-- Whether a flying bot holds jump, to rise, and whether it holds sink. With neither it keeps its height. `over` is how
-- high its feet are over the ground under it and ahead of it, `cruise` how high it wants to be, and `room` how far its
-- feet are under its ceiling, all in studs.
function BotBrain.fly(over: number, cruise: number, room: number): (boolean, boolean)
	local goal = math.min(cruise, over + room - HEADROOM)
	return over < goal - CRUISE_SLACK, over > goal + CRUISE_SLACK
end

-- Whether a bot in the air has to rise on the spot first, because it would fly into the ground ahead. `over` is how high its
-- feet are over that, `lift` and `speed` how fast it rises and flies, and `away` how far ahead it can count on.
function BotBrain.risesFirst(over: number, lift: number, speed: number, away: number): boolean
	return (CLEAR - over) / lift > away / speed
end

-- Where to walk, as shares of full speed: toward the target, and sideways around it. `side` is 1 or -1. A melee bot
-- goes straight ahead however close it is, because `distance` is from middle to middle and big mechs touch far apart.
function BotBrain.walk(distance: number, range: number, side: number, isMelee: boolean?): (number, number)
	if isMelee or distance > range * FAR then
		return 1, 0
	elseif distance < range * NEAR then
		return -0.7, side * 0.7
	end
	return 0, side
end

-- Whether holding the boost key does anything, see below. It starts with enough left in the meter to be worth it.
function BotBrain.canBoost(meter: number, isOn: boolean, thrusts: boolean): boolean
	return thrusts or (if isOn then meter > 0 else meter >= BOOSTS_FROM)
end

-- Whether a bot holds the boost key: a melee bot on its way in does, as a player would. `far` is how many studs are left.
-- Close to its enemy it lets go, or it shoots past, unless that one runs: `away` is how fast it gets away, as a share of the
-- bot's own speed. Once `meter` is empty it lets go too, or it never fills again. Not with thrusters, though: `thrusts` says
-- that it has some, and they push for as long as the key is held. `strafes` is whether it walks any way it likes, and `isOn`
-- whether it holds the key now.
function BotBrain.boosts(
	isClosingIn: boolean,
	far: number,
	strafes: boolean,
	meter: number,
	isOn: boolean,
	away: number,
	thrusts: boolean
): boolean
	local closest = if strafes then BOOSTS_BEYOND else DRIVES_BEYOND
	return isClosingIn and (far > closest or away > RUNS) and BotBrain.canBoost(meter, isOn, thrusts)
end

-- A melee bot goes for where its enemy will be after this many seconds, or it only ever gets to where that one was. A walker
-- counts until it is there: `far` is how many studs away the middle of its enemy is and `speed` how fast it goes with the
-- boost. A car or a tank can't step sideways, so when it counts too far ahead and its enemy turns, it shoots past.
function BotBrain.lead(far: number, speed: number, strafes: boolean): number
	return if strafes then math.clamp((far - BOOSTS_BEYOND) / speed, 0, WALKS_AHEAD) else DRIVES_AHEAD
end

-- How a melee bot on wheels or tracks wants to go to catch an enemy, in studs a second. `way` is the way to it and `going`
-- how that one goes, both flat. At high speed tires need hundreds of studs to turn, so the bot keeps up with its enemy
-- sideways and closes in no faster than it can brake with its `grip`. `top` is the fastest it can go. An enemy that
-- `strafes` keeps going sideways. Any other drives where it points, so the bot ends up behind it.
function BotBrain.chase(way: Vector3, going: Vector3, strafes: boolean, grip: number, top: number): Vector3
	local far = way.Magnitude
	if far < 1 then
		return going
	end
	local ahead = way.Unit
	local along = going:Dot(ahead)
	local across = going - ahead * along
	local fastest = math.sqrt(math.max(top ^ 2 - across:Dot(across), 0)) - along
	local closing = math.max(math.min(math.sqrt(2 * grip * far), fastest), 0)
	local share = if strafes then 1 else math.min(far / POINTS_WITHIN, 1)
	return ahead * (along + closing) + across * share
end

-- The course it wanted `lag` seconds ago. `courses` has them all, the newest first and one every `seconds`, and drops the ones
-- that are older than that.
function BotBrain.late(courses: { Vector3 }, lag: number, seconds: number): Vector3
	local steps = lag / seconds
	local last = math.floor(steps) + 2
	for index = #courses, last + 1, -1 do
		courses[index] = nil
	end
	return courses[math.min(last - 1, #courses)]:Lerp(courses[math.min(last, #courses)], steps % 1)
end

-- How fast the way it wants to go turns, in radians a second, from its `heading` now, the `last` one `seconds` ago, and how
-- fast it turned then. That counts for half, or it would jerk with every new part it goes for.
function BotBrain.turning(heading: number, last: number, turned: number, seconds: number): number
	local change = (heading - last + math.pi) % (2 * math.pi) - math.pi
	return (turned + math.clamp(change / seconds, -FASTEST_TURN, FASTEST_TURN)) / 2
end

-- Wheels and tracks can't step sideways, so in range they weave: they point off their target and drive ahead up to the
-- near end of the distance they keep, and backward up to the far end, which takes them around it. `gear` is 1 ahead or
-- -1 backward.
function BotBrain.gear(distance: number, range: number, gear: number): number
	if distance >= range * WEAVE_FAR then
		return 1
	elseif distance <= range * WEAVE_NEAR then
		return -1
	end
	return gear
end

-- The gear of a melee bot on wheels or tracks on its way to a spot `far` studs away and `off` radians to one side. Ahead it
-- can't turn to anything inside `circle`, the radius of the tightest circle it drives, and would go around it forever.
-- So it backs up until it points at it.
function BotBrain.lineUp(far: number, off: number, circle: number, gear: number): number
	if gear < 0 then
		return if off > LINED_UP then -1 else 1
	end
	local aside, ahead = far * math.sin(off), far * math.cos(off)
	local inside = circle - math.sqrt((aside - circle) ^ 2 + ahead ^ 2)
	return if inside > INSIDE then -1 else 1
end

-- Which way it points while it weaves, as shares toward the target and sideways around it, like `walk`. `side` is 1 or
-- -1. The angle flips with the gear, so it gets farther around both ahead and backward.
function BotBrain.weave(side: number, gear: number): (number, number)
	local angle = math.rad(WEAVE) * side * gear
	return math.cos(angle), math.sin(angle)
end

return BotBrain
