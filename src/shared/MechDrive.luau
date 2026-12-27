--!strict
-- Moves an assembled mech as one object. It runs wherever the mech is simulated: on its pilot's device,
-- or on the server for mechs without a pilot.
local Climb = require("./Climb")
local Flight = require("./Flight")
local Pace = require("./Pace")
local Parts = require("./Parts")
local Steering = require("./Steering")
local Tipping = require("./Tipping")

local MechDrive = {}

-- Studs between the feet and the ground, so they don't drag.
local CLEARANCE = 1
-- How far below its feet a mech still finds the ground, so it follows slopes instead of hopping.
local REACH = 6
-- The tallest bump a mech steps onto. Anything taller blocks it like a wall.
MechDrive.STEP = 14
-- The box that looks for ground is 1 stud thick and starts just above the tallest step.
-- It ignores anything it already touches, so starting lower would miss a step of exactly that height.
local SWEEP_FROM = MechDrive.STEP + 1
-- How much higher than its feet another mech may end for this one to lie on top of it.
local ON_MECH = 3
-- Looks this far past the feet, so they are already rising when they get to a slope.
local LOOK_AHEAD = 6
-- For the starter mech, which gets to full speed in 0.4 seconds. The same force resists being pushed.
-- A mech with more heft gets less, as if the same legs had to move more weight.
local ACCELERATION = 150 * Pace
-- How well a flying mech holds its course, like one on rotors.
local AIR_HOLD = 0.4
-- A mech that hovers on its legs slowly rises, so it never sinks to the ground.
local FLOAT_RISE = 1
local LIFT_SPEED = 60 * Pace
-- How fast a mech may still rise when its legs lose the ground they lifted it onto, which makes a hop of 9 studs. With all
-- of LIFT_SPEED, steep rock threw mechs up to 95 studs into the air (Studio, 2026-12-25). Wheels keep what a ramp gave them.
local HOP_SPEED = 60
-- How quickly a mech settles at the right height. Per second.
local LIFT_GAIN = 15 * Pace
-- Quicker while it leans, so its low side stays on the ground when it swings from one side to the other.
local LEAN_GAIN = 40
-- Divided by the mech's mass, this is how fast a spin builds up and dies down. Heavier mechs take longer.
local SPIN_UP = 90000
-- How much faster than it steers a mech may turn while it leans or falls, in radians per second, so leaning doesn't use
-- up the speed it turns with. Half its health in one hit starts it leaning at 5.
local TIP_SPEED = 5

-- How much higher than its low side needs a mech rides while it still leans further, in studs.
local LEAN_ROOM = 0.5

-- The steepest ground a fallen mech lies down along, in radians.
local MOST_LIE_SLOPE = math.rad(45)

-- A mech on nothing but wheels and tracks lies along the ground under it, up to this steep, in radians. How quickly it
-- follows the ground, per second, and how far down it looks for it, in studs.
local MOST_SLOPE, SLOPE_GAIN, SLOPE_REACH = math.rad(35), 8 * Pace, 25

-- A mech on nothing but legs crouches with the sink key, as Robocraft's mech legs do: its body drops this share of its
-- height, so less of it shows over cover, and it walks at this share of its speed. It gets all the way down in
-- CROUCH_TIME seconds. Claude's choice, to tune in playtests.
MechDrive.CROUCH_SHARE = 0.35
MechDrive.CROUCH_SPEED = 0.5
MechDrive.CROUCH_TIME = 0.3

-- A body that lies on something between its legs, such as a girder, keeps its feet off the ground. When it wants to walk
-- and its feet hang more than HANG_GAP studs too high without sinking for HANG_TIME seconds, its legs push it up at
-- HANG_RISE studs a second, until its feet are as high as what is under its body, or nothing is.
local HANG_GAP, HANG_TIME, HANG_RISE = 1.5, 0.3, 20
-- Up to this many studs a second, up or down, counts as not sinking.
local HANG_STILL = 1

-- A mech that sinks slower than this share of the speed it should sink at is held by something under its body. It can bob
-- up on it at HELD_BOB studs a second. One that rises faster just came over the top of a hill or got rammed.
-- One that sinks at HELD_SINK already isn't held: a fast mech comes over the edge of a slope, and its legs hold on to it.
local HELD_SHARE, HELD_BOB, HELD_SINK = 0.25, 5, 3

-- Legs that should lift a mech for PRESS_TIME seconds without lifting it are pressed down, such as by a mech that lies on
-- it. Then they only push with PRESS_FORCE times its mass, up to PRESS_RISE studs a second, until PRESS_EASE seconds after
-- it is free. That is three times its weight, so it still climbs along a wall.
local PRESS_TIME, PRESS_FORCE, PRESS_RISE, PRESS_EASE = 0.1, 600, 12 * Pace, 0.3

-- A mech that should rise faster is stopped by a roof when it gains less than this share of the speed that the light press
-- against a roof gives it in the open. How fast it rises comes from the height it won in the last ROOF_TIME seconds, because
-- a mech that is pressed onto a roof shakes: its speed jumps by about 7 studs a second from frame to frame, and it gets no
-- higher. Within ROOF_NEAR studs a second it rises as fast as it should.
local ROOF_SHARE, ROOF_TIME, ROOF_NEAR = 0.75, 0.1, 0.5

-- Thrusters fire once this share of the way the mech is steered goes the way they push, so ones on its side stay out while
-- it only turns a little. Claude's choice.
local FIRES_FROM = 0.1

-- How far each mech's body has dropped from crouching, in studs.
local crouches: { [Model]: number } = {}
-- How fast each mech is spinning from its thrusters, in radians per second.
local spins: { [Model]: number } = {}
-- Which way the thrusters of each mech push it now, see `MechDrive.burning`.
local burns: { [Model]: Vector3 } = {}
-- Mechs that can't jump again until the jump key goes up.
local jumped: { [Model]: boolean } = {}
-- Mechs on the way up from a jump.
local rising: { [Model]: boolean } = {}
-- Mechs that their thrusters carry, until they land, and for how many seconds each pilot has held the jump key.
local flying: { [Model]: boolean } = {}
local jumpHeld: { [Model]: number } = {}
-- For each mech that should rise faster: how high it was when it was last compared, how many seconds ago that was, how fast
-- it had risen up to then, and whether a roof stops it.
type Climb = { height: number, seconds: number, rise: number?, isStopped: boolean }
local climbs: { [Model]: Climb } = {}
-- For how many seconds each mech has hovered on its legs since it last stood on the ground.
local floated: { [Model]: number } = {}

-- For how many seconds each mech has hung on something.
local hangs: { [Model]: number } = {}
-- For how many seconds something has pressed down each mech while its legs lift it.
local presses: { [Model]: number } = {}
-- How fast each mech may rise when its legs lose the ground.
local hops: { [Model]: number } = {}

-- Where each mech last stood, how high the ground was there, and how steep the way up has been.
type Trail = { position: Vector3, ground: number, slope: number }
local trails: { [Model]: Trail } = {}
-- How far each mech leans or lies, and the way it faces without that.
local tips: { [Model]: Tipping.State } = {}
local headings: { [Model]: CFrame } = {}
-- The up of the ground that each mech on wheels or tracks lies along, while that isn't level.
local slopes: { [Model]: Vector3 } = {}
-- The mechs that this device or server drives. It only watches the others, so it knows none of the above about them.
local driven: { [Model]: boolean } = {}

local function number(mech: Model, name: string): number
	local value = mech:GetAttribute(name)
	assert(typeof(value) == "number", `Missing mech attribute {name}`)
	return value
end

-- The way `root` points, flat.
local function flatFacing(root: BasePart): CFrame
	local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	return if look.Magnitude > 1e-3 then CFrame.lookAlong(Vector3.zero, look) else root.CFrame.Rotation
end

-- What stops this mech.
local function groundParams(mech: Model): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	return params
end

-- What `cast` finds under a mech whose feet should be `feet` high, and whether that is only another mech. Legs never push
-- off another mech: two of them side by side took each other's blocks for steps, and lifted each other 145 studs into the
-- air (Studio, 2026-12-25). One that lands on top of another lies on it with its own weight, and can walk off.
local function groundFrom(
	mech: Model,
	feet: number,
	cast: (params: RaycastParams) -> RaycastResult?
): (RaycastResult?, boolean)
	local params = groundParams(mech)
	local passed: { Instance } = { mech }
	local top: RaycastResult? = nil
	while true do
		local hit = cast(params)
		local other = hit and hit.Instance:FindFirstAncestorWhichIsA("Model")
		if not hit or not other or not other:GetAttribute("FeetLow") then
			return hit or top, not hit and top ~= nil
		end
		if not top and hit.Position.Y <= feet + ON_MECH then
			top = hit
		end
		table.insert(passed, other)
		params.FilterDescendantsInstances = passed
	end
end

-- Turns a level mech so its up points along `up`.
local function slopeTurn(up: Vector3): CFrame
	local flat = up * Vector3.new(1, 0, 1)
	return if flat.Magnitude < 1e-4
		then CFrame.identity
		else Tipping.rotation(flat.Unit * math.acos(math.clamp(up.Y, -1, 1)))
end

-- Whether a mech has nothing but wheels and tracks, so it lies along the ground.
local function isOnWheels(mech: Model): boolean
	local steering = mech:GetAttribute("Steer")
	return steering == "car" or steering == "tank"
end

-- The up of the ground under the corners of a mech on wheels or tracks. `last` is the up it lies along now. Nil in the air,
-- and on another mech: leaning along its blocks pressed against them, and the mech hopped there on its own.
local function slopeUnder(mech: Model, root: BasePart, last: Vector3): Vector3?
	if not isOnWheels(mech) then
		return Vector3.yAxis
	end
	local low, high = mech:GetAttribute("FeetLow"), mech:GetAttribute("FeetHigh")
	assert(typeof(low) == "Vector3" and typeof(high) == "Vector3", "Missing mech feet")
	local frame = CFrame.new(root.Position) * slopeTurn(last) * flatFacing(root)
	local bottom, count = -number(mech, "Height"), 0
	local lowest = math.huge
	for _, x in { low.X, high.X } do
		for _, z in { low.Z, high.Z } do
			lowest = math.min(lowest, (frame * Vector3.new(x, bottom, z)).Y)
		end
	end
	local function corner(x: number, z: number): Vector3?
		local spot = frame * Vector3.new(x, bottom, z)
		-- The raised corners look as far down as the lowest one. Without that a long car that backed off a steep slope kept its
		-- front wheels in the air on flat ground, for good (Studio, 2026-12-25).
		local down = Vector3.yAxis * -(SWEEP_FROM + SLOPE_REACH + spot.Y - lowest)
		local hit, isMech = groundFrom(mech, spot.Y, function(params)
			return workspace:Raycast(spot + Vector3.yAxis * SWEEP_FROM, down, params)
		end)
		if not hit or isMech then
			return nil
		end
		count += 1
		return hit.Position
	end
	local one, two = corner(low.X, low.Z), corner(high.X, low.Z)
	local three, four = corner(low.X, high.Z), corner(high.X, high.Z)
	if count == 0 then
		return nil
	end
	-- Over an edge it keeps the way it lies.
	local goal = last
	if count >= 3 then
		-- On a steep hill the lowest corner can be out of reach. The other three say where the ground would be there.
		local a = one or (two :: Vector3) + (three :: Vector3) - (four :: Vector3)
		local b = two or a + (four :: Vector3) - (three :: Vector3)
		local c = three or a + (four :: Vector3) - b
		local d = four or b + c - a
		goal = (c + d - a - b):Cross(b + d - a - c).Unit
		local flat = goal * Vector3.new(1, 0, 1)
		if goal.Y < math.cos(MOST_SLOPE) then
			goal = flat.Unit * math.sin(MOST_SLOPE) + Vector3.yAxis * math.cos(MOST_SLOPE)
		end
	end
	return goal
end

-- Lays a mech on wheels or tracks along the ground under it. Returns the up of that ground.
local function slopeStep(mech: Model, root: BasePart, seconds: number): Vector3
	local last = slopes[mech] or Vector3.yAxis
	-- In the air it levels out.
	local goal = slopeUnder(mech, root, last) or Vector3.yAxis
	local up = (goal + (last - goal) * math.exp(-SLOPE_GAIN * seconds)).Unit
	if up.Y > 1 - 1e-6 then
		up = Vector3.yAxis
	end
	slopes[mech] = if up == Vector3.yAxis then nil else up
	return up
end

-- How far the ground is below the root, measured at the highest point under the feet. On a slope that is the highest
-- one over ground that faces `up`. It looks `deeper` studs further down than usual. Also returns whether it is only another
-- mech.
local function groundBelow(
	mech: Model,
	root: BasePart,
	height: number,
	up: Vector3,
	deeper: number?
): (number?, boolean)
	local low, high = mech:GetAttribute("FeetLow"), mech:GetAttribute("FeetHigh")
	assert(typeof(low) == "Vector3" and typeof(high) == "Vector3", "Missing mech feet")
	local middle = (low + high) / 2
	-- The box stays along the ground while the mech leans.
	local start = CFrame.new(root.Position + Vector3.yAxis * (SWEEP_FROM - height))
		* slopeTurn(up)
		* flatFacing(root)
		* CFrame.new(middle.X, 0, middle.Z)
	local size = Vector3.new(high.X - low.X + LOOK_AHEAD * 2, 1, high.Z - low.Z + LOOK_AHEAD * 2)
	local way = Vector3.yAxis * -(SWEEP_FROM + REACH + (deeper or 0))
	local hit, isMech = groundFrom(mech, root.Position.Y - height, function(params)
		return workspace:Blockcast(start, size, way, params)
	end)
	if hit and up ~= Vector3.yAxis then
		-- Where the bottom of the box is right under the root when it touches the ground.
		return height - SWEEP_FROM + 0.5 / up.Y + hit.Distance, isMech
	end
	return if hit then root.Position.Y - hit.Position.Y else nil, isMech
end

-- How much higher a mech has to ride while it leans, in studs, so it stands on its low side. It turns around its middle,
-- so without this the low side presses into the ground, and the ground keeps it upright. It goes by how far the blocks
-- really lean now, because the body takes a moment to follow. `up` is the way the ground faces.
local function leanLift(mech: Model, root: BasePart, up: Vector3): number
	local tip = tips[mech]
	if not tip or Tipping.isSettled(tip) then
		-- A car that this device only watches can lean without a state here.
		if up == Vector3.yAxis and (driven[mech] or not isOnWheels(mech)) then
			return 0
		end
		-- Only the corners that don't lie along the ground yet.
		local low, high = mech:GetAttribute("FeetLow"), mech:GetAttribute("FeetHigh")
		assert(typeof(low) == "Vector3" and typeof(high) == "Vector3", "Missing mech feet")
		local height, way = number(mech, "Height"), root.CFrame:VectorToObjectSpace(up)
		local lowest = math.min(low.X * way.X, high.X * way.X) + math.min(low.Z * way.Z, high.Z * way.Z)
		return math.max(height * way.Y - lowest - height, 0) / up.Y
	end
	local lowest = math.huge
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and block:IsA("BasePart") then
			local frame, half = block.CFrame, block.Size / 2
			local right, top, back =
				math.abs(frame.RightVector:Dot(up)),
				math.abs(frame.UpVector:Dot(up)),
				math.abs(frame.LookVector:Dot(up))
			local down = if Parts.jobs[block.Name] == "Wheel"
				-- Round, so it stands on its rim however it is turned.
				then right * half.X + math.sqrt(math.max(1 - right * right, 0)) * half.Y
				else right * half.X + top * half.Y + back * half.Z
			lowest = math.min(lowest, (frame.Position - root.Position):Dot(up) - down)
		end
	end
	if lowest == math.huge then
		return 0
	end
	-- Room to lean further, or the ground would stop it here.
	local missing = 1 - root.CFrame.UpVector:Dot((Tipping.rotation(tip.lean) * slopeTurn(up)).UpVector)
	local room = if missing > 1e-4 then LEAN_ROOM else 0
	return (-lowest - number(mech, "Height") + room) / up.Y
end

-- How far a mech leans or lies now. One that falls over ends up on its side on the ground that is there, so on a hill it
-- doesn't hang level over the slope.
local function leanOf(mech: Model, root: BasePart, tip: Tipping.State): CFrame
	local lean = Tipping.rotation(tip.lean)
	local share = (tip.lean.Magnitude - Tipping.FALL) / (Tipping.LIE - Tipping.FALL)
	if not Tipping.isDown(tip) or share <= 0 then
		return lean
	end
	local params = groundParams(mech)
	local far = number(mech, "Height")
	-- How much the ground rises along `way`, for each stud, from one end of the mech to the other.
	local function rise(way: Vector3): number
		local down = Vector3.yAxis * -3 * far
		local from = root.Position + Vector3.yAxis * far
		local ahead, behind =
			workspace:Raycast(from + way * far, down, params), workspace:Raycast(from - way * far, down, params)
		return if ahead and behind then (ahead.Position.Y - behind.Position.Y) / (2 * far) else 0
	end
	local slope = Vector3.new(-rise(Vector3.xAxis), 1, -rise(Vector3.zAxis)).Unit
	local steep = math.min(math.acos(math.clamp(slope.Y, -1, 1)), MOST_LIE_SLOPE)
	if steep < 1e-3 then
		return lean
	end
	return Tipping.rotation((slope * Vector3.new(1, 0, 1)).Unit * steep * math.min(share, 1)) * lean
end

-- Whether a mech has ground under its feet. Its legs use this to know when to step and when it lands.
function MechDrive.grounded(mech: Model, root: BasePart): boolean
	local slope = slopes[mech] or Vector3.yAxis
	if not driven[mech] then
		-- On a narrow bridge every corner can be past the edge while the wheels stand on it. The box below finds that.
		slope = slopeUnder(mech, root, root.CFrame.UpVector) or root.CFrame.UpVector
	end
	local height = (number(mech, "Height") + CLEARANCE) / slope.Y
		+ MechDrive.hoverGap(mech)
		+ leanLift(mech, root, slope)
	return groundBelow(mech, root, height, slope) ~= nil
end

-- How high a mech on nothing but rotors and wings floats over the ground. 0 for anything else.
function MechDrive.hoverGap(mech: Model): number
	return number(mech, "HoverGap")
end

-- How far a mech's body has dropped from crouching, in studs. 0 for a mech standing up.
function MechDrive.crouchDepth(mech: Model): number
	return crouches[mech] or 0
end

-- Lowers or raises a mech on legs toward where its pilot wants it.
local function crouchStep(mech: Model, seconds: number, sinking: boolean)
	-- With the last leg gone there is nothing to stand up with, so it is up at once.
	if mech:GetAttribute("CanCrouch") ~= true then
		crouches[mech] = nil
		return
	end
	local full = number(mech, "Height") * MechDrive.CROUCH_SHARE
	local goal = if sinking then full else 0
	local depth = crouches[mech] or 0
	local change = full / MechDrive.CROUCH_TIME * seconds
	depth += math.clamp(goal - depth, -change, change)
	crouches[mech] = if depth > 0 then depth else nil
end

-- Whether a mech skates now. Its pilot switches with a key, and it walks again when it loses its skating legs.
function MechDrive.isSkating(mech: Model): boolean
	return mech:GetAttribute("Skating") == true and number(mech, "SkateSpeed") > 0
end

-- How fast a mech slows down or speeds up on the ground, in studs per second squared.
function MechDrive.braking(mech: Model): number
	local hold = number(mech, if MechDrive.isSkating(mech) then "SkateHold" else "Hold")
	return ACCELERATION * hold / number(mech, "Heft") ^ 2
end

-- Turns `heading` toward `toward`, by at most `most` radians.
local function turnStep(heading: CFrame, toward: Vector3, most: number): CFrame
	local way = heading:VectorToObjectSpace(toward)
	return heading * CFrame.Angles(0, math.clamp(math.atan2(-way.X, -way.Z), -most, most), 0)
end

-- Returns true while thrusters spin the mech, when steering can't turn it.
local function spinStep(mech: Model, root: BasePart, face: AlignOrientation, seconds: number): boolean
	local spin = spins[mech] or 0
	local goal = if burns[mech] then number(mech, "Spin") else 0
	local change = SPIN_UP / root.AssemblyMass * seconds
	spin += math.clamp(goal - spin, -change, change)
	if spin == 0 then
		spins[mech] = nil
		-- A car turns faster the faster it goes, a tank slower.
		local steer = mech:GetAttribute("Steer")
		local flat = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
		local share = flat.Magnitude / math.max(number(mech, "Speed"), 1)
		local turn = number(mech, "TurnRate")
			* Steering.turn(if typeof(steer) == "string" then steer else "strafe", share)
		face.MaxAngularVelocity = math.max(turn, 0.1)
		return false
	end
	if not spins[mech] then
		-- Start from the way it points now, not from where it was told to face, and without any lean.
		face.CFrame = flatFacing(root)
	end
	spins[mech] = spin
	face.CFrame = CFrame.Angles(0, spin * seconds, 0) * face.CFrame
	-- Enough to keep up with the spin.
	face.MaxAngularVelocity = math.abs(spin) * 1.5 + 1
	return true
end

-- What the thrusters add to the speed of a mech that goes `direction`. As in Robocraft, no key fires them: each one fires by
-- itself while the mech is steered the way it pushes.
local function thrustStep(mech: Model, root: BasePart, direction: Vector3): Vector3
	local way = root.CFrame:VectorToObjectSpace(direction)
	local x, z = 0, 0
	if math.abs(way.X) >= FIRES_FROM then
		x = way.X * number(mech, if way.X > 0 then "PushRight" else "PushLeft")
	end
	if math.abs(way.Z) >= FIRES_FROM then
		z = way.Z * number(mech, if way.Z > 0 then "PushBack" else "PushAhead")
	end
	burns[mech] = if x == 0 and z == 0 then nil else Vector3.new(math.sign(x), 0, math.sign(z))
	local along = root.CFrame:VectorToWorldSpace(Vector3.new(x, 0, z))
	return along
end

-- Which way its thrusters push the mech along now, in its own directions, or zero while none do. X is 1 to its right and -1
-- to its left, and Z is -1 ahead and 1 back.
function MechDrive.burning(mech: Model): Vector3
	return burns[mech] or Vector3.zero
end

-- Jumps once for each press of the jump key, and only off the ground. A press in the air doesn't jump later, when the
-- mech lands. Returns true while the jump still rises.
local function jumpStep(mech: Model, root: BasePart, grounded: boolean, pressed: boolean): boolean
	local speed = number(mech, "Jump")
	if not pressed then
		jumped[mech] = nil
	elseif not jumped[mech] then
		jumped[mech] = true
		if grounded and speed > 0 and not rising[mech] then
			rising[mech] = true
			local velocity = root.AssemblyLinearVelocity
			root.AssemblyLinearVelocity = Vector3.new(velocity.X, speed, velocity.Z)
			return true
		end
	end
	if rising[mech] and root.AssemblyLinearVelocity.Y <= 0 then
		rising[mech] = nil
	end
	return rising[mech] == true
end

-- Whether thrusters that push up, rotors or wings carry the mech now, also while it holds its height.
function MechDrive.isFlying(mech: Model): boolean
	return flying[mech] == true
end

-- How fast thrusters that push up, rotors or wings should lift the mech now, or nothing while they don't carry it.
-- Holding the jump key takes it off the ground, and pressing it in the air catches it. From then on it holds its height
-- until it lands. `climb` is how fast the view takes a mech on wings up.
local function flyStep(
	mech: Model,
	root: BasePart,
	isOnGround: boolean,
	up: boolean,
	down: boolean,
	seconds: number,
	climb: number?
): number?
	local lift = number(mech, "Fly")
	local held = if up then (jumpHeld[mech] or 0) + seconds else 0
	jumpHeld[mech] = if up then held else nil
	if lift <= 0 then
		flying[mech] = nil
		return nil
	end
	-- A mech on rotors or wings with nothing to jump with takes off at once.
	local atOnce = number(mech, "Jump") == 0 and number(mech, "AirSpeed") > 0
	if held >= Flight.TAP or up and (atOnce or not isOnGround and not rising[mech]) then
		flying[mech] = true
	end
	if not flying[mech] then
		return nil
	end
	-- Only the arena has a highest place to fly.
	local ceiling = mech:GetAttribute("Ceiling")
	local room = if typeof(ceiling) == "number" then ceiling - (root.Position.Y - number(mech, "Height")) else math.huge
	local aim = Flight.aim(lift, up, down, room)
	-- Jump and sink win over the view.
	if climb and not up and not down and Flight.canFly(lift) and room >= 0 then
		aim = Flight.glide(climb, room)
	end
	if isOnGround and aim <= 0 then
		flying[mech] = nil
		return nil
	end
	return aim
end

-- How a mech on wings flies for a push along `direction` while its pilot looks along `look`, at `speed` studs per
-- second: forward goes along the view, sideways and backward stay level at half speed. With `level`, forward stays
-- level too.
local function wingVelocity(direction: Vector3, look: Vector3, speed: number, level: boolean): Vector3
	local flat = look * Vector3.new(1, 0, 1)
	if flat.Magnitude < 1e-3 then
		return direction * speed
	end
	flat = flat.Unit
	local ahead = direction:Dot(flat)
	local side = (direction - flat * ahead) * (speed / 2)
	if ahead <= 0 then
		return side + flat * (ahead * speed / 2)
	end
	local forward = (if level then flat else look) * (ahead * speed)
	-- Slower along the view rather than off it, when that would climb or dive too fast.
	local most = if forward.Y > 0 then Flight.MAX_RISE else Flight.MAX_DIVE
	return side + forward * math.min(most / math.max(math.abs(forward.Y), 1e-6), 1)
end

-- Whether a roof stops a mech that should rise at `aim`. It goes by how the mech really moves, so it works for any shape of
-- mech and roof, also a sloped one.
local function roofStep(mech: Model, root: BasePart, aim: number, seconds: number): boolean
	local speed = root.AssemblyLinearVelocity.Y
	if aim <= 0 or speed > aim - ROOF_NEAR then
		climbs[mech] = nil
		return false
	end
	local height = root.Position.Y
	local climb: Climb = climbs[mech] or { height = height, seconds = 0, isStopped = false }
	climbs[mech] = climb
	if climb.seconds >= ROOF_TIME then
		local rise = (height - climb.height) / climb.seconds
		if climb.rise then
			climb.isStopped = rise - climb.rise < Flight.PRESS * ROOF_SHARE * climb.seconds
		end
		climb.height, climb.seconds, climb.rise = height, 0, rise
	end
	climb.seconds += seconds
	return climb.isStopped
end

-- Whether the mech's legs keep it in the air now. It gets its time back by landing.
local function floatStep(mech: Model, isOnGround: boolean, seconds: number, pressed: boolean): boolean
	if isOnGround then
		floated[mech] = nil
		return false
	end
	local used = floated[mech] or 0
	if not pressed or used >= number(mech, "Float") then
		return false
	end
	floated[mech] = used + seconds
	return true
end

-- Whether something under a mech's body reaches higher than its feet, so the body can hang on it.
local function isOverSomething(mech: Model, root: BasePart): boolean
	local low, high = mech:GetAttribute("BodyLow"), mech:GetAttribute("BodyHigh")
	assert(typeof(low) == "Vector3" and typeof(high) == "Vector3", "Missing mech body")
	local middle, height = (low + high) / 2, number(mech, "Height")
	local start = CFrame.new(root.Position + Vector3.yAxis * (low.Y + SWEEP_FROM))
		* flatFacing(root)
		* CFrame.new(middle.X, 0, middle.Z)
	local size = Vector3.new(high.X - low.X, 1, high.Z - low.Z)
	-- The bottom of the box ends at the feet.
	local down = Vector3.yAxis * -(low.Y + SWEEP_FROM + height - 0.5)
	return workspace:Blockcast(start, size, down, groundParams(mech)) ~= nil
end

-- Whether a mech pushes itself up off something its body hangs on. `high` is how far its feet are above where they should
-- be, and `wants` is whether it should be walking and falling freely.
local function hangStep(mech: Model, root: BasePart, high: number, wants: boolean, seconds: number): boolean
	local hung = hangs[mech] or 0
	local isStill = math.abs(root.AssemblyLinearVelocity.Y) < HANG_STILL
	if not wants or high <= HANG_GAP or not (isStill or hung >= HANG_TIME) then
		hangs[mech] = nil
		return false
	end
	hung += seconds
	if hung >= HANG_TIME and not isOverSomething(mech, root) then
		hangs[mech] = nil
		return false
	end
	hangs[mech] = hung
	return hung >= HANG_TIME
end

-- Whether something presses down a mech whose legs lift it. They could at once rise as fast as `wanted`, what they were told
-- a frame ago, and it rises `rise` studs a second. Pushing with all their strength against a mech that lay on it threw both
-- into the air as soon as one slipped off (Studio, 2026-12-25).
local function pressStep(mech: Model, wanted: number, rise: number, seconds: number): boolean
	local isStopped = wanted > HANG_STILL and rise > -HANG_STILL and rise < wanted / 2
	local pressed = (presses[mech] or 0) + (if isStopped then seconds else -seconds)
	presses[mech] = if pressed > 0 then math.min(pressed, PRESS_TIME + PRESS_EASE) else nil
	return pressed > PRESS_TIME
end

-- The share of its speed a mech keeps on the ground it is climbing.
local function climbStep(mech: Model, root: BasePart, below: number?): number
	if not below then
		trails[mech] = nil
		return 1
	end
	local position = root.Position
	local ground = position.Y - below
	local last = trails[mech]
	local slope = 0
	if last then
		local moved = position - last.position
		slope = Climb.next(last.slope, ground - last.ground, Vector3.new(moved.X, 0, moved.Z).Magnitude)
	end
	trails[mech] = { position = position, ground = ground, slope = slope }
	return Climb.speed(slope, number(mech, if MechDrive.isSkating(mech) then "SkateClimb" else "Climb"))
end

-- Call when a mech is gone.
function MechDrive.forget(mech: Model)
	spins[mech] = nil
	jumped[mech] = nil
	rising[mech] = nil
	flying[mech] = nil
	burns[mech] = nil
	jumpHeld[mech] = nil
	floated[mech] = nil
	hangs[mech] = nil
	presses[mech] = nil
	hops[mech] = nil
	climbs[mech] = nil
	trails[mech] = nil
	crouches[mech] = nil
	tips[mech] = nil
	headings[mech] = nil
	slopes[mech] = nil
	driven[mech] = nil
end

-- A hit pushed the mech `way`, as strong as `share` of its whole health. A `light` one only rocks it. Call it where the
-- mech is simulated: on its pilot's device, or on the server for a bot.
function MechDrive.tip(mech: Model, way: Vector3, share: number, light: boolean)
	local state = tips[mech] or Tipping.new()
	Tipping.push(state, way, share, number(mech, "Stance"), light)
	if not Tipping.isSettled(state) then
		tips[mech] = state
	end
end

-- While it lies on its side: seconds until its pilot can right it, 0 once they can. Nil otherwise.
function MechDrive.tipWait(mech: Model): number?
	local state = tips[mech]
	local lying = state and not state.righting and state.lying
	return if lying then math.max(0, Tipping.WAIT - lying) else nil
end

-- Rights it, if it lies there long enough. The jump key does the same.
function MechDrive.getUp(mech: Model)
	local state = tips[mech]
	if state and Tipping.canRight(state) then
		state.righting = true
	end
end

-- Call once per physics step. `direction` is where to go, flat and at most 1 long.
-- `facing` is the flat way its pilot aims, which the mech turns toward while it walks any way it likes. Without it, the
-- mech turns the way it goes. `jumping` makes legs jump, quadruped legs hover, thrusters that push up, rotors and wings
-- lift it, and `sinking` takes flyers down, as Robocraft's jump and crouch keys do. `look` is the way its pilot looks, one
-- stud long, with its height, which wings fly along.
function MechDrive.step(
	mech: Model,
	direction: Vector3,
	seconds: number,
	facing: Vector3?,
	jumping: boolean?,
	sinking: boolean?,
	look: Vector3?
)
	local up, down = jumping == true, sinking == true
	local root = mech.PrimaryPart
	local move = root and root:FindFirstChild("Move")
	local face = root and root:FindFirstChild("Face")
	if not root or not move or not move:IsA("LinearVelocity") or not face or not face:IsA("AlignOrientation") then
		return
	end
	driven[mech] = true
	burns[mech] = nil
	if root.Anchored then
		-- The server is moving it, such as on a lift. Come off facing the way it was put, whatever keys are held.
		face.CFrame = root.CFrame.Rotation
		flying[mech] = nil
		climbs[mech] = nil
		hangs[mech] = nil
		trails[mech] = nil
		tips[mech] = nil
		headings[mech] = nil
		slopes[mech] = nil
		return
	end
	-- The lean is put on top of the way it faces at the end of each step, so take it off first.
	local heading = headings[mech]
	if heading then
		face.CFrame = heading
	end
	local tip = tips[mech]
	if tip then
		Tipping.step(tip, seconds, up)
		if Tipping.isDown(tip) then
			-- Lying on its side or getting up, it can't drive, turn, jump or fire thrusters.
			direction, facing, up, down = Vector3.zero, nil, false, false
			flying[mech] = nil
		end
	end
	if tip and tip.lying and not tip.righting then
		-- It lies where it fell. Nothing holds it up, so it rests on its blocks.
		hangs[mech] = nil
		slopes[mech] = nil
		move.VectorVelocity, move.MaxAxesForce = Vector3.zero, Vector3.zero
		headings[mech] = face.CFrame
		face.CFrame = leanOf(mech, root, tip) * face.CFrame
		face.MaxAngularVelocity = TIP_SPEED
		return
	end

	-- The same key takes a flyer down, and its legs only crouch once it stands on them.
	local crouching = down and not flying[mech]
	crouchStep(mech, seconds, crouching)
	local slope = slopeStep(mech, root, seconds)
	local height = (number(mech, "Height") + CLEARANCE) / slope.Y
		+ MechDrive.hoverGap(mech)
		- MechDrive.crouchDepth(mech)
		+ leanLift(mech, root, slope)
	local ground, isOnMech = groundBelow(mech, root, height, slope)

	-- Wheels and tracks only drive the way the body points. In the air nothing grips, so they keep what they had.
	local wish = direction
	local steering = mech:GetAttribute("Steer")
	if ground and steering == "car" then
		-- Fast wheels lean out of a hard turn, and a top-heavy car can roll over, as in Robocraft.
		local turning = root.AssemblyAngularVelocity.Y
		local going = root.AssemblyLinearVelocity
		local pull = Vector3.new(turning * going.Z, 0, -turning * going.X)
		if pull.Magnitude > 1 then
			local balance = mech:GetAttribute("Balance")
			local state = tip or Tipping.new()
			Tipping.sway(state, pull, seconds, workspace.Gravity, if typeof(balance) == "number" then balance else 1)
			tips[mech], tip = state, state
		end
	end
	local airSpeed = number(mech, "AirSpeed")
	local wings: Vector3? = nil
	if look and airSpeed > 0 and mech:GetAttribute("Glides") == true then
		wings = wingVelocity(direction, look, airSpeed, up or down)
	end
	local goingUp = jumpStep(mech, root, ground ~= nil, up)
	local aim = flyStep(mech, root, ground ~= nil, up, down, seconds, if wings then wings.Y else nil)
	-- Rotors and wings have their own speed while they fly it, and then the ground under it doesn't matter.
	local airborne = aim ~= nil and airSpeed > 0
	if ground and not airborne and typeof(steering) == "string" then
		local ahead = root.CFrame.LookVector * Vector3.new(1, 0, 1)
		if ahead.Magnitude > 1e-3 then
			direction = Steering.drive(steering, direction, ahead.Unit, facing)
		end
	end
	local skating = MechDrive.isSkating(mech)
	local climbing = climbStep(mech, root, if isOnMech then nil else ground)
	local velocity = direction * number(mech, if skating then "SkateSpeed" else "Speed") * climbing
	if airborne then
		velocity = direction * airSpeed
	end
	if airborne and wings then
		velocity = Vector3.new(wings.X, 0, wings.Z)
	end
	velocity += thrustStep(mech, root, direction)
	if crouching and mech:GetAttribute("CanCrouch") == true then
		velocity *= MechDrive.CROUCH_SPEED
	end
	local push = root.AssemblyMass * MechDrive.braking(mech)
	-- The way up from a jump doesn't count against the time it can hover. Thrusters that lift it go first, and ones too
	-- weak for that only slow its fall once it can't hover anymore.
	local isLifted = aim ~= nil and Flight.canFly(number(mech, "Fly"))
	if not isLifted and not goingUp and floatStep(mech, ground ~= nil, seconds, up) then
		aim = FLOAT_RISE
	end
	local isStopped = roofStep(mech, root, aim or 0, seconds)
	local hop = hops[mech]
	hops[mech] = nil
	if hop and (not ground or isOnMech) and not goingUp and not aim then
		local going = root.AssemblyLinearVelocity
		root.AssemblyLinearVelocity = Vector3.new(going.X, math.min(going.Y, hop), going.Z)
	end
	-- A floating mech has no legs to push with, and neither has a mech that lost everything it moves with.
	local canPush = number(mech, "HoverGap") == 0 and number(mech, "Speed") > 0
	local wants = canPush and wish.Magnitude > 0.1 and not goingUp and not aim and not down
	if hangStep(mech, root, if ground then ground - height else math.huge, wants, seconds) then
		local pull = Flight.pull(root.AssemblyLinearVelocity.Y, HANG_RISE, workspace.Gravity, seconds)
		move.VectorVelocity = Vector3.new(velocity.X, HANG_RISE, velocity.Z)
		move.MaxAxesForce = Vector3.new(push, root.AssemblyMass * pull, push)
	elseif ground and not goingUp and not aim then
		-- On a slow device no more than all of the way in one frame, or it would overshoot.
		local gain = math.min(if tip then LEAN_GAIN else LIFT_GAIN, 1 / seconds)
		-- On a slope it also goes up or down as fast as the ground does.
		local going = root.AssemblyLinearVelocity
		local climb = -(going.X * slope.X + going.Z * slope.Z) / slope.Y
		local lift = math.clamp((height - ground) * gain + climb, -LIFT_SPEED, LIFT_SPEED)
		-- When it sinks much slower than it should, its body lies on something, such as the edge of a ledge. Its legs don't
		-- press it onto that, or it would stick there. It rests with its own weight and slides off.
		local isHeld = lift < -HANG_STILL and going.Y > math.max(lift * HELD_SHARE, -HELD_SINK) and going.Y < HELD_BOB
		hops[mech] = math.max(HOP_SPEED, climb)
		local strength = 2000
		if isHeld or isOnMech then
			strength = 0
		elseif pressStep(mech, move.VectorVelocity.Y, going.Y, seconds) and lift > 0 then
			lift, strength = math.min(lift, PRESS_RISE), PRESS_FORCE
		end
		move.VectorVelocity = Vector3.new(velocity.X, lift, velocity.Z)
		move.MaxAxesForce = Vector3.new(push, root.AssemblyMass * strength, push)
	else
		presses[mech] = nil
		-- In the air there is no grip. Thrusters that push up carry the mech and let it steer. Without them, it falls.
		local upward = aim or -Flight.MAX_FALL
		local speed = root.AssemblyLinearVelocity.Y
		local pull = Flight.pull(speed, upward, workspace.Gravity, seconds, isLifted, isStopped)
		local steer = if aim then root.AssemblyMass * ACCELERATION * AIR_HOLD else 0
		move.VectorVelocity = Vector3.new(velocity.X, upward, velocity.Z)
		move.MaxAxesForce = Vector3.new(steer, root.AssemblyMass * pull, steer)
	end
	local toward = facing or (if wish.Magnitude > 0.1 then wish else nil)
	if not spinStep(mech, root, face, seconds) then
		if tip or slope ~= Vector3.yAxis then
			-- Roblox has one speed limit for turning and leaning together. So the heading turns here at the mech's own
			-- rate, from where the body points now, and the limit leaves room for the lean on top.
			local turn = face.MaxAngularVelocity
			local from = heading or flatFacing(root)
			face.CFrame = if toward then turnStep(from, toward, turn * seconds) else from
			face.MaxAngularVelocity = turn + TIP_SPEED
		elseif toward then
			face.CFrame = CFrame.lookAlong(Vector3.zero, toward)
		end
	end
	if tip and Tipping.isSettled(tip) then
		tips[mech], tip = nil, nil
	end
	if tip or slope ~= Vector3.yAxis then
		headings[mech] = face.CFrame
		local lean = if tip then leanOf(mech, root, tip) else CFrame.identity
		face.CFrame = lean * slopeTurn(slope) * face.CFrame
	else
		headings[mech] = nil
	end
end

return MechDrive
