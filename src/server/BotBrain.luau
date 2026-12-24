--!strict
-- What a bot decides: who it fights, how well it aims, where it walks and when it repairs. No Roblox objects, so Lune can test it.
local BotBrain = {}

-- `miss` is how far off a bot's aim can be, in degrees. `reaction` is for how many seconds it sees a mech before it
-- fires. It stops to repair once it has less than `repairsBelow` of its health left, from 0 to 1.
export type Skill = { miss: number, reaction: number, repairsBelow: number }

-- Starting values to tune in playtests. The easiest one is for the first fight's target.
BotBrain.EASIEST = { miss = 8, reaction = 1.5, repairsBelow = 0.4 } :: Skill
BotBrain.HARDEST = { miss = 2, reaction = 0.4, repairsBelow = 0.8 } :: Skill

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
-- It drives backward once it is this share of its range away, so it stays about as far off as a walking bot that circles.
local WEAVE_NEAR = 0.7
-- With less Scrap than this, a repair isn't worth standing still for.
local LEAST_SCRAP = 20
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
		repairsBelow = easiest.repairsBelow + (hardest.repairsBelow - easiest.repairsBelow) * roll,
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

-- Whether to stop for a repair. `condition` is how much of its health the mech has left, from 0 to 1. `isSafe` is when
-- it sees no enemy and wasn't hit for a moment.
function BotBrain.wantsRepair(skill: Skill, condition: number, scrap: number, isSafe: boolean): boolean
	return isSafe and scrap >= LEAST_SCRAP and condition < skill.repairsBelow
end

-- The range a bot keeps its distance by, from how far all its guns reach.
function BotBrain.distance(reach: number): number
	return math.min(reach, FIGHTS_WITHIN)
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

-- Where to walk, as shares of full speed: toward the target, and sideways around it. `side` is 1 or -1.
function BotBrain.walk(distance: number, range: number, side: number): (number, number)
	if distance > range * FAR then
		return 1, 0
	elseif distance < range * NEAR then
		return -0.7, side * 0.7
	end
	return 0, side
end

-- Wheels and tracks can't step sideways, so in range they weave: they point off their target and drive ahead up to the
-- near end of the distance they keep, and backward up to the far end, which takes them around it. `gear` is 1 ahead or
-- -1 backward.
function BotBrain.gear(distance: number, range: number, gear: number): number
	if distance >= range * FAR then
		return 1
	elseif distance <= range * WEAVE_NEAR then
		return -1
	end
	return gear
end

-- Which way it points while it weaves, as shares toward the target and sideways around it, like `walk`. `side` is 1 or
-- -1. The angle flips with the gear, so it gets farther around both ahead and backward.
function BotBrain.weave(side: number, gear: number): (number, number)
	local angle = math.rad(WEAVE) * side * gear
	return math.cos(angle), math.sin(angle)
end

return BotBrain
