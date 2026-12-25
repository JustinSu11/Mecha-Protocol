-- Two mechs side by side took each other's blocks for steps and lifted each other 145 studs into the air. A spider mech did it
-- beside a bot with fists, with no key pressed (Studio, 2026-12-25). Legs never push off another mech.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local Tipping = luau.load(fs.readFile("src/shared/Tipping.luau"), {
	environment = {
		Vector3 = Vector3,
		CFrame = CFrame,
		require = function()
			return (require)("../src/shared/Pace")
		end,
	},
})()

local FRAME, GRAVITY = 1 / 60, 196.2
-- How high the ground is.
local floor = 0
-- A box of the world: the ground, or a block of a mech in the mech's own axes.
type Box = { low: any, high: any }
local mechs: { any } = {}

-- What a box of this size, or a ray without one, hits straight below `at`. What the box already touches doesn't count, as in
-- Roblox.
local function castDown(at: any, size: any, way: any, params: any)
	local bottom, best, item = at.Y - size.Y / 2, -math.huge, nil
	local function try(low, high, owner)
		local isUnder = math.abs(at.X - (low.X + high.X) / 2) < (size.X + high.X - low.X) / 2
			and math.abs(at.Z - (low.Z + high.Z) / 2) < (size.Z + high.Z - low.Z) / 2
		if isUnder and high.Y <= bottom and high.Y >= bottom + way.Y and high.Y > best then
			best, item = high.Y, owner
		end
	end
	try(Vector3.new(-1e4, -100, -1e4), Vector3.new(1e4, floor, 1e4), nil)
	for _, mech in mechs do
		if not table.find(params.FilterDescendantsInstances, mech) then
			for _, box: Box in mech.boxes do
				local root = mech.PrimaryPart.Position
				try(root + box.low, root + box.high, mech)
			end
		end
	end
	return if best > -math.huge
		then {
			Position = Vector3.new(at.X, best, at.Z),
			Distance = bottom - best,
			Instance = {
				FindFirstAncestorWhichIsA = function()
					return item
				end,
			},
		}
		else nil
end

local environment
environment = {
	require = function(name: string)
		return if name == "./Tipping" then Tipping else (require)("../src/shared/" .. string.sub(name, 3))
	end,
	typeof = function(value): string
		return if type(value) == "userdata" then "Vector3" else type(value)
	end,
	workspace = {
		Gravity = GRAVITY,
		Blockcast = function(_, start, size, way, params)
			return castDown(start.Position, size, way, params)
		end,
		Raycast = function(_, at, way, params)
			return castDown(at, Vector3.zero, way, params)
		end,
	},
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	Enum = { RaycastFilterType = { Exclude = 1 } },
	CFrame = CFrame,
	Vector3 = Vector3,
}
local MechDrive = luau.load(fs.readFile("src/shared/MechDrive.luau"), { environment = environment })()

-- A mech on legs, `height` from its middle to its feet, which are `wide` studs apart. Its blocks are `boxes`, seen from its middle.
local function newMech(x: number, y: number, height: number, wide: number, boxes: { Box })
	local function part(class: string): any
		return {
			IsA = function(_, asked: string)
				return asked == class
			end,
			CFrame = CFrame.new(),
		}
	end
	local move, face = part("LinearVelocity"), part("AlignOrientation")
	move.VectorVelocity = Vector3.zero
	local root = {
		Anchored = false,
		AssemblyMass = 1000,
		AssemblyLinearVelocity = Vector3.zero,
		AssemblyAngularVelocity = Vector3.zero,
		Position = Vector3.new(x, y + height, 0),
		CFrame = CFrame.new(x, y + height, 0),
		FindFirstChild = function(_, name: string)
			return if name == "Move" then move elseif name == "Face" then face else nil
		end,
	}
	local corner = Vector3.new(wide / 2, 0, wide / 2)
	local stats: { [string]: any } = {
		Height = height,
		HoverGap = 0,
		AirSpeed = 0,
		FeetLow = -corner - Vector3.yAxis * height,
		FeetHigh = corner - Vector3.yAxis * height,
		BodyLow = -corner,
		BodyHigh = corner + Vector3.yAxis * height,
		Speed = 150,
		Climb = 1,
		PushAhead = 0,
		PushBack = 0,
		PushLeft = 0,
		PushRight = 0,
		Hold = 1,
		Heft = 1,
		Stance = 1,
		SkateSpeed = 0,
		SkateHold = 0.5,
		SkateClimb = 0.3,
		Jump = 0,
		Float = 0,
		Fly = 0,
		Spin = 0,
		TurnRate = 1,
	}
	local mech = {
		boxes = boxes,
		stats = stats,
		move = move,
		PrimaryPart = root,
		GetAttribute = function(_, name: string)
			return stats[name]
		end,
		GetChildren = function()
			return {}
		end,
	}
	table.insert(mechs, mech)
	return mech
end
local function feetOf(mech): number
	return mech.PrimaryPart.Position.Y - mech:GetAttribute("Height")
end
-- Drives all of them for `seconds`. Returns how high the feet of `watched` got.
local function run(seconds: number, watched: any, way: any): number
	local most = -math.huge
	for _ = 1, seconds / FRAME do
		for _, mech in mechs do
			local root = mech.PrimaryPart
			MechDrive.step(mech, if mech == watched then way else Vector3.zero, FRAME)
			local now, goal = root.AssemblyLinearVelocity, mech.move.VectorVelocity
			local push = mech.move.MaxAxesForce / root.AssemblyMass * FRAME
			local fallen = now.Y - GRAVITY * FRAME
			local speed = Vector3.new(
				now.X + math.clamp(goal.X - now.X, -push.X, push.X),
				fallen + math.clamp(goal.Y - fallen, -push.Y, push.Y),
				0
			)
			root.AssemblyLinearVelocity = speed
			root.Position += speed * FRAME
			-- The block of another mech carries what comes down on it.
			for _, other in mechs do
				for _, box: Box in if other == mech then {} else other.boxes do
					local at = other.PrimaryPart.Position
					local over = feetOf(mech) - (at.Y + box.high.Y)
					local isAbove = math.abs(root.Position.X - at.X) < box.high.X + mech.boxes[1].high.X
					if isAbove and over < 0 and over - speed.Y * FRAME > -0.01 then
						root.Position -= Vector3.yAxis * over
						root.AssemblyLinearVelocity = speed * Vector3.xAxis
					end
				end
			end
			root.CFrame = CFrame.new(root.Position)
		end
		most = math.max(most, feetOf(watched))
	end
	return most
end

-- A spider's foot is a block of 10 studs, 20 away from its middle on each side. The bot's lowest cube is as tall and stands
-- between them, 3 studs beside a foot.
local function foot(x: number): Box
	return { low = Vector3.new(x - 5, -40, -5), high = Vector3.new(x + 5, -30, 5) }
end
local spider = newMech(0, 1, 40, 50, { foot(-20), foot(20) })
local bot = newMech(7, 1, 20, 10, { { low = Vector3.new(-5, -20, -5), high = Vector3.new(5, -10, 5) } })
for _, mech in { spider, bot } do
	local most = run(5, mech, Vector3.zero)
	assert(most < 3, `Two mechs side by side lifted each other {most // 1} studs up`)
end

-- A mech that comes down on top of a tall one lies on it with its own weight, and can walk off to the ground.
table.clear(mechs)
local giant = newMech(0, 1, 100, 60, { { low = Vector3.new(-30, -100, -30), high = Vector3.new(30, 60, 30) } })
local rider = newMech(0, 200, 20, 10, { { low = Vector3.new(-5, -20, -5), high = Vector3.new(5, 0, 5) } })
run(3, rider, Vector3.zero)
assert(math.abs(feetOf(rider) - 161) < 0.5, `It lies on the other's top at 161, with its feet {feetOf(rider)} high`)
assert(rider.move.MaxAxesForce.Y == 0, "Its legs push off the other mech")
assert(math.abs(feetOf(giant) - 1) < 0.5, "The one below stays on the ground")
run(3, rider, Vector3.xAxis)
assert(rider.PrimaryPart.Position.X > 100, "It can't walk off the other mech")
assert(math.abs(feetOf(rider) - 1) < 0.5, `Beside the other mech its feet are {feetOf(rider)} high`)

-- A bot walks up a hill under a spider that holds its body where it is. Its legs once pushed with ten times its weight, and
-- both flew off at 100 studs a second when it slipped free (Studio, 2026-12-25). Now they push with a few times its weight,
-- and bring it up to the ground calmly.
table.clear(mechs)
local climber = newMech(0, 1, 20, 10, { { low = Vector3.new(-5, -20, -5), high = Vector3.new(5, 0, 5) } })
run(1, climber, Vector3.zero)
local root = climber.PrimaryPart
local under = root.Position
for _ = 1, 60 do
	floor += 7 / 60
	run(FRAME, climber, Vector3.zero)
	root.Position, root.AssemblyLinearVelocity = under, Vector3.zero
end
local pushed = climber.move.MaxAxesForce.Y / root.AssemblyMass / GRAVITY
assert(pushed > 1 and pushed < 4, `Its legs push with {pushed} times its weight`)
local fastest, highest = 0, 0
for _ = 1, 60 do
	highest = math.max(highest, run(FRAME, climber, Vector3.zero))
	fastest = math.max(fastest, root.AssemblyLinearVelocity.Y)
end
assert(fastest < 40, `It shoots up at {fastest} studs a second`)
assert(math.abs(highest - 8) < 0.5 and math.abs(feetOf(climber) - 8) < 0.5, `Its feet end up {feetOf(climber)} high`)

-- With nothing on it, it takes a step of 14 studs as quickly as before.
floor += 14
run(0.25, climber, Vector3.zero)
assert(math.abs(feetOf(climber) - 22) < 1, `After a quarter of a second on a step its feet are {feetOf(climber)} high`)

-- Legs lift it up a rock at 150 studs a second, and the rock ends before it is up. It hops, and isn't thrown: 60 studs a
-- second make 9 studs.
floor += 14
run(0.1, climber, Vector3.zero)
assert(root.AssemblyLinearVelocity.Y > 80, "Its legs lift it quickly")
local before = feetOf(climber)
floor -= 200
local top = run(1, climber, Vector3.zero)
assert(top - before < 12, `It flies {top - before} studs up from the edge`)

-- A car that lands on another mech stays level, however uneven that one is on top. It leaned along its blocks once, pressed
-- against them and hopped there on its own (Studio, 2026-12-25).
table.clear(mechs)
floor = 0
newMech(0, 1, 100, 60, {
	{ low = Vector3.new(-30, -100, -30), high = Vector3.new(0, 60, 30) },
	{ low = Vector3.new(0, -100, -30), high = Vector3.new(30, 50, 30) },
})
local car = newMech(0, 165, 20, 40, { { low = Vector3.new(-20, -20, -20), high = Vector3.new(20, 0, 20) } })
car.stats.Steer = "car"
local steepest = 1
for _ = 1, 60 do
	run(FRAME, car, Vector3.zero)
	steepest = math.min(steepest, car.PrimaryPart:FindFirstChild("Face").CFrame.UpVector.Y)
end
assert(steepest > 0.9999, `It leans {math.deg(math.acos(steepest))} degrees along another mech`)
print(
	"ok: legs never push off another mech, one on top of another can walk off, one under another isn't thrown, and none flies off an edge"
)
