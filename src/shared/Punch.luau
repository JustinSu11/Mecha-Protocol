--!strict
-- How an arm throws a punch, as numbers: when it lands and how its shoulder, elbow and wrist turn meanwhile. The server
-- and every device use this, so the fist arrives when the damage does.
local Punch = {}

export type Pose = {
	-- How far the upper arm swings forward from hanging straight down, and how far the elbow and the wrist bend, in degrees.
	shoulder: number,
	elbow: number,
	wrist: number,
	-- How far the arm has turned toward its target, from 0 to 1.
	aim: number,
	-- How far the fist has slid out of the forearm on its rod, in studs.
	out: number,
}
type Point = { x: number, y: number, z: number }

-- How long it winds up before it lands, in seconds, so the other player can see it coming.
Punch.WIND = 0.3
-- When the arm is furthest back, until when it stays out after it landed, and when it hangs again, in seconds.
local BACK, HOLD, DONE = 0.18, 0.42, 0.9

-- The lengths of the upper arm, of the forearm and of the fist, in studs.
Punch.UPPER, Punch.FORE, Punch.HAND = 21, 27, 15
Punch.LENGTH = Punch.UPPER + Punch.FORE + Punch.HAND
-- How the arm hangs when it rests. `models/kit/punch.py` builds every arm like this.
Punch.REST = { shoulder = -15, elbow = 34, wrist = -8, aim = 0, out = 0 } :: Pose
-- The furthest an elbow bends, in degrees. Past about 100 the forearm goes through the upper arm.
local BENT = 96
local WOUND: Pose = { shoulder = -47, elbow = BENT, wrist = -8, aim = 0.5, out = 0 }

local function along(from: Point, degrees: number, length: number): Point
	local angle = math.rad(degrees)
	return { x = from.x, y = from.y - math.cos(angle) * length, z = from.z - math.sin(angle) * length }
end

-- The joints of an arm that rests, in studs from the middle of its block: right, up and back.
local shoulder: Point = { x = 0, y = 28, z = 3 }
local elbow = along(shoulder, Punch.REST.shoulder, Punch.UPPER)
Punch.JOINTS = {
	shoulder = shoulder,
	elbow = elbow,
	wrist = along(elbow, Punch.REST.shoulder + Punch.REST.elbow, Punch.FORE),
}

-- The pose in which the fist touches something `distance` studs from the shoulder: the elbow stays bent for a target
-- that is close, and the fist slides out for one that is further away than the arm is long. Closer than the elbow can
-- bend (about 45 studs), the fist goes into the target.
function Punch.landed(distance: number): Pose
	local a, b = Punch.UPPER, Punch.FORE + Punch.HAND
	local nearest = math.sqrt(a * a + b * b + 2 * a * b * math.cos(math.rad(BENT)))
	local reached = math.clamp(distance, nearest, a + b)
	local lean = math.acos(math.clamp((a * a + reached * reached - b * b) / (2 * a * reached), -1, 1))
	local bend = math.acos(math.clamp((reached * reached - a * a - b * b) / (2 * a * b), -1, 1))
	return {
		shoulder = 90 - math.deg(lean),
		elbow = math.deg(bend),
		wrist = 0,
		aim = 1,
		out = math.max(0, distance - Punch.LENGTH),
	}
end

local function mix(from: Pose, to: Pose, share: number): Pose
	local function between(a: number, b: number): number
		return a + (b - a) * share
	end
	return {
		shoulder = between(from.shoulder, to.shoulder),
		elbow = between(from.elbow, to.elbow),
		wrist = between(from.wrist, to.wrist),
		aim = between(from.aim, to.aim),
		out = between(from.out, to.out),
	}
end

-- When a punch is over and the arm hangs again. An arm that punches faster than that is back in time for its next one.
function Punch.ends(cooldown: number): number
	return math.min(DONE, cooldown)
end

-- The arm `seconds` after a punch began, at something `distance` studs from its shoulder.
function Punch.pose(seconds: number, cooldown: number, distance: number): Pose
	local ends = Punch.ends(cooldown)
	if seconds <= 0 or seconds >= ends then
		return Punch.REST
	end
	local landed = Punch.landed(distance)
	if seconds < BACK then
		-- Fast at first, then it hangs back for a moment.
		return mix(Punch.REST, WOUND, 1 - (1 - seconds / BACK) ^ 2)
	elseif seconds < Punch.WIND then
		-- Slow at first and fastest when it lands.
		return mix(WOUND, landed, ((seconds - BACK) / (Punch.WIND - BACK)) ^ 2)
	elseif seconds < HOLD then
		return landed
	end
	local share = (seconds - HOLD) / (ends - HOLD)
	return mix(landed, Punch.REST, share * share * (3 - 2 * share))
end

-- How far into a punch a device is that heard of it `since` seconds ago, when it still had `lead` seconds until it
-- landed. The message takes a moment, so the wind-up is a little faster there and the fist still lands on time.
function Punch.clock(since: number, lead: number): number
	return if since < lead then since / lead * Punch.WIND else since - lead + Punch.WIND
end

return Punch
