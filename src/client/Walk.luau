--!strict
-- Moves the models of legs and wheels on this player's device. The solid blocks that get hit stay put.
-- Legs take real steps: a foot stays where it lands while it carries the mech, then lifts, swings forward and stomps.
-- Every foot that lands makes the body drop and lean toward it, and it lags behind when the mech starts, stops or
-- gets shoved. Only the models move, never the camera.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Gait = require(Shared:WaitForChild("Gait"))
local MechDrive = require(Shared:WaitForChild("MechDrive"))
local Parts = require(Shared:WaitForChild("Parts"))
local Nearby = require(script.Parent:WaitForChild("Nearby"))
local Stomp = require(script.Parent:WaitForChild("Stomp"))

local Walk = {}

-- Slower than this counts as standing still, in studs per second.
local STILL = 0.5
-- A mech at rest that rises or falls faster than this has left the ground, in studs per second.
local STILL_FALL = 5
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
-- A foot higher than this share of its leg's length is in the air.
local OFF_GROUND = 0.03
-- A foot that lands with less force than this makes no stomp. A walking step has 1.
local SOFTEST = 0.25
-- A landing at this speed, in studs per second, stomps as hard as a walking step. Faster ones stomp harder, up to a point.
local STEP_FALL, HARDEST = 60, 2.5
-- A leg stands on the ground if its sole is this close to the mech's lowest point, in studs.
local FOOT_ROOM = 2
-- A body closer to rest and slower than this has stopped bouncing. In studs, and in studs per second.
local SETTLED, SETTLED_SPEED = 0.005, 0.05
-- About how tall a mech is, in studs, to compare how far its top leans with how far it drops.
local TALL = 100
-- Another player's mech arrives in uneven jumps. Its legs never walk more than this many times as fast as its speed to
-- keep up with one.
local MOST_CATCH_UP = 4
-- A change of speed this big within one frame is a mech that was put somewhere else, in studs per second.
local PLACED = 100
local LEGS: { [string]: boolean } = { Leg = true, SpiderLeg = true }
local WHEELS: { [string]: boolean } = { Wheel = true }
local DOWN = -Vector3.yAxis

type Pace = {
	-- Where the mech was the last time, in the world.
	at: Vector3,
	-- How far the legs have walked and the wheels have rolled, in studs.
	walked: number,
	rolled: number,
	-- Which way the ground moves under the mech and how fast it turns, seen from the mech and smoothed.
	drive: Vector3,
	turn: number,
	-- How much the legs are in step, and how far they are tucked up. Both from 0 to 1.
	step: number,
	air: number,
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
	raised: { [BasePart]: boolean },
}

local paces: { [Model]: Pace } = {}
-- The legs of the mech that is being animated, where each one's sole is and how the ground moves under it.
local legs: { BasePart } = {}
local orders: { number } = {}
local soles: { Vector3 } = {}
local flows: { Vector3 } = {}

-- How long a block is along a direction in its own space.
local function extent(block: BasePart, axis: Vector3): number
	local size = block.Size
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

-- Puts a leg's foot `shift` from where it rests and `edge` above that, with its toes `roll` radians up from the way
-- it is `heading`. The top of the leg goes `carried` from where it rests, along with the body.
-- Everything is in the block's own space. The knee bends toward `pole`.
local function pose(
	block: BasePart,
	hipJoint: Weld,
	shift: Vector3,
	carried: Vector3,
	heading: Vector3,
	up: Vector3,
	pole: Vector3,
	edge: number,
	roll: number
)
	local hipRest = Vector3.yAxis * block.Size.Y / 2
	local hip, sole = hipRest + carried, -hipRest
	local kneeJoint, kneeUp = weld(block, "Knee"), block:GetAttribute("Knee")
	if not kneeJoint or typeof(kneeUp) ~= "number" then
		-- A model in one piece points at its foot and slides in and out of the hip.
		local planted = sole + shift + up * edge
		hipJoint.C0 = facing(planted, (planted - hip).Unit, pole, up) * facing(sole, DOWN, pole, up):Inverse()
		return
	end
	local ankleJoint, ankleUp = weld(block, "Ankle"), block:GetAttribute("Ankle")
	local kneeRest = Vector3.yAxis * kneeUp
	local ankleRest, target = sole, sole + shift + up * edge
	local footFrame = CFrame.identity
	if ankleJoint and typeof(ankleUp) == "number" then
		-- The foot tips around its lowest edge, which stays on the ground.
		local tipped = up * (extent(block, heading) / 2 * math.sin(math.abs(roll)))
		footFrame = CFrame.new(target + tipped) * CFrame.fromAxisAngle(heading:Cross(up), roll) * CFrame.new(-sole)
		ankleRest = Vector3.yAxis * ankleUp
		target = footFrame * ankleRest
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
	local top = hip + line * (slide / 2)
	local knee = top + (line * math.cos(angle) + side.Unit * math.sin(angle)) * thigh
	local below = knee + line * (slide / 2)
	local thighFrame = facing(top, (knee - top).Unit, pole, up) * facing(hipRest, DOWN, pole, up):Inverse()
	local shinFrame = facing(below, (target - short - below).Unit, pole, up)
		* facing(kneeRest, DOWN, pole, up):Inverse()
	hipJoint.C0 = thighFrame
	kneeJoint.C0 = thighFrame:Inverse() * shinFrame
	if ankleJoint then
		ankleJoint.C0 = thighFrame:Inverse() * CFrame.new(-short) * footFrame
	end
end

-- How far the mech moved on this screen since the last time, as a share of how far its speed says it went. Its feet
-- only stay where they land if they follow what the screen shows.
local function shareMoved(pace: Pace, root: BasePart, moved: Vector3, seconds: number): number
	local expected = pace.drive.Magnitude * seconds
	if expected < STILL * seconds or moved.Magnitude > expected + PLACED * seconds then
		return 1
	end
	local seen = root.CFrame:VectorToObjectSpace(moved):Dot(pace.drive.Unit)
	return math.clamp(seen / expected, 0, MOST_CATCH_UP)
end

local function animate(mech: Model, root: BasePart, seconds: number)
	local pace = paces[mech]
	if not pace then
		local new: Pace = {
			at = root.Position,
			walked = 0,
			rolled = 0,
			drive = Vector3.zero,
			turn = 0,
			step = 0,
			air = 0,
			fall = 0,
			span = 0,
			dip = 0,
			dipSpeed = 0,
			lean = Vector3.zero,
			leanSpeed = Vector3.zero,
			went = Vector3.new(root.AssemblyLinearVelocity.X, 0, root.AssemblyLinearVelocity.Z),
			resting = false,
			raised = {},
		}
		paces[mech] = new
		pace = new
	end
	local moved = (root.Position - pace.at) * Vector3.new(1, 0, 1)
	pace.at = root.Position
	local velocity = root.AssemblyLinearVelocity
	local turning = root.AssemblyAngularVelocity.Y
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	if pace.resting and speed + math.abs(turning) * pace.span < STILL and math.abs(velocity.Y) < STILL_FALL then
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
	if rolling then
		pace.rolled += speed * seconds * share
	end

	table.clear(legs)
	local order, longest, fastest, span = 0, 0, 0, 0
	for _, block in mech:GetChildren() do
		local job = Parts.jobs[block.Name]
		local isLeg = LEGS[job] == true
		if not job or not block:IsA("BasePart") or not (isLeg or WHEELS[job]) then
			continue
		end
		if isLeg then
			order += 1
		end
		local joint = weld(block, "SkinJoint")
		if not joint then
			continue
		end
		if isLeg then
			local sole = root.CFrame:PointToObjectSpace(block.CFrame * (DOWN * block.Size.Y / 2))
			-- A turning mech carries each foot around its middle.
			local flow = pace.drive + Vector3.new(pace.turn * sole.Z, 0, -pace.turn * sole.X)
			table.insert(legs, block)
			orders[#legs], soles[#legs], flows[#legs] = order, sole, flow
			longest = math.max(longest, block.Size.Y)
			fastest = math.max(fastest, flow.Magnitude)
			span = math.max(span, Vector3.new(sole.X, 0, sole.Z).Magnitude)
		elseif rolling then
			local right = block.CFrame:VectorToObjectSpace(root.CFrame.RightVector)
			local up = block.CFrame:VectorToObjectSpace(root.CFrame.UpVector)
			-- Negative turns the top of the wheel forward.
			joint.C0 = CFrame.fromAxisAngle(right, -Gait.wheelAngle(pace.rolled, extent(block, up)))
		end
	end
	pace.span = span
	local motor = root:FindFirstChild("Bounce")
	local body = if motor and motor:IsA("Motor6D") then motor else nil
	if #legs == 0 then
		-- Without a leg, nothing bounces.
		if body and body.Transform ~= CFrame.identity then
			body.Transform = CFrame.identity
		end
		pace.resting = not rolling
		return
	end

	-- The mech is being carried while its root is anchored, such as on a lift.
	local grounded = root.Anchored or MechDrive.grounded(mech, root)
	local walking = fastest >= STILL and grounded
	-- A slow mech keeps the same pace and takes shorter steps, so its feet still stand where they land.
	local pacing = math.max(fastest, SHUFFLE, math.abs(pace.turn) * Gait.STEP * longest / TURN_STEP)
	if walking then
		pace.walked += pacing * seconds * share
	end
	pace.step = approach(pace.step, if walking then 1 else 0, EASE, seconds)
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
	local hips = if typeof(height) == "number" then longest - height else 0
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
	if body and body.Transform ~= bounced then
		body.Transform = bounced
	end
	for index, block in legs do
		local joint = weld(block, "SkinJoint")
		if not joint then
			continue
		end
		local length = block.Size.Y
		local sole, flow = soles[index], flows[index]
		local size = pace.step * flow.Magnitude / pacing
		local reach, lift, roll = Gait.step(Gait.phase(pace.walked, longest, orders[index]))
		local edge = (size * Gait.LIFT * lift + pace.air * Gait.TUCK) * length
		local turnTo = block.CFrame.Rotation:ToObjectSpace(toBlock)
		local heading = turnTo * (if flow.Magnitude > 1e-3 then flow.Unit else -Vector3.zAxis)
		local up = turnTo * Vector3.yAxis
		local out = Vector3.new(sole.X, 0, sole.Z)
		-- A leg's knee bends forward. A spider leg's knee bends away from the mech.
		local pole = if Parts.jobs[block.Name] == "SpiderLeg" and out.Magnitude > 1 then out.Unit else -Vector3.zAxis
		local stepped = ahead(pace, sole, flow, size * Gait.STEP * longest * reach)
		local shift = turnTo * stepped
		local hip = root.CFrame:PointToObjectSpace(block.CFrame * (Vector3.yAxis * length / 2))
		pose(block, joint, shift, turnTo * (bounced * hip - hip), heading, up, turnTo * pole, edge, size * roll)

		local raised = edge > OFF_GROUND * length
		if pace.raised[block] and not raised and not root.Anchored and sole.Y < lowest + FOOT_ROOM then
			local force = math.max(size, landing)
			local where = block.CFrame * (DOWN * length / 2 + shift)
			-- The body drops onto the foot and leans toward it. Two feet that land together count once.
			local toward = Vector3.new(sole.X + stepped.X, 0, sole.Z + stepped.Z)
			if body then
				pace.dipSpeed = math.min(pace.dipSpeed, -Gait.kick(Gait.DIP * longest * heft, heft) * force)
			end
			if body and toward.Magnitude > 1 then
				pace.leanSpeed += toward.Unit * Gait.kick(Gait.LEAN, heft) * force
			end
			if force >= SOFTEST and not isHidden then
				Stomp.land(where, force)
			end
		end
		pace.raised[block] = raised or nil
	end
	if grounded and pace.air == 0 then
		pace.fall = 0
	end
	local bouncing = pace.dip ~= 0 or pace.dipSpeed ~= 0 or pace.lean ~= Vector3.zero or pace.leanSpeed ~= Vector3.zero
	pace.resting = not walking and pace.step == 0 and pace.air == 0 and grounded and not bouncing
end

function Walk.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	mechs.ChildRemoved:Connect(function(mech)
		if mech:IsA("Model") then
			paces[mech] = nil
		end
	end)
	Nearby.animate(animate)
end

return Walk
