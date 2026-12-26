--!strict
-- Moves the models of legs and wheels on this player's device. The solid blocks that get hit stay put.
-- The body rides on whatever carries it: legs, wheels, tracks, rotors or wings. It sways when the mech starts, stops,
-- turns, fires a heavy gun or gets hit, and a mech on nothing but rotors and wings bobs and banks into its turns.
-- Legs take real steps: a foot stays where it lands while it carries the mech, then lifts, swings forward and stomps.
-- Every foot that lands makes the body drop and lean toward it, and it lags behind when the mech starts, stops or
-- gets shoved. Only the models move, never the camera.
-- On uneven ground each foot goes to the ground under it and lies flat on it, and the body settles so the lower one gets
-- there.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fork = require(Shared:WaitForChild("Fork"))
local Gait = require(Shared:WaitForChild("Gait"))
local LegSkin = require(Shared:WaitForChild("LegSkin"))
local MechDrive = require(Shared:WaitForChild("MechDrive"))
local Pace = require(Shared:WaitForChild("Pace"))
local Parts = require(Shared:WaitForChild("Parts"))
local Recoil = require(Shared:WaitForChild("Recoil"))
local Nearby = require(script.Parent:WaitForChild("Nearby"))
local Stomp = require(script.Parent:WaitForChild("Stomp"))
local Suspension = require(script.Parent:WaitForChild("Suspension"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local Walk = {}

-- Slower than this counts as standing still, in studs per second.
local STILL = 0.5
-- A mech at rest that rises or falls faster than this has left the ground, in studs per second.
local STILL_FALL = 5
-- One that moves further than this in a frame isn't at rest, whatever its speed says, in studs. On other devices its place
-- can arrive before its speed.
local STILL_MOVE = 0.05
-- Below this speed a mech takes shorter steps instead of slower ones, in studs per second.
local SHUFFLE = 15
-- The furthest a foot goes around the middle of a turning mech in half a step, in radians. A mech that turns on the
-- spot takes more steps instead.
local TURN_STEP = 0.7
-- A mech that turns slower than this walks straight, in radians per second.
local STRAIGHT = 1e-3
-- How quickly feet follow a change of direction, and how quickly legs fall into step and come to rest. Per second.
local STEER, EASE = 8, 6
-- How quickly legs tuck up in the air, and how quickly they come down on landing. Per second.
local TAKE_OFF, TOUCH_DOWN = 5, 20
-- Closer than this to where it is going, a blend is finished.
local DONE = 0.01
-- Legs that go out to the side, such as spider legs, stretch as far as this share of their length while they walk, so
-- they still reach the ground when the body bounces. As shares of how high the hip is: how close a foot on the ground
-- gets to its hip, and their shortest stroke.
local STRETCHED, CLOSEST, LEAST_STROKE = 0.98, 0.41, 0.3
-- How close the ankle of such a leg gets to its hip, as a share of the leg's length.
local ANKLE_ROOM = 0.2
-- How much of the distance between two of them stays free while they swing past each other, and what they always get to
-- move in, in studs.
local SHIN_ROOM, LEAST_ROOM = 14, 8
-- With less room than this for two neighbors that swing opposite ways, as a share of how high the hip is, their steps
-- would get so short and quick that the legs flicker. Then all legs on one side of the mech step together, and those on
-- the other side half a step later. A step runs along the side like a ripple: each leg is this share of a cycle behind for
-- every length of its hip's height that it stands further back.
local LEAST_SWING, RIPPLE = 1.1, 0.06
-- The most full cycles legs that go out to the side take in a second. Past that, the feet slide a little. Mech
-- Revolution's spider legs take 1.75, and Justin wants ours slower. With a lower limit than this, feet would also slide on
-- a mech that just walks to the side.
local QUICKEST = 1.5
-- When the mech turns on the spot, legs that go out to the side point away from a place this far past its middle, as a
-- share of how high the hip is, so each step has the longest way.
local TURN_CENTER = 1
-- How far those legs spread in the air, as a share of the leg's length.
local SPREAD = 0.12
-- When such a mech drops below this speed, in studs per second, or lands slower than that, half of its feet step back to
-- where they rest, then the other half. How long one such step takes, in seconds, and how high it is, as a share of the leg's length.
-- After a landing all feet first stand for `LANDED` seconds.
local HALT, HALT_TIME, HALT_LIFT, LANDED = 25, 0.24, 0.12, 0.1
-- A mech that speeds up past this while its feet step home walks on from where they are. It is above HALT, so a speed that
-- wavers around that doesn't start and stop the steps. A lifted foot makes up for the difference this fast, per second.
local RESUME, CATCH_UP = 30, 8
-- A foot that is left further behind than this, or that the mech walked over until it is closer to its hip than this, comes
-- up this fast and catches up right away. The first two are shares of how high the hip is, and the last is in lengths of its
-- leg per second.
local TOO_FAR, WALKED_OVER, HOP = 1.8, 0.36, 1
-- The fastest such a foot goes, seen from the mech, in lengths of its leg per second. When the mech suddenly turns the other
-- way, its feet would jump to the other end of their step.
local SWIFTEST = 12
-- The fastest the thigh and the shin of a lifted leg turn, in radians per second: 15 degrees in a frame at 60 a second. In
-- Mech Revolution a thigh turns about 15.5 at most.
local WHIP = math.rad(15) * 60
-- The fastest such a foot tips over, in radians per second.
local TIP = WHIP / 2
-- A foot higher than this share of its leg's length is in the air.
local OFF_GROUND = 0.03
-- A foot that lands with less force than this makes no stomp. A walking step has 1.
local SOFTEST = 0.25
-- A landing at this speed, in studs per second, stomps as hard as a walking step. Faster ones stomp harder, up to a point.
local STEP_FALL, HARDEST = 60, 2.5
-- A leg stands on the ground if its sole is this close to the mech's lowest point, in studs.
local FOOT_ROOM = 2
-- How far a foot reaches up and down to uneven ground, and how far the body settles for the lowest one. All are shares
-- of the leg's length. The mech rides over the highest ground, so feet mostly reach down. Claude's picks, like the ones
-- below.
local REACH_UP, REACH_DOWN, MOST_SAG = 0.4, 0.7, 0.5
-- Legs that go out to the side stand far apart, so on a steep hill the low ones need to reach much further.
local REACH_DOWN_WIDE = 1.1
-- The most a foot tilts to lie on a slope, in radians, and how quickly it goes to new ground. Per second.
local MOST_TILT, FIND = math.rad(35), 14
-- The mech's solid blocks ride a little over the highest ground under it. So the model of each wheel and track goes down to
-- the ground below it, like on a suspension: at most this share of its height, and at most this fast, in studs per second.
local TRAVEL, DROP_SPEED = 0.8, 90
-- How far from the middle of a wheel or track it looks for the ground, as shares of its length and width.
local WHEEL_LONG, TRACK_LONG, BASE_WIDE = 0.2, 0.35, 0.4
-- The most a track tips to lie on the ground, in radians.
local MOST_PITCH = math.rad(15)
-- How quickly a body follows the wheels that carry it down. Per second.
local SETTLE = 8
-- How quickly a body that settled for a low foot comes back up. Slow, so it doesn't pump with every step on a slope.
-- Per second.
local RISE = 2
-- A body closer to rest and slower than this has stopped bouncing. In studs, and in studs per second.
local SETTLED, SETTLED_SPEED = 0.005, 0.05
-- About how tall a mech is, in studs, to compare how far its top leans with how far it drops.
local TALL = 100
-- Another player's mech arrives in uneven jumps. One that covers more than this many seconds of travel at once was put
-- somewhere else.
local LONGEST_JUMP = 0.25
-- A change of speed this big within one frame is a mech that was put somewhere else, in studs per second.
local PLACED = 100 * Pace
-- The joints of the legs that stand bent, at rest and in the space of their block. A plain leg has none.
type Rest = {
	hip: Vector3,
	knee: Vector3,
	ankle: Vector3,
	tip: Vector3,
	pole: Vector3,
	step: number,
	width: number,
	fan: number,
	point: boolean?,
}
local RESTS: { [string]: Rest } = {}
for job, shape in LegSkin.SHAPES do
	local function at(point: { x: number, y: number, z: number }): Vector3
		return Vector3.new(point.x, point.y, point.z)
	end
	RESTS[job] = {
		hip = at(shape.hip),
		knee = at(shape.knee),
		ankle = at(shape.ankle or shape.tip),
		tip = at(shape.tip),
		pole = at(shape.pole),
		step = shape.step,
		width = shape.width,
		fan = shape.fan,
		point = shape.point,
	}
end
-- How deep a skating mech crouches and how far its body rolls from side to side, in studs and radians, and how quickly
-- it changes between walking and skating. Per second.
local CROUCH, SKATE_LEAN, SWITCH = 3, math.rad(3), 5
-- How far a skating leg pushes out to its side and back, and how far it glides ahead, in studs. One push with each
-- leg covers `GLIDE` studs. Slower than `FULL_PUSH` studs per second, it pushes less.
local PUSH_OUT, PUSH_BACK, GLIDE_AHEAD, GLIDE, FULL_PUSH = 4, 8, 3, 110 * Pace, 60 * Pace
-- The furthest the feet of a skating mech turn away from its front, in radians.
local MOST_YAW = math.rad(60)
-- A mech that skates this far away from its front, in radians, rolls backward. Straight sideways is still forward, so
-- the feet never flip while it strafes.
local BACKWARD = math.rad(120)
local WHEELS: { [string]: boolean } = { Wheel = true }
-- A mech on nothing but rotors and wings bobs on its air cushion: how far up and down, in studs, and how long one bob takes,
-- in seconds. It also rolls a little from side to side, more slowly. Claude's picks.
local HOVER_BOB, HOVER_BOB_TIME, HOVER_ROLL, HOVER_ROLL_TIME = 0.8, 2.6, math.rad(0.8), 3.4
-- How fast the fan of a drone spins, in radians per second: when the mech stands, and how much faster for each
-- stud per second it goes. Claude's picks.
local FAN_IDLE, FAN_PER_SPEED = 12, 0.15 / Pace
-- How fast the blades of a rotor or a wing spin, in radians per second: on the ground and in the air. Claude's picks.
local BLADES_GROUND, BLADES_AIR = 6, 30
local BLADES: { [string]: boolean } = { Rotor = true, Wing = true }
-- A mech that turns slower than this, in radians per second, counts as not turning, so its treads can rest.
local STILL_TURN = 0.05
-- How far it banks into a turn for each stud per second squared it is pushed sideways, and the most, in radians.
local HOVER_BANK, MOST_BANK = 0.002 / Pace, math.rad(6)
-- A mech that its thrusters carry leans the way it flies, like a helicopter: by this much for each stud per second, up
-- to MOST_BANK, and this quickly. Claude's choice.
local FLY_LEAN, FLY_EASE = math.rad(0.1) / Pace, 4
-- A mech on wings also points up as it climbs and down as it dives, along its way, all of it from `PLANE_SPEED` studs per
-- second forward. It banks into its turns by `PLANE_BANK` for each stud per second squared it is pushed sideways. Then
-- the most it points up or down and the most it banks. Claude's choices.
local PLANE_SPEED, PLANE_BANK, MOST_PLANE_PITCH, MOST_PLANE_BANK = 40 * Pace, 0.005 / Pace, math.rad(25), math.rad(30)
-- A mech without legs that lands this fast, in studs per second, drops its body as far as a walking step would on legs
-- half its height. Slower landings drop it less, and faster ones more, up to `HARDEST` times.
local LANDING_SHARE = 0.5

type Footing = { at: Vector3, height: number, normal: Vector3 }

-- How often a mech of another player looks for the ground, in seconds.
local LOOK_EVERY = 1 / 20

type Pace = {
	-- Where the mech was the last time, in the world.
	at: Vector3,
	-- How many full cycles the legs have walked, and how far the mech has gone, seen from itself, in studs.
	walked: number,
	rolled: Vector3,
	-- Which way the ground moves under the mech and how fast it turns, seen from the mech and smoothed.
	drive: Vector3,
	turn: number,
	-- How much the legs are in step, and how far they are tucked up. Both from 0 to 1.
	step: number,
	air: number,
	-- How long its steps are, as a share of full ones. Legs that would hit each other take shorter and quicker steps.
	short: number,
	-- The share of a step that its feet spend on the ground. A mech that runs has less.
	duty: number,
	-- How much it skates instead of walks, from 0 to 1, how far it has skated, in studs, and how far its feet are
	-- turned to the left of its front, in radians.
	skate: number,
	-- How far down it crouches, from 0 to 1, as other players see it.
	crouch: number,
	skated: number,
	yaw: number,
	-- The fastest it fell since it left the ground, in studs per second.
	fall: number,
	-- How far its furthest foot is from its middle, in studs.
	span: number,
	-- How far the body is above where it rests, in studs, and how fast it moves.
	dip: number,
	dipSpeed: number,
	-- How far the body leans, as the way its top goes seen from the mech, in radians, and how fast that changes.
	lean: Vector3,
	leanSpeed: Vector3,
	-- How fast it went over the ground when it was last looked at.
	went: Vector3,
	-- The legs are at rest. Moving a joint costs physics time, so they are left alone.
	resting: boolean,
	-- How long it has hovered, in seconds, for its bob.
	hum: number,
	-- How far a mech that its thrusters carry leans the way it flies, as `lean`.
	glide: Vector3,
	-- How far the ground under each track has gone along it, in studs, and how far the fans of drones turned, in
	-- radians.
	treads: { [BasePart]: number },
	whirl: number,
	-- The same for the blades of rotors and wings.
	blades: number,
	raised: { [BasePart]: boolean },
	-- Whether its feet are away from where they rest, because it walks or is in the air. How long they have been stepping
	-- back since it stopped or landed, in seconds, and where they were then, measured from where they rest. The half that
	-- was in the air goes first.
	apart: boolean,
	halting: number?,
	first: number,
	stances: { [BasePart]: Vector3 },
	-- Where each of those feet was on the last frame, and how far it still is from where the walk wants it, because the mech
	-- started to walk or walked on in the middle of a step home. Whether that happened on the last frame.
	places: { [BasePart]: Vector3 },
	behinds: { [BasePart]: Vector3 },
	resumed: boolean?,
	-- How far it had walked by then.
	began: number,
	-- Which way each of those feet tips, seen from the mech, and how far in radians.
	tips: { [BasePart]: Vector3 },
	-- How high the ground under each foot is, in the world, and which way it faces.
	footings: { [BasePart]: Footing },
	-- How far the body settled so its lowest foot reaches the ground, in studs, and how far it should.
	sag: number,
	sink: number,
	-- Where the body is, as a move away from rest, and whether it moved since the struts were last put in place.
	seat: CFrame,
	reseats: boolean,
	-- How far each wheel and track is under its block, in studs, and how far a track is tipped, in radians.
	drops: { [BasePart]: number },
	pitches: { [BasePart]: number },
	-- Whether every wheel and track is where it should be, and how far down the highest one of them is.
	level: boolean,
	least: number,
	-- Whether any of them found the ground in this frame, and in the last one.
	found: boolean,
	stood: boolean,
	-- Whether it stood on the ground at the last look, and how many seconds ago that was.
	grounded: boolean,
	looked: number,
	-- How long the time between its last two looks was.
	since: number,
}

-- Below this, the up of its body points too far sideways for its legs to step: about 45 degrees.
local TIPPED = 0.7
local paces: { [Model]: Pace } = {}
-- The furthest a leg fans out while it walks, in studs.
local MOST_FAN = 16
-- Leaves out how high something is.
local FLAT = Vector3.new(1, 0, 1)
-- The legs of the mech that is being animated, where each one's sole is and how the ground moves under it.
-- `fans` is how far a sole is from where it rests because its leg fans out, `longs` and `wides` how big the foot is
-- along and across its way, and `orders` its turn to step. `beside` counts the legs on its side that step together with it,
-- and `strokes` is how far ahead and back it can put its foot.
local legs: { BasePart } = {}
local angles: { number } = {}
local soles: { Vector3 } = {}
local flows: { Vector3 } = {}
local fans: { Vector3 } = {}
local longs: { number } = {}
local wides: { number } = {}
local orders: { number } = {}
local beside: { number } = {}
local strokes: { number } = {}

-- How long something of this size is along a direction in its own space.
local function extent(size: Vector3, axis: Vector3): number
	return math.abs(axis.X) * size.X + math.abs(axis.Y) * size.Y + math.abs(axis.Z) * size.Z
end

local function approach(value: number, goal: number, rate: number, seconds: number): number
	local next = goal + (value - goal) * math.exp(-rate * seconds)
	return if math.abs(next - goal) < DONE then goal else next
end

-- A frame at `at` that looks along `look` and keeps `pole` on the same side, so a piece never twists around itself.
local function facing(at: Vector3, look: Vector3, pole: Vector3, spare: Vector3): CFrame
	local right = look:Cross(pole)
	if right.Magnitude < 0.05 then
		right = look:Cross(spare)
	end
	return CFrame.lookAlong(at, look, right:Cross(look))
end

-- A frame at `at` that looks along `look` and has `axis` on its right.
local function hinged(at: Vector3, look: Vector3, axis: Vector3): CFrame
	return CFrame.lookAlong(at, look.Unit, axis:Cross(look))
end

-- Where a leg's hip and sole are at rest, in the space of its block.
local function ends(block: BasePart): (Vector3, Vector3)
	local rest = RESTS[Parts.jobs[block.Name]]
	if rest then
		return rest.hip, rest.tip
	end
	local hip = Vector3.yAxis * block.Size.Y / 2
	return hip, -hip
end

-- A leg's place when the mech's legs are counted around its middle. Every other one steps at the same time, so a leg
-- never lifts together with the one next to it.
local function orderOf(leg: number): number
	local order = 1
	for other, angle in angles do
		if angle < angles[leg] or (angle == angles[leg] and other < leg) then
			order += 1
		end
	end
	return order
end

-- Whether a leg goes out to the side, as four-legged and spider legs do. Their knees bend up.
local function isWide(block: BasePart): boolean
	local rest = RESTS[Parts.jobs[block.Name]]
	return rest ~= nil and rest.pole.Y > 0.5
end

-- How far out from its hip the tip of a leg that goes out to the side gets, in studs, `high` above where it rests. It
-- keeps a bend in its knee.
local function reachOut(block: BasePart, high: number): number
	local rest = RESTS[Parts.jobs[block.Name]]
	local arm = ((rest.hip - rest.knee).Magnitude + (rest.knee - rest.ankle).Magnitude) * STRETCHED
	local down = rest.hip.Y - rest.ankle.Y - high
	local longest = math.sqrt(math.max(arm * arm - down * down, 0)) + rest.tip.X - rest.ankle.X
	return math.min(longest, Gait.SPRAWL.reach * (rest.hip.Y - rest.tip.Y))
end

-- How far ahead and back a leg that goes out to the side can put its foot on the ground, in studs. `out` is how far its
-- foot is from its hip in the middle of a step, and `way` is how the ground moves under it.
local function strokeOf(block: BasePart, out: Vector3, way: Vector3): number
	local rest = RESTS[Parts.jobs[block.Name]]
	local hip = rest.hip.Y - rest.tip.Y
	local along, far, close = math.abs(out:Dot(way)), reachOut(block, 0), CLOSEST * hip
	local across = out:Dot(out) - along * along
	local stroke = math.sqrt(math.max(far * far - across, 0)) - along
	if across < close * close then
		stroke = math.min(stroke, along - math.sqrt(close * close - across))
	end
	return math.max(stroke, LEAST_STROKE * hip)
end

-- Whether legs that go out to the side sit too close together to swing past each other.
local function isCrowded(): boolean
	local isTight, left, right = false, false, false
	for one, block in legs do
		local rest = soles[one] - fans[one]
		left, right = left or rest.X < 0, right or rest.X >= 0
		if isWide(block) then
			local shape = RESTS[Parts.jobs[block.Name]]
			local least = LEAST_SWING * (shape.hip.Y - shape.tip.Y)
			for other = one + 1, #legs do
				local at = soles[other] - fans[other]
				if isWide(legs[other]) and (at.X < 0) == (rest.X < 0) then
					isTight = isTight or math.abs(at.Z - rest.Z) * (1 + shape.fan) - SHIN_ROOM < least
				end
			end
		end
	end
	return isTight and left and right
end

-- The size of a leg's foot. Only the ones that stand bent are narrower than their block.
local function footSize(block: BasePart): Vector3
	local rest = RESTS[Parts.jobs[block.Name]]
	return if rest then Vector3.new(rest.width, block.Size.Y, block.Size.Z) else block.Size
end

-- How long the mech's steps can be, as a share of full ones, before two legs that swing opposite ways would touch.
local function roomToStep(longest: number): number
	local room = 1
	for one, sole in soles do
		local way = if flows[one].Magnitude > 1e-3 then flows[one].Unit else -Vector3.zAxis
		for other = one + 1, #legs do
			if (orders[one] + orders[other]) % 2 == 1 then
				local between = soles[other] - sole
				local along, aside = math.abs(between:Dot(way)), math.abs(between.X * way.Z - between.Z * way.X)
				local long, wide = (longs[one] + longs[other]) / 2, (wides[one] + wides[other]) / 2
				room = math.min(room, Gait.room(along, aside, long, wide, longest))
			end
		end
	end
	return room
end

-- Which way a sole is from the middle of the mech, in radians. Rounded to whole studs, so it never changes by itself.
-- It starts counting a little off the mech's right, where legs usually aren't.
local function angleOf(sole: Vector3): number
	return (math.atan2(math.floor(sole.Z + 0.3), math.floor(sole.X + 0.3)) + 0.3) % (2 * math.pi)
end

-- The joints that the mech of this moment turns. They all turn at the end of its step: after each turned joint, Roblox works out
-- the place of every part again as soon as someone asks for one.
local turned: { [Weld]: CFrame } = {}

local function move(joint: Weld, to: CFrame)
	turned[joint] = to
end

local function weld(block: BasePart, name: string): Weld?
	local joint = block:FindFirstChild(name)
	return if joint and joint:IsA("Weld") then joint else nil
end

-- Lets the body bounce for `seconds`. Returns where it is now, seen from the mech, as a move away from rest.
-- It drops straight down and leans around `hips`, how high the top of its legs is above its middle.
local function bounce(pace: Pace, hips: number, seconds: number, heft: number): CFrame
	pace.dip, pace.dipSpeed = Gait.settle(pace.dip, pace.dipSpeed, seconds, heft)
	local x, xSpeed = Gait.settle(pace.lean.X, pace.leanSpeed.X, seconds, heft)
	local z, zSpeed = Gait.settle(pace.lean.Z, pace.leanSpeed.Z, seconds, heft)
	pace.lean, pace.leanSpeed = Vector3.new(x, 0, z), Vector3.new(xSpeed, 0, zSpeed)
	if pace.lean.Magnitude > Gait.MOST_LEAN then
		pace.lean = pace.lean.Unit * Gait.MOST_LEAN
	end
	local far = math.max(math.abs(pace.dip), pace.lean.Magnitude * TALL)
	local fast = math.max(math.abs(pace.dipSpeed), pace.leanSpeed.Magnitude * TALL)
	if far < SETTLED and fast < SETTLED_SPEED then
		pace.dip, pace.dipSpeed, pace.lean, pace.leanSpeed = 0, 0, Vector3.zero, Vector3.zero
		return CFrame.identity
	end
	local angle = pace.lean.Magnitude
	-- Turning around this axis tips the top of the body the way it leans.
	local tip = if angle > 1e-6 then CFrame.fromAxisAngle(Vector3.new(z, 0, -x).Unit, angle) else CFrame.identity
	return CFrame.new(0, pace.dip + hips, 0) * tip * CFrame.new(0, -hips, 0)
end

-- Whether a mech flies on rotors or wings, or would.
local function hasAirSpeed(mech: Model): boolean
	local speed = mech:GetAttribute("AirSpeed")
	return typeof(speed) == "number" and speed > 0
end

-- Leans the body of a mech that its thrusters, rotors or wings carry the way it flies, and into its turns. `hips` is how
-- high it turns around. `floats` says that it is on nothing but rotors and wings, which also bank into their
-- turns while they don't fly.
local function glide(
	mech: Model,
	root: BasePart,
	pace: Pace,
	went: Vector3,
	hips: number,
	seconds: number,
	grounded: boolean,
	floats: boolean?
): CFrame
	local goal = Vector3.zero
	-- Turning left leans it to its left.
	local turning = pace.turn * went.Magnitude
	if not grounded and mech:GetAttribute("Lifting") == true then
		goal = went * FLY_LEAN - Vector3.xAxis * turning * HOVER_BANK
		goal = if goal.Magnitude > MOST_BANK then goal.Unit * MOST_BANK else goal
		if mech:GetAttribute("Glides") == true then
			local ahead = -went.Z
			local path = 0
			if ahead > 0 then
				local along = math.atan2(root.AssemblyLinearVelocity.Y, ahead) * math.min(ahead / PLANE_SPEED, 1)
				path = math.clamp(along, -MOST_PLANE_PITCH, MOST_PLANE_PITCH)
			end
			local bank = math.clamp(went.X * FLY_LEAN - turning * PLANE_BANK, -MOST_PLANE_BANK, MOST_PLANE_BANK)
			-- The nose-down lean of flying forward fades out as it climbs or dives.
			goal = Vector3.new(bank, 0, path + goal.Z * (1 - math.abs(path) / MOST_PLANE_PITCH))
		end
	elseif floats then
		goal = -Vector3.xAxis * math.clamp(turning * HOVER_BANK, -MOST_BANK, MOST_BANK)
	end
	pace.glide = goal + (pace.glide - goal) * math.exp(-FLY_EASE * seconds)
	local angle = pace.glide.Magnitude
	if angle < 1e-3 then
		return CFrame.identity
	end
	local tip = CFrame.fromAxisAngle(Vector3.new(pace.glide.Z, 0, -pace.glide.X).Unit, angle)
	return CFrame.new(0, hips, 0) * tip * CFrame.new(0, -hips, 0)
end

-- Raises a body that would dip or lean below the soles of its mech. Its blocks are solid, so on a mech that rides low
-- they would hit the ground with every step and stop it. One in the air on rotors or wings has room to bank and dive.
local function offGround(mech: Model, moved: CFrame, grounded: boolean): CFrame
	if not grounded and hasAirSpeed(mech) then
		return moved
	end
	local low, high = mech:GetAttribute("BodyLow"), mech:GetAttribute("BodyHigh")
	local height = mech:GetAttribute("Height")
	if typeof(low) ~= "Vector3" or typeof(high) ~= "Vector3" or typeof(height) ~= "number" then
		return moved
	end
	local down = extent((high - low) / 2, moved:VectorToObjectSpace(Vector3.yAxis))
	local lowest = (moved * ((low + high) / 2)).Y - down
	local ground = -height - MechDrive.hoverGap(mech)
	return if lowest < ground then CFrame.new(0, ground - lowest, 0) * moved else moved
end

-- How far a spot on the ground moved in this frame, seen from the mech, which went `gone` studs and turned by `angle`.
local function passedBy(spot: Vector3, gone: Vector3, angle: number): Vector3
	local cos, sin = math.cos(angle), math.sin(angle)
	local from = spot - gone
	return spot - Vector3.new(from.X * cos - from.Z * sin, spot.Y, from.X * sin + from.Z * cos)
end

-- Where a foot stands, seen from the mech and measured from where it rests, when it is `reach` studs ahead on its way
-- over the ground. `sole` is where it rests and `flow` is how the ground moves under it. A turning mech carries its
-- feet around the point it turns about, so their way is an arc.
local function ahead(pace: Pace, sole: Vector3, flow: Vector3, reach: number): Vector3
	local speed = flow.Magnitude
	if speed < 1e-3 then
		return Vector3.zero
	elseif math.abs(pace.turn) < STRAIGHT then
		return flow.Unit * reach
	end
	local fromX, fromZ = sole.X - pace.drive.Z / pace.turn, sole.Z + pace.drive.X / pace.turn
	local angle = reach * pace.turn / speed
	local cos, sin = math.cos(angle), math.sin(angle)
	return Vector3.new(fromX * cos + fromZ * sin - fromX, 0, fromZ * cos - fromX * sin - fromZ)
end

-- How far a leg's thigh or its shin is about to turn, whichever turns more, in radians.
local function turnOf(hip: Weld, knee: Weld?): number
	local before, after = hip.C0.Rotation, turned[hip].Rotation
	local _, most = before:ToObjectSpace(after):ToAxisAngle()
	if knee and turned[knee] then
		local _, bent = (before * knee.C0.Rotation):ToObjectSpace(after * turned[knee].Rotation):ToAxisAngle()
		most = math.max(most, bent)
	end
	return most
end

-- Puts a leg's foot `shift` from where it rests and `edge` above that, with its toes `roll` radians up from the way
-- it is `heading`, and turned `yaw` radians to the left. `tilt` lays the foot on a slope. The top of the leg goes
-- `carried` from where it rests, along with the body. Everything is in the block's own space. The knee bends toward
-- `pole`. Returns how much higher the top of the leg could be with this foot on the ground, in studs. Below 0, the foot
-- is out of reach by that much.
local function pose(
	block: BasePart,
	hipJoint: Weld,
	shift: Vector3,
	carried: Vector3,
	heading: Vector3,
	up: Vector3,
	pole: Vector3,
	edge: number,
	roll: number,
	yaw: number,
	tilt: CFrame
): number
	local hipRest, sole = ends(block)
	local hip = hipRest + carried
	local kneeJoint, kneeUp = weld(block, "Knee"), block:GetAttribute("Knee")
	if not kneeJoint or typeof(kneeUp) ~= "number" then
		-- A model in one piece points at its foot and slides in and out of the hip.
		local planted = sole + shift + up * edge
		local now = facing(planted, (planted - hip).Unit, pole, up)
		move(hipJoint, now * facing(sole, (sole - hipRest).Unit, pole, up):Inverse())
		return math.huge
	end
	local ankleJoint, ankleUp = weld(block, "Ankle"), block:GetAttribute("Ankle")
	local rest = RESTS[Parts.jobs[block.Name]]
	local kneeRest = if rest then rest.knee else Vector3.yAxis * kneeUp
	local ankleRest, target = sole, sole + shift + up * edge
	local footFrame = CFrame.identity
	if ankleJoint and typeof(ankleUp) == "number" then
		-- The foot tips around its lowest edge, which stays on the ground.
		local along = CFrame.fromAxisAngle(up, -yaw) * heading
		-- A leg that stands on one point tips around that.
		local wide = if rest and rest.point then 0 else extent(footSize(block), along)
		local tipped = up * (wide / 2 * math.sin(math.abs(roll)))
		footFrame = CFrame.new(target) * tilt * CFrame.new(tipped) * CFrame.fromAxisAngle(heading:Cross(up), roll)
		footFrame *= CFrame.fromAxisAngle(up, yaw) * CFrame.new(-sole)
		ankleRest = if rest then rest.ankle else Vector3.yAxis * ankleUp
		target = footFrame * ankleRest
		if rest and isWide(block) then
			-- With its ankle right at its hip, the knee would whip around. The foot leans out on its tip instead.
			local from = target - hip
			local room = ANKLE_ROOM * ((hipRest - kneeRest).Magnitude + (kneeRest - ankleRest).Magnitude)
			local short = math.sqrt(math.max(room ^ 2 - from.Y ^ 2 - from.Z ^ 2, 0)) - from.X
			if short > 0 then
				local lean = math.asin(math.min(short / (ankleRest - sole).Magnitude, 1))
				local tip = footFrame * sole
				footFrame = CFrame.new(tip) * CFrame.Angles(0, 0, -lean) * CFrame.new(-tip) * footFrame
				target = footFrame * ankleRest
			end
		end
	end
	local thigh, shin = (hipRest - kneeRest).Magnitude, (kneeRest - ankleRest).Magnitude
	local distance = (target - hip).Magnitude
	local line = (target - hip).Unit
	local angle, slide = Gait.bend(distance, thigh, shin)
	-- What the leg can't reach even when it slides out. The foot comes up by that much.
	local short = line * math.max(distance - thigh - shin - slide, 0)
	local side = pole - line * line:Dot(pole)
	if side.Magnitude < 0.05 then
		side = up - line * line:Dot(up)
	end
	side = side.Unit
	local top = hip + line * (slide / 2)
	local knee = top + (line * math.cos(angle) + side * math.sin(angle)) * thigh
	local below = knee + line * (slide / 2)
	-- Both pieces turn around the knee's own axis, which only follows the line from the hip to the foot. Their own
	-- direction can't set it: a shin that swung past straight down turned over, 180 degrees around its own length.
	local axis, restAxis = line:Cross(side), (ankleRest - hipRest):Cross(pole)
	local thighFrame = hinged(top, knee - top, axis) * hinged(hipRest, kneeRest - hipRest, restAxis):Inverse()
	local shinFrame = hinged(below, target - short - below, axis)
		* hinged(kneeRest, ankleRest - kneeRest, restAxis):Inverse()
	move(kneeJoint, thighFrame:Inverse() * shinFrame)
	move(hipJoint, thighFrame)
	if ankleJoint then
		move(ankleJoint, thighFrame:Inverse() * CFrame.new(-short) * footFrame)
	end
	-- A foot in the air counts as if it was already down, so the body is low enough by the time it lands.
	local down = target - up * edge - hip
	local under = -down:Dot(up)
	local aside = (down + up * under).Magnitude
	return math.sqrt(math.max(Gait.longest(thigh, shin) ^ 2 - aside ^ 2, 0)) - under
end

-- Whether the mech stands on the ground. Finding out takes five looks at the ground, one of them as wide as the mech, so one that
-- another player moves only looks every `LOOK_EVERY` seconds.
local function isGrounded(mech: Model, root: BasePart, pace: Pace, isOwn: boolean, seconds: number): boolean
	pace.looked += seconds
	if isOwn or pace.looked >= LOOK_EVERY then
		pace.since, pace.looked, pace.grounded = pace.looked, 0, MechDrive.grounded(mech, root)
	end
	-- The mech is being carried while its root is anchored, such as on a lift.
	return root.Anchored or pace.grounded
end

-- What feet stand on: anything that stops a mech, except other mechs. Set at the start.
local groundParams: RaycastParams

-- How far down a foot reaches, as a share of its leg's length.
local function reachDown(block: BasePart): number
	return if isWide(block) then REACH_DOWN_WIDE else REACH_DOWN
end

-- The ground at `spot` that a foot of a leg this long can reach. `below` is how far down, as a share of that length.
local function groundAt(spot: Vector3, length: number, below: number): RaycastResult?
	local way = Vector3.yAxis * -(REACH_UP + below) * length
	return workspace:Raycast(spot + Vector3.yAxis * REACH_UP * length, way, groundParams)
end

-- The ground under a foot of a leg this long. `sole` is where the foot would be on flat ground. It follows the ground
-- smoothly, so a foot that swings over a ledge doesn't jump. A foot over nothing stays level with the others.
local function footingAt(pace: Pace, block: BasePart, sole: Vector3, length: number, seconds: number): Footing
	local last = pace.footings[block]
	-- Up or down the slope it is already on, a foot follows at once.
	local along = sole.Y
	if last then
		local moved = sole - last.at
		along = last.height - (moved.X * last.normal.X + moved.Z * last.normal.Z) / math.max(last.normal.Y, 0.3)
		if pace.looked > 0 then
			-- The mech doesn't look for the ground in this frame.
			local same = { at = sole, height = along, normal = last.normal }
			pace.footings[block] = same
			return same
		end
	end
	local rest = RESTS[Parts.jobs[block.Name]]
	local foot, below = footSize(block), reachDown(block)
	local left: RaycastResult?, right: RaycastResult?, heel: RaycastResult? = nil, nil, nil
	if not (rest and rest.point) then
		-- Under both ends of the toes and the middle of the heel, because the foot lies on those three. One spot of
		-- rough terrain can face another way than the ground under the whole foot.
		local wide, long = block.CFrame.RightVector * foot.X / 2, block.CFrame.LookVector * foot.Z / 2
		left = groundAt(sole + long - wide, length, below)
		right = groundAt(sole + long + wide, length, below)
		heel = groundAt(sole - long, length, below)
	end
	local height, normal = sole.Y, Vector3.yAxis
	if left and right and heel then
		height = (left.Position.Y + right.Position.Y) / 4 + heel.Position.Y / 2
		normal = (heel.Position - left.Position):Cross(right.Position - left.Position).Unit
	else
		-- It stands on one point, or hangs over an edge.
		local hit = groundAt(sole, length, below)
		if hit then
			height, normal = hit.Position.Y, hit.Normal
		end
	end
	if last then
		-- All the time since the last look counts.
		local passed = math.max(pace.since, seconds)
		height = approach(along, height, FIND, passed)
		normal = (normal + (last.normal - normal) * math.exp(-FIND * passed)).Unit
	end
	local footing = { at = sole, height = height, normal = normal }
	pace.footings[block] = footing
	return footing
end

-- Turns a foot from level to lie on ground that faces `normal`, by `share` of the way.
local function layOn(normal: Vector3, up: Vector3, share: number): CFrame
	local axis = up:Cross(normal)
	if axis.Magnitude < 1e-3 then
		return CFrame.identity
	end
	local angle = math.min(math.atan2(axis.Magnitude, up:Dot(normal)), MOST_TILT)
	return CFrame.fromAxisAngle(axis.Unit, angle * share)
end

-- How far the mech moved on this screen since the last time, as a share of how far its speed says it went. Its feet
-- only stay where they land if they follow what the screen shows.
local function shareMoved(pace: Pace, root: BasePart, moved: Vector3, seconds: number): number
	local speed = pace.drive.Magnitude
	if speed < STILL or moved.Magnitude > speed * math.max(LONGEST_JUMP, 2 * seconds) then
		return 1
	end
	local seen = root.CFrame:VectorToObjectSpace(moved):Dot(pace.drive.Unit)
	return math.max(seen / (speed * seconds), 0)
end

-- Turns the wheels in the foot of a skating leg as far as they rolled.
local function rollWheels(block: BasePart, distance: number)
	local index = 1
	local link = block:FindFirstChild("Roller1")
	while link and link:IsA("ObjectValue") do
		local hold = link.Value
		local rest = hold and hold:GetAttribute("Rest")
		if hold and hold:IsA("Weld") and typeof(rest) == "CFrame" then
			local wheel = hold.Part1
			if wheel then
				move(hold, rest * CFrame.Angles(-Gait.wheelAngle(distance, wheel.Size.Y), 0, 0))
			end
		end
		index += 1
		link = block:FindFirstChild(`Roller{index}`)
	end
end

-- Puts the model of a wheel or track on the ground under it. Only the model moves. In the air it goes back to its block.
local function touchDown(
	pace: Pace,
	root: BasePart,
	block: BasePart,
	isTrack: boolean,
	grounded: boolean,
	seconds: number
)
	local axle = Fork.carrier(block)
	local joint = weld(axle, "Drop")
	if not joint then
		return
	end
	local frame, size = block.CFrame, block.Size
	local travel = TRAVEL * size.Y
	local right = frame.RightVector
	-- The way it rolls, over the ground. One that lies on its side doesn't roll.
	local flat = -right:Cross(Vector3.yAxis)
	local goal = 0
	local tip: number? = nil
	local drop, pitch = pace.drops[block] or 0, pace.pitches[block] or 0
	if grounded and flat.Magnitude > 0.5 then
		local way, aside = flat.Unit, (right * FLAT).Unit
		local middle, tall = frame.Position, extent(size, frame:VectorToObjectSpace(Vector3.yAxis))
		local down = Vector3.yAxis * -(tall / 2 + travel)
		local far = extent(size, frame:VectorToObjectSpace(way)) * (if isTrack then TRACK_LONG else WHEEL_LONG)
		local wide = size.X * BASE_WIDE
		local isFound = false
		local function ground(spot: Vector3): Vector3
			local hit = workspace:Raycast(spot, down, groundParams)
			isFound = isFound or hit ~= nil
			return if hit then hit.Position else spot + down
		end
		-- Three spots say how the ground lies.
		local left, other = ground(middle + way * far - aside * wide), ground(middle + way * far + aside * wide)
		local back = ground(middle - way * far)
		if isFound then
			local front = (left + other) / 2
			local normal = (back - left):Cross(other - left).Unit
			if normal.Y < 0 then
				normal = -normal
			end
			local under: number
			if isTrack then
				-- The mech itself lies along the hill too, so only what is left.
				local look = frame.LookVector * (if frame.LookVector:Dot(way) < 0 then -1 else 1)
				local own = math.asin(math.clamp(look.Y, -1, 1))
				local lies = math.clamp(math.atan2(front.Y - back.Y, 2 * far) - own, -MOST_PITCH, MOST_PITCH)
				tip = lies
				pitch = approach(pitch, lies, FIND, seconds)
				local tipped = CFrame.fromAxisAngle(right, pitch) * frame.Rotation
				under = extent(size, tipped:VectorToObjectSpace(normal)) / 2
			else
				local over = math.abs(normal:Dot(right))
				under = size.Y / 2 * math.sqrt(math.max(1 - over * over, 0)) + size.X / 2 * over
			end
			local height = (front.Y + back.Y) / 2 + under / normal.Y
			goal = math.clamp(middle.Y - height, -travel / 2, travel)
			pace.found = true
		elseif pace.stood then
			-- The ground is out of its reach but not out of the others', so it hangs down as far as it goes.
			goal = travel
		end
	end
	if not tip then
		pitch = approach(pitch, 0, FIND, seconds)
	end
	-- Its struts show from the start, also when it hangs in the air, and they go along when the body moves.
	if drop ~= goal or pitch ~= (pace.pitches[block] or 0) or not pace.drops[block] or pace.reseats then
		drop += math.clamp(goal - drop, -DROP_SPEED * seconds, DROP_SPEED * seconds)
		pace.drops[block], pace.pitches[block] = drop, pitch
		local below: Vector3 = frame:VectorToObjectSpace(Vector3.yAxis * -drop)
		local placed = CFrame.new(below) * CFrame.Angles(pitch, 0, 0)
		move(joint, placed)
		local at = root.CFrame:ToObjectSpace(frame)
		Suspension.hold(block, placed, travel, at:Inverse() * pace.seat * at, Fork.isInward(at), isTrack)
	end
	pace.level = pace.level and drop == goal and pitch == (tip or 0)
	pace.least = math.min(pace.least, drop)
end

-- Moves the links of a track's belt as far as it went. Every piece of the belt is a row of equal links, so it goes ahead by
-- less than one link and then starts over, which looks the same as a belt that goes all the way around.
local function runBelt(block: BasePart, gone: number)
	local index = 1
	local link = block:FindFirstChild("Belt1")
	while link and link:IsA("ObjectValue") do
		local hold = link.Value
		local piece = hold and hold:IsA("Weld") and hold.Part1
		if hold and hold:IsA("Weld") and piece then
			local rest = hold:GetAttribute("Rest")
			local pitch, slide = piece:GetAttribute("BeltPitch"), piece:GetAttribute("BeltSlide")
			local turn = piece:GetAttribute("BeltTurn")
			if
				typeof(rest) == "CFrame"
				and typeof(pitch) == "number"
				and typeof(slide) == "number"
				and typeof(turn) == "number"
			then
				local part = gone / pitch % 1
				move(hold, rest * CFrame.new(0, 0, -slide * part) * CFrame.Angles(-turn * part, 0, 0))
			end
		end
		index += 1
		link = block:FindFirstChild(`Belt{index}`)
	end
end

-- Rolls the marked wheels of a track as far as the ground under it went along it, and its belt with them, and spins the
-- marked rotor of a drone by `whirl` radians, or those of a rotor or wing by `blades`. `went` is how far the mech itself went, seen from itself. The joints are made by `PartBlock`, and a model without marked pieces has none.
local function spin(pace: Pace, root: BasePart, block: BasePart, job: string, went: Vector3, seconds: number)
	local isTrack = job == "Track"
	local name = if isTrack then "Roller" else "Fan"
	local link = block:FindFirstChild(`{name}1`)
	if not link then
		return
	end
	local gone = 0
	if isTrack then
		-- A turning mech carries each track around its middle, so on the spot one rolls forward and the other back.
		local at = root.CFrame:PointToObjectSpace(block.CFrame.Position)
		local flow = went + Vector3.new(pace.turn * at.Z, 0, -pace.turn * at.X) * seconds
		local axle = root.CFrame:VectorToObjectSpace(block.CFrame.RightVector)
		gone = (pace.treads[block] or 0) + flow:Dot(Vector3.new(axle.Z, 0, -axle.X))
		pace.treads[block] = gone
		runBelt(block, gone)
	end
	local index = 1
	while link and link:IsA("ObjectValue") do
		local hold = link.Value
		local rest = hold and hold:GetAttribute("Rest")
		local piece = hold and hold:IsA("Weld") and hold.Part1
		if hold and hold:IsA("Weld") and piece and typeof(rest) == "CFrame" then
			if isTrack then
				-- A piece wider than the wheel is high, such as a pair on one axle, says how high it is. Otherwise its
				-- widest side is across the wheel. Negative turns the top of the wheel the way it goes.
				local size, given = piece.Size, piece:GetAttribute("RollerDiameter")
				local across = if typeof(given) == "number" then given else math.max(size.X, size.Y, size.Z)
				move(hold, rest * CFrame.Angles(-Gait.wheelAngle(gone, across), 0, 0))
			else
				local angle = if BLADES[job] then pace.blades else pace.whirl
				-- The blades of a wing on the left turn the other way, as in a mirror.
				if job == "Wing" and block:GetAttribute("Roll") == 180 then
					angle = -angle
				end
				move(hold, rest * CFrame.Angles(0, angle, 0))
			end
		end
		index += 1
		link = block:FindFirstChild(`{name}{index}`)
	end
end

-- The rotors of drones keep turning on a mech that stands still, because a drone never lands. So do the blades of
-- rotors and wings, faster in the air.
local function spinRotors(pace: Pace, root: BasePart, mech: Model, seconds: number)
	local rate = if pace.grounded then BLADES_GROUND else BLADES_AIR
	pace.blades = (pace.blades + rate * seconds) % (2 * math.pi)
	for _, block in WorkingParts.of(mech) do
		local job = Parts.jobs[block.Name]
		if (job == "Drone" or BLADES[job]) and block:IsA("BasePart") then
			spin(pace, root, block, job, Vector3.zero, seconds)
		end
	end
end

-- How far the body is from where it rests on a mech without legs: it sways like a load on springs, drops when the mech
-- lands, and a mech on rotors or wings bobs and banks into its turns. The body turns about the ground under it.
local function ride(
	mech: Model,
	root: BasePart,
	pace: Pace,
	body: Motor6D?,
	seconds: number,
	isHover: boolean,
	stands: boolean
)
	local velocity = root.AssemblyLinearVelocity
	local weighs, height = mech:GetAttribute("Heft"), mech:GetAttribute("Height")
	local heft = if typeof(weighs) == "number" then weighs else 1
	local ground = if typeof(height) == "number" then -height else 0
	local went = Vector3.new(velocity.X, 0, velocity.Z)
	local change = root.CFrame:VectorToObjectSpace(went - pace.went)
	pace.went = went
	if not body then
		pace.resting = went.Magnitude < STILL
		return
	end
	if change.Magnitude < PLACED then
		pace.leanSpeed -= Vector3.new(change.X, 0, change.Z) * Gait.kick(Gait.SWAY, heft) * heft
	end
	-- Rotors and wings float, so it never lands. Anything else drops onto its wheels or tracks.
	local grounded = isHover or stands
	if not grounded then
		pace.fall = math.max(pace.fall, -velocity.Y)
	elseif pace.fall > 0 then
		local force = math.min(pace.fall / STEP_FALL, HARDEST)
		if force >= SOFTEST then
			local drop = Gait.DIP * LANDING_SHARE * math.abs(ground)
			pace.dipSpeed = math.min(pace.dipSpeed, -Gait.kick(drop * heft, heft) * force)
		end
		pace.fall = 0
	end
	local placed = bounce(pace, ground, seconds, heft)
	local flies = hasAirSpeed(mech)
	local bouncing = pace.dip ~= 0 or pace.dipSpeed ~= 0 or pace.lean ~= Vector3.zero or pace.leanSpeed ~= Vector3.zero
	if isHover then
		pace.hum += seconds
		local bob = math.sin(pace.hum / HOVER_BOB_TIME * 2 * math.pi) * HOVER_BOB
		local sway = math.sin(pace.hum / HOVER_ROLL_TIME * 2 * math.pi) * HOVER_ROLL
		-- Turning left pushes it to the left, so it banks left, like a hovercraft leaning into the turn.
		-- With rotors or wings, `glide` does that, and leans it the way it flies.
		local bank = if flies then 0 else math.clamp(pace.turn * went.Magnitude * HOVER_BANK, -MOST_BANK, MOST_BANK)
		placed = CFrame.new(0, bob, 0)
			* CFrame.new(0, ground, 0)
			* CFrame.Angles(0, 0, sway + bank)
			* CFrame.new(0, -ground, 0)
			* placed
	end
	if flies or not isHover then
		local seen = root.CFrame:VectorToObjectSpace(went)
		placed = glide(mech, root, pace, seen, 0, seconds, stands, isHover) * placed
	end
	-- The body settles onto its wheels and tracks.
	pace.sink = if grounded and pace.least < math.huge then math.max(pace.least, 0) else 0
	pace.sag = approach(pace.sag, pace.sink, SETTLE, seconds)
	placed = offGround(mech, CFrame.new(0, -pace.sag, 0) * placed, stands)
	local moves = body.Transform ~= placed
	if moves then
		body.Transform = placed
	end
	-- Treads roll while it turns on the spot.
	pace.resting = grounded
		and not isHover
		and not bouncing
		and not moves
		and pace.level
		and pace.found == pace.stood
		and pace.sag == pace.sink
		and went.Magnitude < STILL
		and math.abs(pace.turn) < STILL_TURN
end

local function step(mech: Model, root: BasePart, seconds: number)
	local pace = paces[mech]
	if not pace then
		local new: Pace = {
			at = root.Position,
			walked = 0,
			rolled = Vector3.zero,
			drive = Vector3.zero,
			turn = 0,
			step = 0,
			air = 0,
			short = 1,
			duty = Gait.DUTY,
			skate = 0,
			crouch = 0,
			skated = 0,
			yaw = 0,
			fall = 0,
			span = 0,
			dip = 0,
			dipSpeed = 0,
			lean = Vector3.zero,
			leanSpeed = Vector3.zero,
			went = Vector3.new(root.AssemblyLinearVelocity.X, 0, root.AssemblyLinearVelocity.Z),
			resting = false,
			hum = 0,
			glide = Vector3.zero,
			treads = {},
			whirl = 0,
			blades = 0,
			raised = {},
			apart = false,
			first = 0,
			stances = {},
			places = {},
			behinds = {},
			began = 0,
			tips = {},
			footings = {},
			sag = 0,
			sink = 0,
			seat = CFrame.identity,
			reseats = false,
			drops = {},
			pitches = {},
			level = true,
			least = 0,
			found = false,
			stood = false,
			grounded = true,
			looked = LOOK_EVERY,
			since = 0,
		}
		paces[mech] = new
		pace = new
	end
	-- A mech that tipped far over stops stepping, and its legs hold their pose until it stands again.
	if root.CFrame.UpVector.Y < TIPPED then
		pace.at = root.Position
		return
	end
	pace.whirl = (pace.whirl + FAN_IDLE * seconds) % (2 * math.pi)
	spinRotors(pace, root, mech, seconds)
	local jump = root.Position - pace.at
	local moved = jump * Vector3.new(1, 0, 1)
	pace.at = root.Position
	local velocity = root.AssemblyLinearVelocity
	local turning = root.AssemblyAngularVelocity.Y
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	local skating = MechDrive.isSkating(mech)
	local isSettled = pace.resting and jump.Magnitude < STILL_MOVE
	isSettled = isSettled and pace.skate == (if skating then 1 else 0)
	isSettled = isSettled and pace.crouch == (if mech:GetAttribute("Crouching") == true then 1 else 0)
	if isSettled and speed + math.abs(turning) * pace.span < STILL and math.abs(velocity.Y) < STILL_FALL then
		return
	end
	local rolling = speed >= STILL
	local keep = math.exp(-STEER * seconds)
	local across = root.CFrame:VectorToObjectSpace(velocity)
	local drive = Vector3.new(across.X, 0, across.Z)
	pace.drive = drive + (pace.drive - drive) * keep
	pace.turn = turning + (pace.turn - turning) * keep
	-- The pilot's own device moves the mech itself, so there the speed is exact.
	local isOwn = mech.Name == tostring(Players.LocalPlayer.UserId)
	local share = if isOwn then 1 else shareMoved(pace, root, moved, seconds)
	-- How far it went since the last time, seen from itself. Another player's wheels follow what the screen shows.
	local gone = drive * seconds
	local furthest = math.max(speed, pace.drive.Magnitude) * math.max(LONGEST_JUMP, 2 * seconds)
	if not isOwn and moved.Magnitude <= furthest then
		gone = root.CFrame:VectorToObjectSpace(moved) * Vector3.new(1, 0, 1)
	end
	if rolling then
		pace.rolled += gone
	end

	table.clear(legs)
	table.clear(angles)
	table.clear(soles)
	local longest, fastest, span, hips = 0, 0, 0, 0
	-- The longest step that every leg that goes out to the side can take.
	local tight = math.huge
	-- A mech that has almost stopped has its feet back where they rest.
	local swings = math.abs(pace.turn) * pace.span
	local fanned = pace.step * math.min((pace.drive.Magnitude + swings) / SHUFFLE, 1)
	-- How much of the way its feet go comes from turning, from 0 when it walks straight to 1 on the spot.
	local spins = if swings > STILL then swings / (swings + pace.drive.Magnitude) else 0
	pace.whirl = (pace.whirl + speed * FAN_PER_SPEED * seconds) % (2 * math.pi)
	pace.level, pace.least = true, math.huge
	pace.stood, pace.found = pace.found, false
	local grounded = isGrounded(mech, root, pace, isOwn, seconds)
	local motor = root:FindFirstChild("Bounce")
	local body = if motor and motor:IsA("Motor6D") then motor else nil
	local seat = if body then body.Transform else CFrame.identity
	pace.seat, pace.reseats = seat, seat ~= pace.seat
	-- A mech floats on its air cushion only while every one of its movement parts is a rotor or a wing.
	local movers, hovers = 0, 0
	for _, block in WorkingParts.of(mech) do
		local job = Parts.jobs[block.Name]
		local isLeg = LegSkin.JOBS[job] == true
		local part = Parts.list[block.Name]
		if part and part.kind == "Movement" then
			movers += 1
			hovers += if part.lifts then 1 else 0
		end
		if (job == "Track" or job == "Wheel") and block:IsA("BasePart") then
			touchDown(pace, root, block, job == "Track", grounded, seconds)
		end
		if job == "Track" and block:IsA("BasePart") then
			spin(pace, root, block, job, gone, seconds)
			-- A mech that starts to turn on the spot wakes up its treads.
			local at = root.CFrame:PointToObjectSpace(block.CFrame.Position)
			span = math.max(span, Vector3.new(at.X, 0, at.Z).Magnitude)
		end
		if not job or not block:IsA("BasePart") or not (isLeg or WHEELS[job]) then
			continue
		end
		local joint = weld(block, "SkinJoint")
		if not joint then
			continue
		end
		if isLeg then
			local top, bottom = ends(block)
			local rest = RESTS[job]
			local sole = root.CFrame:PointToObjectSpace(block.CFrame * bottom)
			local angle, fan = angleOf(sole), Vector3.zero
			-- How much of its way goes to the side. Its legs only have to fan out on the way ahead.
			local aside = if pace.drive.Magnitude > STILL then math.abs(pace.drive.Unit.X) else 0
			if rest and rest.fan > 0 then
				-- Along the side of the mech that the leg is on.
				local side = root.CFrame:VectorToObjectSpace(block.CFrame.LookVector)
				fan = side * math.clamp(sole:Dot(side) * rest.fan, -MOST_FAN, MOST_FAN) * fanned * (1 - aside)
			end
			local hip = root.CFrame:PointToObjectSpace(block.CFrame * top)
			if isWide(block) then
				-- Its feet come closer in, so it can take longer strokes, above all to the side.
				local stand = Gait.SPRAWL.stand + (Gait.SPRAWL.standAside - Gait.SPRAWL.stand) * aside
				local out, high = FLAT * (sole - hip), hip.Y - sole.Y
				fan += out.Unit * (stand * high - out.Magnitude) * fanned
				local from = FLAT * hip + out.Unit * TURN_CENTER * high
				fan = fan:Lerp((from.Unit * stand * high - out) * fanned, spins)
			end
			sole += fan
			-- A turning mech carries each foot around its middle.
			local flow = pace.drive + Vector3.new(pace.turn * sole.Z, 0, -pace.turn * sole.X)
			table.insert(legs, block)
			angles[#legs], soles[#legs], flows[#legs], fans[#legs] = angle, sole, flow, fan
			local way = if flow.Magnitude > 1e-3 then flow.Unit else -Vector3.zAxis
			local turnTo, foot = block.CFrame.Rotation:ToObjectSpace(root.CFrame.Rotation), footSize(block)
			longs[#legs] = extent(foot, turnTo * way)
			wides[#legs] = extent(foot, turnTo * Vector3.new(way.Z, 0, -way.X))
			local long = block.Size.Y * (if rest then rest.step else 1)
			if isWide(block) then
				strokes[#legs], hips = strokeOf(block, FLAT * (sole - hip), way), hip.Y
			elseif long > longest then
				longest, hips = long, hip.Y
			end
			fastest = math.max(fastest, flow.Magnitude)
			span = math.max(span, Vector3.new(sole.X, 0, sole.Z).Magnitude)
		elseif rolling then
			-- A wheel only turns around its own axle, so it only rolls as far as the mech went straight across that.
			local axle = root.CFrame:VectorToObjectSpace(block.CFrame.RightVector)
			local way = Vector3.new(axle.Z, 0, -axle.X)
			-- Negative turns the top of the wheel the way it goes.
			move(joint, CFrame.Angles(-Gait.wheelAngle(pace.rolled:Dot(way), block.Size.Y), 0, 0))
		end
	end
	pace.span = span
	local crowded = isCrowded()
	for index in legs do
		orders[index] = if not crowded then orderOf(index) elseif (soles[index] - fans[index]).X < 0 then 2 else 1
	end
	for index, block in legs do
		if isWide(block) then
			-- A leg on the inside of a curve goes less far in the same time, so it doesn't hold the others back.
			tight = math.min(tight, strokes[index] * fastest / math.max(flows[index].Magnitude, 1e-3) / Gait.STEP)
		end
		beside[index] = 1
		for other = 1, #legs do
			beside[index] += if crowded and other ~= index and orders[other] == orders[index] then 1 else 0
		end
		for other = index + 1, #legs do
			-- Two legs next to each other on one side of the mech swing opposite ways, so they share the room between them.
			if not crowded and isWide(block) and isWide(legs[other]) and soles[index].X * soles[other].X > 0 then
				local room = math.max(math.abs(soles[index].Z - soles[other].Z) - SHIN_ROOM, LEAST_ROOM)
				local along = math.abs(flows[index].Z) / math.max(flows[index].Magnitude, 1e-3)
				tight = math.min(tight, room / math.max(along, 0.1) / 2 / Gait.STEP)
			end
		end
	end
	-- All legs walk in the same time, so they also take the same steps.
	local duty, brisk = Gait.DUTY, Gait.BRISK
	if tight < math.huge then
		longest, duty, brisk = if longest > 0 then math.min(longest, tight) else tight, Gait.SPRAWL.duty, QUICKEST
	end
	if #legs == 0 then
		ride(mech, root, pace, body, seconds, movers > 0 and hovers == movers, grounded)
		return
	end

	local walking = fastest >= STILL and grounded
	-- A slow mech keeps the same pace and takes shorter steps, so its feet still stand where they land.
	if walking then
		local room = roomToStep(longest)
		pace.short = if pace.step == 0 then room else approach(pace.short, room, EASE, seconds)
	end
	local full = Gait.STEP * longest * pace.short
	local pacing = math.max(fastest, SHUFFLE, math.abs(pace.turn) * full / TURN_STEP)
	local halting = pace.halting
	local resumed, resumes = pace.resumed, false
	local moving = speed + math.abs(turning) * span
	if not grounded or moving > (if halting then RESUME else HALT) then
		-- They stay where they stand for this frame and walk on from there in the next.
		resumes = halting ~= nil
		-- A mech that wavers around that speed first gets back into its walk.
		local again = not grounded or moving > RESUME or pace.walked - pace.began > 1
		pace.apart = not skating and isWide(legs[1]) and (pace.apart or again)
	elseif not halting and (pace.apart or pace.step == 1 and moving < STILL and isWide(legs[1])) then
		pace.apart, halting = false, if pace.air > 0 then -LANDED else 0
	end
	if halting then
		halting += seconds
		-- One more frame than the steps take, so the last feet land in it.
		halting = if halting < 2 * HALT_TIME + seconds then halting else nil
		pace.step = 0
	end
	-- The first step from where they rest starts the same way, so no foot slides into it.
	local starts = pace.step == 0 and not halting and isWide(legs[1])
	resumes = resumes or starts and walking and not skating and moving >= STILL
	pace.halting = if resumes then nil else halting
	pace.resumed = resumes or nil
	-- Too fast to walk, it runs. The change is smooth, or feet on the ground would jump with it.
	local runs = Gait.hurry(pacing / (Gait.stride(longest, duty) * pace.short), duty, brisk)
	pace.duty = if pace.step == 0 then runs else approach(pace.duty, runs, EASE, seconds)
	duty = pace.duty
	local cycles = pacing / (Gait.stride(longest, duty) * pace.short)
	-- How much of the ground's way a standing foot goes along with.
	local grip = if tight < math.huge then math.min(QUICKEST / cycles, 1) else 1
	if walking and not halting then
		pace.walked += cycles * grip * seconds * share
	end
	local steps = walking and not skating and not halting and not starts
	pace.step = approach(pace.step, if steps then 1 else 0, EASE, seconds)
	if resumes then
		pace.step, pace.began = if walking then 1 else 0, pace.walked
	end
	pace.skate = approach(pace.skate, if skating then 1 else 0, SWITCH, seconds)
	-- A crouching mech's body drops with its root, so its feet reach up by as much to stay on the ground.
	local crouching = mech:GetAttribute("Crouching") == true
	pace.crouch = approach(pace.crouch, if crouching then 1 else 0, 1 / MechDrive.CROUCH_TIME, seconds)
	local tall = mech:GetAttribute("Height")
	local sunk = if isOwn
		then MechDrive.crouchDepth(mech)
		else pace.crouch * MechDrive.CROUCH_SHARE * (if typeof(tall) == "number" then tall else 0)
	local push, yaw = 0, 0
	if pace.skate > 0 and rolling then
		push = pace.skate * math.min(speed / FULL_PUSH, 1) * (1 - pace.air)
		-- The feet line up with the way it goes.
		local way = math.atan2(-pace.drive.X, -pace.drive.Z)
		if math.abs(way) > BACKWARD then
			way -= math.sign(way) * math.pi
		end
		-- The feet turn slowly, but the wheels roll the other way as soon as the mech does. On other devices its speed can
		-- arrive before or after its place, so the wheels go by the way it really went here.
		local went = if gone.Magnitude > 1e-3 then gone else drive
		local isBack = math.abs(math.atan2(-went.X, -went.Z)) > BACKWARD
		pace.skated += if isBack then -gone.Magnitude else gone.Magnitude
		yaw = math.clamp(way, -MOST_YAW, MOST_YAW) * push
	end
	pace.yaw = approach(pace.yaw, yaw, STEER, seconds)
	local stroke = math.sin(pace.skated / GLIDE * 2 * math.pi)
	pace.air = approach(pace.air, if grounded then 0 else 1, if grounded then TOUCH_DOWN else TAKE_OFF, seconds)
	if not grounded then
		pace.fall = math.max(pace.fall, -velocity.Y)
	end
	local landing = math.min(pace.fall / STEP_FALL, HARDEST)
	local height = mech:GetAttribute("Height")
	local lowest = if typeof(height) == "number" then -height else -math.huge
	-- Dust and noise would give a cloaked mech away to other players.
	local isHidden = mech:GetAttribute("Cloaked") == true and not isOwn
	local toBlock = root.CFrame.Rotation
	local weighs = mech:GetAttribute("Heft")
	local heft = if typeof(weighs) == "number" then weighs else 1
	-- The body lags behind a change of speed: it tips back when the mech starts and nods forward when it stops.
	local went = Vector3.new(velocity.X, 0, velocity.Z)
	local change = root.CFrame:VectorToObjectSpace(went - pace.went)
	pace.went = went
	if body and change.Magnitude < PLACED then
		pace.leanSpeed -= Vector3.new(change.X, 0, change.Z) * Gait.kick(Gait.SWAY, heft) * heft
	end
	local bounced = if body then bounce(pace, hips, seconds, heft) else CFrame.identity
	if pace.skate > 0 then
		bounced = CFrame.new(0, -CROUCH * pace.skate, 0) * CFrame.Angles(0, 0, SKATE_LEAN * push * stroke) * bounced
	end
	-- Down at once, or the foot that lands would hang over the ground.
	pace.sag = math.min(pace.sink, approach(pace.sag, pace.sink, RISE, seconds))
	pace.sink = 0
	if pace.sag ~= 0 then
		bounced = CFrame.new(0, pace.sag, 0) * bounced
	end
	bounced = glide(mech, root, pace, root.CFrame:VectorToObjectSpace(went), hips, seconds, grounded) * bounced
	bounced = offGround(mech, bounced, grounded)
	if body and body.Transform ~= bounced then
		body.Transform = bounced
	end
	-- Whether every foot got to the ground it stands on.
	local settled = true
	local front, rear, foremost = math.huge, -math.huge, math.huge
	for index, sole in soles do
		foremost = math.min(foremost, sole.Z - fans[index].Z)
		front = math.min(front, sole.Z)
		rear = math.max(rear, sole.Z)
	end
	for index, block in legs do
		local joint = weld(block, "SkinJoint")
		if not joint then
			continue
		end
		local length = block.Size.Y
		local sole, flow = soles[index], flows[index]
		local size = if resumes then 0 else pace.step * flow.Magnitude / pacing
		local wide = isWide(block)
		-- The back legs step a little after the front ones. With more than four, two legs next to each other never lift
		-- together, so the back ones are only behind by as much as a foot stands longer than half of the time.
		local behind = if #legs > 4 then math.max(duty - 0.5, 0) else Gait.SPRAWL.lag
		local lag = if wide then behind * (sole.Z - front) / math.max(rear - front, 1) else 0
		if wide and crowded then
			local shape = RESTS[Parts.jobs[block.Name]]
			lag = RIPPLE * (sole.Z - fans[index].Z - foremost) / (shape.hip.Y - shape.tip.Y)
		end
		local phase = (Gait.phase(pace.walked, orders[index]) - lag) % 1
		local reach, lift, roll = Gait.step(phase, duty)
		-- A shorter step is also lower, flatter and softer.
		local effort = size * pace.short
		local edge = if wide then 0 else (effort * Gait.LIFT * lift + pace.air * Gait.TUCK) * length
		local turnTo = block.CFrame.Rotation:ToObjectSpace(toBlock)
		local heading = turnTo * (if flow.Magnitude > 1e-3 then flow.Unit else -Vector3.zAxis)
		local up = turnTo * Vector3.yAxis
		local hipRest, soleRest = ends(block)
		-- A plain leg's knee bends toward the mech's front, whichever way the leg is turned.
		local rest = RESTS[Parts.jobs[block.Name]]
		local pole = if rest then rest.pole else turnTo * -Vector3.zAxis
		local stepped = fans[index] + ahead(pace, sole, flow, size * full * reach)
		-- Where the foot was on the last frame, and where the walk wants it now.
		local last: Vector3?, planned: Vector3? = pace.places[block], nil
		if halting and wide then
			-- The feet stay where they stand until it is their turn.
			local stance = pace.stances[block] or Vector3.zero
			stance -= passedBy(sole - fans[index] + stance, gone, turning * seconds)
			pace.stances[block], pace.behinds[block] = stance, nil
			local flat = stance * Vector3.new(1, 0, 1)
			local done = math.clamp(halting / HALT_TIME - (orders[index] + pace.first) % 2, 0, 1)
			local left = 1 - done * done * (3 - 2 * done)
			stepped = flat * left
			effort, roll = math.min(flat.Magnitude / (Gait.STEP * length / 2), 1) / 2, 0
			-- One that waits in the air comes down first, so something always carries the mech.
			local drop = 1 - math.clamp(halting / (HALT_TIME / 2), 0, 1)
			edge = stance.Y * math.min(left, drop) + math.sin(math.pi * done) * 2 * effort * HALT_LIFT * length
		elseif wide then
			local hipAt = root.CFrame:PointToObjectSpace(block.CFrame * hipRest)
			local arm = FLAT * (sole - fans[index] - hipAt)
			local lifts, lands =
				arm + fans[index] + ahead(pace, sole, flow, -size * full),
				arm + fans[index] + ahead(pace, sole, flow, size * full)
			local high, out, aside = Gait.sprawl(phase, lifts.Magnitude - lands.Magnitude, hipAt.Y - sole.Y, duty)
			edge = high * effort
			local at = arm + stepped
			if edge > 0 then
				-- Out on the way ahead or back, and toward the front of the mech on the way to a side.
				local way = if flow.Magnitude > 1e-3 then flow.Unit else -Vector3.zAxis
				local bow = arm.Unit * math.abs(way.Z) - Vector3.zAxis * math.abs(way.X)
				local to = at + bow:Lerp((arm + fans[index]).Unit, spins) * aside * effort
				-- Never right under its hip, and no further than the leg reaches at this height.
				local close = math.min(Gait.SPRAWL.least * (hipAt.Y - sole.Y), at.Magnitude + edge / 2)
				local most = math.max(reachOut(block, edge), at.Magnitude)
				local far = math.clamp(to.Magnitude + out * effort, close, most)
				stepped += to.Unit * far - at
			end
			stepped += Vector3.xAxis * math.sign(sole.X) * pace.air * SPREAD * length
			local wanted = stepped + Vector3.yAxis * edge
			planned = wanted
			-- How far the ground went under it in this frame.
			local place = last or Vector3.zero
			local spot = sole - fans[index] + place
			local passed = passedBy(spot, gone * grip, turning * grip * seconds)
			place -= passed
			if resumes then
				stepped -= passed
			end
			local late: Vector3? = pace.behinds[block]
			local off = place - wanted
			-- A foot that stands stays there when the mech turns the other way, until its next step.
			local isStanding = last and last.Y == 0 and edge == 0 and pace.air == 0
			if resumed or (isStanding and not late and off.Magnitude > 0.1) then
				late = off
			end
			if late then
				local from: Vector3 = late
				-- A foot that is left too far behind takes a step of its own. So does one the mech walked over: right under
				-- its hip, the knee would whip around.
				local hipHigh = hipAt.Y - sole.Y
				local away = (arm + fans[index]).Unit
				local isFar = ((arm + place) * FLAT).Magnitude > TOO_FAR * hipHigh
					or (arm + place):Dot(away) < WALKED_OVER * hipHigh
				local left = math.exp(-CATCH_UP * seconds)
				local rise = from.Y * left
				if isFar then
					rise = from.Y + HOP * length * seconds
				end
				local isUp = edge + rise > OFF_GROUND / 3 * length or pace.air > 0 or pace.step == 0
				-- Until it lifts, it stands still, whatever the speed does.
				local flat = if isUp then from * left else place - stepped
				if isUp then
					-- In the air it never gets closer than that.
					flat += away * math.max(WALKED_OVER * hipHigh - (arm + stepped + flat):Dot(away), 0)
				end
				-- One that is almost down lands, instead of sinking ever slower.
				local remains = Vector3.new(flat.X, if isUp or isFar then rise else 0, flat.Z)
				stepped += remains * FLAT
				edge = math.max(edge + remains.Y, 0)
				pace.behinds[block] = if isUp and remains.Magnitude < 0.1 then nil else remains
			end
			local goal = stepped + Vector3.yAxis * edge
			if last then
				local most = SWIFTEST * length * seconds
				if (goal - last).Magnitude > most then
					goal = last + (goal - last).Unit * most
					stepped, edge = goal * FLAT, goal.Y
					pace.behinds[block] = goal - wanted
				end
			end
			pace.stances[block] = goal
			if edge > 0 then
				pace.first = orders[index] % 2
			end
		end
		local goal = stepped + Vector3.yAxis * edge
		stepped += Vector3.yAxis * sunk
		if push > 0 then
			-- One half of the legs pushes off while the other half glides.
			local pushing = (1 + (if orders[index] % 2 == 1 then stroke else -stroke)) / 2
			local out = if sole.X < 0 then -PUSH_OUT else PUSH_OUT
			local way = if flow.Magnitude > 1e-3 then flow.Unit else -Vector3.zAxis
			local back = GLIDE_AHEAD - (GLIDE_AHEAD + PUSH_BACK) * pushing
			stepped += (Vector3.xAxis * out * pushing + way * back) * push
		end
		if pace.skate > 0 and rolling then
			rollWheels(block, pace.skated)
		end
		local tilt = CFrame.identity
		if root.Anchored or pace.air == 1 or sole.Y >= lowest + FOOT_ROOM then
			pace.footings[block] = nil
		else
			local flat = root.CFrame * (sole - fans[index] + stepped)
			local before = pace.footings[block]
			local footing = footingAt(pace, block, flat, length, seconds)
			settled = settled and pace.looked == 0 and before ~= nil and before.height == footing.height
			local down = 1 - pace.air
			local gap = math.clamp((footing.height - flat.Y) * down, -reachDown(block) * length, REACH_UP * length)
			stepped += Vector3.yAxis * gap
			tilt = layOn(block.CFrame:VectorToObjectSpace(footing.normal), up, down)
		end
		local shift = turnTo * stepped
		local hip = root.CFrame:PointToObjectSpace(block.CFrame * hipRest)
		local carried = turnTo * (bounced * hip - hip)
		roll *= effort
		if wide then
			-- The foot tips over smoothly when the mech suddenly goes the other way, because the shin leans along with it.
			local before = pace.tips[block] or Vector3.zero
			local left = turnTo:PointToObjectSpace(heading * roll) - before
			local tip = before + left * math.min(TIP * seconds / math.max(left.Magnitude, 1e-3), 1)
			pace.tips[block] = tip
			if tip.Magnitude > 1e-3 then
				heading, roll = turnTo * tip.Unit, tip.Magnitude
			end
		end
		local room = pose(block, joint, shift, carried, heading, up, pole, edge, roll, pace.yaw, tilt)
		if wide then
			if last and (last.Y > 0 or edge > 0) then
				-- A lifted foot only goes as much of its way as its leg may turn in this frame. Its way starts where it hung
				-- from its hip, which moves along with the body.
				local hung = last + turnTo:PointToObjectSpace(hipRest + carried - joint.C0 * hipRest)
				local way = goal - Vector3.new(hung.X, math.max(hung.Y, 0), hung.Z)
				local knee, most, part = weld(block, "Knee"), WHIP * seconds, 1
				local lastPart, lastBy = 0, 0
				for _ = 1, 4 do
					local by = turnOf(joint, knee)
					if by <= most or part == 0 then
						break
					end
					-- How much a longer way turns the leg, going by the last two that were tried.
					local slope = (by - lastBy) / (part - lastPart)
					lastPart, lastBy = part, by
					part = math.max(part - (by - most) / (if slope > 0 then slope else by / part), 0)
					local less = way * (part - 1)
					local to = shift + turnTo * (less * FLAT)
					edge = goal.Y + less.Y
					room = pose(block, joint, to, carried, heading, up, pole, edge, roll, pace.yaw, tilt)
				end
				if part < 1 then
					goal += way * (part - 1)
					stepped += way * (part - 1) * FLAT
					shift = turnTo * stepped
					if planned then
						pace.stances[block], pace.behinds[block] = goal, goal - planned
					end
				end
			end
			pace.places[block] = goal
		end
		if pace.footings[block] and pace.air == 0 then
			pace.sink = math.max(math.min(pace.sink, pace.sag + room), -MOST_SAG * length)
		end

		local raised = edge > OFF_GROUND * length or (wide and pace.air > 0.5)
		-- Feet that come down because the mech starts to skate only roll on. A landing after a jump still counts.
		local lands = pace.raised[block] and not raised and (not skating or landing > 0)
		if lands and not root.Anchored and sole.Y < lowest + FOOT_ROOM then
			local force = math.max(effort, landing)
			local where = block.CFrame * (soleRest + shift)
			-- The body drops onto the foot and leans toward it. Two feet that land together count once.
			local toward = (sole - fans[index] + stepped) * Vector3.new(1, 0, 1)
			if body then
				pace.dipSpeed = math.min(pace.dipSpeed, -Gait.kick(Gait.DIP * longest * heft, heft) * force)
			end
			if body and toward.Magnitude > 1 then
				-- Legs that step together share one lean.
				pace.leanSpeed += toward.Unit * Gait.kick(Gait.LEAN, heft) * force / beside[index]
			end
			if force >= SOFTEST and not isHidden then
				Stomp.land(where, force, block)
			end
		end
		pace.raised[block] = raised or nil
	end
	if grounded and pace.air == 0 then
		pace.fall = 0
	end
	local bouncing = pace.dip ~= 0 or pace.dipSpeed ~= 0 or pace.lean ~= Vector3.zero or pace.leanSpeed ~= Vector3.zero
	-- Legs that were still fanned out in this frame need one more to get back to where they rest.
	local still = not walking and not halting and pace.step == 0 and fanned == 0 and pace.air == 0 and pace.yaw == 0
	still = still and next(pace.behinds) == nil and pace.level
	still = still and pace.skate == (if skating then 1 else 0) and pace.crouch == (if crouching then 1 else 0)
	still = still
		and (not isOwn or sunk == 0 or sunk == MechDrive.CROUCH_SHARE * (if typeof(tall) == "number" then tall else 0))
	pace.resting = still and grounded and not bouncing and settled and pace.sag == pace.sink
end

local function animate(mech: Model, root: BasePart, seconds: number)
	step(mech, root, seconds)
	for joint, to in turned do
		joint.C0 = to
	end
	table.clear(turned)
end

-- Whether a mech stands on the ground, or floats just above it on rotors or wings.
function Walk.stands(mech: Model): boolean
	local pace = paces[mech]
	return pace == nil or pace.grounded
end

-- Rocks a mech's body as if it was pushed `way`, a direction in the world, for a shot of `damage`. `peak` is how far a
-- heavy shot rocks it, such as `Recoil.HIT_ROCK`. Only the models move, never the camera or the blocks that get hit.
function Walk.rock(mech: Model, way: Vector3, damage: number, peak: number)
	local pace, root = paces[mech], mech.PrimaryPart
	if not pace or not root then
		return
	end
	local flat = root.CFrame:VectorToObjectSpace(way) * Vector3.new(1, 0, 1)
	if flat.Magnitude < 1e-3 then
		return
	end
	local weighs = mech:GetAttribute("Heft")
	local heft = if typeof(weighs) == "number" then weighs else 1
	pace.leanSpeed += flat.Unit * Gait.kick(Recoil.rock(damage, peak, heft), heft)
	pace.resting = false
end

function Walk.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	groundParams = RaycastParams.new()
	groundParams.FilterType = Enum.RaycastFilterType.Exclude
	groundParams.FilterDescendantsInstances = { mechs }
	groundParams.RespectCanCollide = true
	groundParams.CollisionGroup = "Mechs"
	mechs.ChildRemoved:Connect(function(mech)
		if mech:IsA("Model") then
			paces[mech] = nil
			MechDrive.forget(mech)
		end
	end)
	Nearby.animate(animate)
end

return Walk
