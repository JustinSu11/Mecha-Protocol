-- Walks a mech with the real leg animation and measures its legs. The game's services are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BodyParts = require("../src/shared/BodyParts")
local Fork = require("../src/shared/Fork")
local Gait = require("../src/shared/Gait")
local LegSkin = require("../src/shared/LegSkin")
local Parts = require("../src/shared/Parts")
local Recoil = require("../src/shared/Recoil")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
type Stomp = { position: any, force: number, block: any }

local grounded, skating = true, false
local checks = 0
-- What a ray that looks for the ground finds. Without it there is nothing, and feet stay level with each other.
local hill: ((from: any, way: any) -> { Position: any, Normal: any }?)? = nil
local stomps: { Stomp } = {}
local animate: (mech: any, root: any, seconds: number) -> ()
-- A part or weld that Walk makes. One that gets a parent can be found there by its name.
local function newPart(class: string): any
	local children: { [string]: any } = {}
	local thing: any = {}
	thing.IsA = function(_, asked: string)
		return asked == class or (asked == "BasePart" and class == "Part")
	end
	thing.FindFirstChild = function(_, name: string)
		return children[name]
	end
	thing.Destroy = function()
		thing.parent.children[thing.Name] = nil
	end
	local attributes: { [string]: any } = {}
	thing.SetAttribute = function(_, name: string, value: any)
		attributes[name] = value
	end
	thing.GetAttribute = function(_, name: string)
		return attributes[name]
	end
	thing.children = children
	return setmetatable(thing, {
		__newindex = function(self, key: string, value: any)
			if key == "Parent" then
				rawset(self, "parent", value)
				value.children[self.Name] = self
			else
				rawset(self, key, value)
			end
		end,
	})
end
-- CameraShake is left out on purpose: walking must never shake the view, so asking for it fails this test.
local modules: { [string]: any } = {
	Fork = Fork,
	Gait = Gait,
	LegSkin = LegSkin,
	Pace = require("../src/shared/Pace"),
	Parts = Parts,
	Recoil = Recoil,
	MechDrive = {
		grounded = function()
			checks += 1
			return grounded
		end,
		isSkating = function()
			return skating
		end,
		crouchDepth = function()
			return 0
		end,
		hoverGap = function()
			return 0
		end,
		CROUCH_SHARE = 0.35,
		CROUCH_TIME = 0.3,
	},
	Nearby = {
		animate = function(run)
			animate = run
		end,
	},
	WorkingParts = {
		of = function(mech: any)
			return mech:GetChildren()
		end,
	},
	Stomp = {
		land = function(position, force: number, block)
			table.insert(stomps, { position = position, force = force, block = block })
		end,
	},
}
local function named(name: string)
	return { module = name }
end
local folder = {
	WaitForChild = function(_, _name: string)
		return {
			WaitForChild = function(_, name: string)
				return named(name)
			end,
		}
	end,
}
local scripts = {
	WaitForChild = function(_, name: string)
		return named(name)
	end,
}
local environment = {
	game = {
		GetService = function(_, name: string): any
			return if name == "Players" then { LocalPlayer = { UserId = 1 } } else folder
		end,
	},
	script = { Parent = scripts },
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	Enum = { RaycastFilterType = { Exclude = 1 } },
	workspace = {
		Raycast = function(_, from, way)
			return if hill then hill(from, way) else nil
		end,
		WaitForChild = function()
			return { ChildRemoved = { Connect = function() end } }
		end,
	},
	require = function(module: { module: string })
		return assert(modules[module.module], module.module)
	end,
	Vector3 = Vector3,
	CFrame = CFrame,
}
modules.Suspension = luau.load(fs.readFile("src/client/Suspension.luau"), {
	environment = {
		game = {
			GetService = function()
				return folder
			end,
		},
		require = function(module: { module: string })
			return ({ BodyParts = BodyParts, Fork = Fork, Parts = Parts } :: any)[module.module]
		end,
		Instance = { new = newPart },
		Enum = { PartType = {}, Material = {} },
		Color3 = roblox.Color3,
		Vector3 = Vector3,
		CFrame = CFrame,
	},
})()
local Walk = luau.load(fs.readFile("src/client/Walk.luau"), { environment = environment })()
Walk.start()

-- The starter mech's legs: 50 studs tall, 28 apart, with their soles 68 studs below the middle.
local LEG, HALF, WIDE, LONG = 50, 25, 6, 8
local KNEE, ANKLE = 0, (0.14 - 0.5) * LEG
-- Where the joints of a plain leg are, which stands with its knee bent.
local plain = LegSkin.SHAPES.Leg
local PLAIN_KNEE = Vector3.new(plain.knee.x, plain.knee.y, plain.knee.z)
local PLAIN_ANKLE = Vector3.new(plain.ankle.x, plain.ankle.y, plain.ankle.z)
local HEIGHT, CLEARANCE = 68, 1
local FRAME = 1 / 60

local function weld()
	return {
		C0 = CFrame.identity,
		IsA = function(_, class: string)
			return class == "Weld"
		end,
	}
end

-- The body and the legs reach the screen in the same frame, measured in Studio.
local function motor()
	return {
		Transform = CFrame.identity,
		IsA = function(_, class: string)
			return class == "Motor6D"
		end,
	}
end

-- `pieces` is 3 for a thigh, a shin and a foot, 2 without a foot, and 1 for a model that couldn't be cut.
local function leg(x: number, pieces: number)
	local joints: { [string]: any } = { SkinJoint = weld() }
	local cuts: { [string]: number } = {}
	if pieces >= 2 then
		joints.Knee, cuts.Knee = weld(), KNEE
	end
	if pieces >= 3 then
		joints.Ankle, cuts.Ankle = weld(), ANKLE
	end
	return {
		Name = "JunkLeg",
		Size = Vector3.new(WIDE * 2, LEG, LONG * 2),
		offset = CFrame.new(x, HALF - HEIGHT, 0),
		CFrame = CFrame.identity,
		joints = joints,
		IsA = function(_, class: string)
			return class == "BasePart"
		end,
		FindFirstChild = function(_, name: string)
			return joints[name]
		end,
		GetAttribute = function(_, name: string)
			return cuts[name]
		end,
	}
end

-- Whose mech the next one is. This player is 1, and other players' mechs move unevenly on this screen.
local pilot = "1"
-- How far those mechs get in each frame, as a share of their speed, over and over.
local jumps = { 1 }

-- `sides` is where each leg is, in studs to the right of the middle.
local function mechWith(pieces: number, sides: { number }?, heft: number?)
	local bounce = motor()
	local root = {
		CFrame = CFrame.new(0, HEIGHT + CLEARANCE, 0),
		Position = Vector3.new(0, HEIGHT + CLEARANCE, 0),
		AssemblyLinearVelocity = Vector3.zero,
		AssemblyAngularVelocity = Vector3.zero,
		Anchored = false,
		bounce = bounce,
		FindFirstChild = function(_, name: string)
			return if name == "Bounce" then bounce else nil
		end,
	}
	local legs = {}
	for _, side in sides or { 14, -14 } do
		table.insert(legs, leg(side, pieces))
	end
	local mech = {
		Name = pilot,
		GetChildren = function()
			return legs
		end,
		GetAttribute = function(_, name: string)
			return if name == "Height" then HEIGHT elseif name == "Heft" then heft else nil
		end,
	}
	return mech, root, legs
end

-- Moves the mech for `seconds` at a velocity seen from itself and a turn rate. Calls `each` after every frame.
local function run(mech, root, legs, seconds: number, velocity, turn: number, each: (() -> ())?)
	for frame = 1, math.round(seconds / FRAME) do
		local share = if pilot == "1" then 1 else jumps[(frame - 1) % #jumps + 1]
		local world = root.CFrame:VectorToWorldSpace(velocity)
		root.AssemblyLinearVelocity = world
		root.AssemblyAngularVelocity = Vector3.new(0, turn, 0)
		root.CFrame = CFrame.new(world * FRAME * share) * root.CFrame * CFrame.Angles(0, turn * FRAME, 0)
		root.Position = root.CFrame.Position
		for _, block in legs do
			block.CFrame = root.CFrame * block.offset
		end
		animate(mech, root, FRAME)
		if each then
			each()
		end
	end
end

-- Where the thigh, the shin and the foot are, in the block's space.
local function frames(block)
	local thigh = block.joints.SkinJoint.C0
	local shin = if block.joints.Knee then thigh * block.joints.Knee.C0 else thigh
	return thigh, shin, if block.joints.Ankle then thigh * block.joints.Ankle.C0 else shin
end

type Walked = {
	drop: number,
	rise: number,
	left: number,
	right: number,
	nod: number,
	gap: number,
	ankle: number,
	heelFirst: boolean,
	sink: number,
	lift: number,
	slip: number,
	knee: number,
	apart: number,
	every: { number },
}

-- Gets a mech into step, then measures 4 seconds of it: the widest gap at the hip and knee and at the ankle, whether
-- every foot landed with its toes up, how far a foot went into the ground,
-- how high one lifted, how far a foot on the ground slid, how far ahead the knees got, and the time between stomps.
-- It also measures the body: how far it dropped and rose, and how far its top leaned to each side and forward.
local function walk(pieces: number, velocity, turn: number, sides: { number }?): Walked
	local mech, root, legs = mechWith(pieces, sides)
	run(mech, root, legs, 1.5, velocity, turn)
	table.clear(stomps)
	local seen: Walked = {
		drop = 0,
		rise = 0,
		left = 0,
		right = 0,
		nod = 0,
		gap = 0,
		ankle = 0,
		heelFirst = true,
		sink = 0,
		lift = 0,
		slip = 0,
		knee = -math.huge,
		apart = math.huge,
		every = {},
	}
	local stood: { [number]: any } = {}
	local clock, last, count = 0, 0, 0
	run(mech, root, legs, 4, velocity, turn, function()
		clock += FRAME
		if #stomps > count then
			if count > 0 then
				table.insert(seen.every, clock - last)
			end
			count, last = #stomps, clock
			-- Seen from the mech, the leg that just landed and the front and back of its foot.
			local right = #legs == 1 or root.CFrame:PointToObjectSpace(stomps[count].position).X > 0
			local landed = legs[if right then 1 else 2]
			local _, _, foot = frames(landed)
			local toes, heel = foot * Vector3.new(0, -HALF, -LONG), foot * Vector3.new(0, -HALF, LONG)
			seen.heelFirst = seen.heelFirst and toes.Y > heel.Y + 1
		end
		local body = root.bounce.Transform
		local top = body * Vector3.new(0, 30, 0)
		seen.drop, seen.rise = math.max(seen.drop, -body.Position.Y), math.max(seen.rise, body.Position.Y)
		seen.left, seen.right, seen.nod =
			math.max(seen.left, -top.X), math.max(seen.right, top.X), math.max(seen.nod, -top.Z)
		if #legs == 2 then
			local _, _, one = frames(legs[1])
			local _, _, other = frames(legs[2])
			local from, to = legs[1].offset * (one * Vector3.zero), legs[2].offset * (other * Vector3.zero)
			local aside, ahead = math.abs(from.X - to.X) - WIDE * 2, math.abs(from.Z - to.Z) - LONG * 2
			seen.apart = math.min(seen.apart, math.max(aside, ahead))
		end
		for index, block in legs do
			local thigh, shin, foot = frames(block)
			local hip, knee, ankle = Vector3.new(0, HALF, 0), PLAIN_KNEE, PLAIN_ANKLE
			-- The top of the leg goes along with the body.
			local carried = block.offset:Inverse() * (body * (block.offset * hip))
			seen.gap = math.max(seen.gap, (thigh * hip - carried).Magnitude, (thigh * knee - shin * knee).Magnitude)
			seen.ankle = math.max(seen.ankle, (shin * ankle - foot * ankle).Magnitude)
			seen.knee = math.max(seen.knee, -(thigh * knee).Z)
			local low = math.huge
			for _, x in { -WIDE, WIDE } do
				for _, z in { -LONG, LONG } do
					low = math.min(low, (block.CFrame * (foot * Vector3.new(x, -HALF, z))).Y - CLEARANCE)
				end
			end
			seen.sink, seen.lift = math.max(seen.sink, -low), math.max(seen.lift, low)
			local middle = block.CFrame * (foot * Vector3.new(0, -HALF, 0))
			local spot = Vector3.new(middle.X, 0, middle.Z)
			if low > 0.02 then
				stood[index] = nil
			elseif stood[index] then
				seen.slip = math.max(seen.slip, (spot - stood[index]).Magnitude)
			else
				stood[index] = spot
			end
		end
	end)
	return seen
end

-- Straight ahead at a walk: the leg stays in one piece, the feet stand still on the ground and stomp in turn.
local ahead = walk(3, Vector3.new(0, 0, -60), 0)
assert(ahead.gap < 1.5 and ahead.ankle < 0.01, `A joint came {math.max(ahead.gap, ahead.ankle)} studs apart`)
assert(ahead.heelFirst, "A foot should land heel first")
-- The body drops onto every foot that lands, swings back up a little, and leans toward that foot: left, right, forward.
-- The design doc gives these for a leg of 50 studs: a drop of 3.5, a lift of 9 and a cycle of 60.
local dip = 3.5 / 50 * LEG
assert(ahead.drop > dip * 0.85 and ahead.drop < dip * 1.25, `The body dropped {ahead.drop} studs`)
assert(ahead.rise > 0.2 and ahead.rise < dip * 0.3, `The body rose {ahead.rise} studs`)
assert(ahead.left > 0.5 and ahead.right > 0.5 and ahead.nod > 0.5, "The body should lean toward the foot that landed")
assert(math.abs(ahead.left - ahead.right) < 0.2, "The body should lean as far to the left as to the right")
assert(ahead.sink < 0.01, `A foot went {ahead.sink} studs into the ground`)
assert(math.abs(ahead.lift - 9 / 50 * LEG) < 0.1, `Feet lifted {ahead.lift} studs`)
assert(ahead.slip < 0.5, `A planted foot slid {ahead.slip} studs`)
assert(ahead.knee > 15, "Knees should bend forward")
assert(#ahead.every >= 5, "A walking mech should stomp")
for _, wait in ahead.every do
	assert(math.abs(wait - 60 / 50 * LEG / 2 / 60) < 0.03, `Stomps came {wait} seconds apart`)
end
for _, stomp in stomps do
	assert(
		math.abs(stomp.force - 1) < 0.01 and math.abs(stomp.position.Y - CLEARANCE) < 0.01,
		"A step lands on the ground"
	)
	assert(stomp.block and stomp.block.Name == "JunkLeg", "A step doesn't say which leg made it")
end
-- At the starter mech's full speed of 150 studs a second it runs: both feet are off the ground for a moment, so it goes
-- further with every step. With a leg of 50 studs a full cycle covers 120. Its feet still stand still where they land.
local running = walk(3, Vector3.new(0, 0, -150), 0)
assert(running.gap < 1.5 and running.ankle < 0.01 and running.sink < 0.01, "A leg came apart or sank at a run")
assert(running.slip < 0.5, `A planted foot slid {running.slip} studs at a run`)
assert(running.heelFirst and math.abs(running.lift - 9 / 50 * LEG) < 0.1, "A run should look like the walk")
for _, wait in running.every do
	assert(math.abs(wait - 120 / 50 * LEG / 2 / 150) < 0.03, `Stomps came {wait} seconds apart at a run`)
end

-- Backward, sideways, turning on the spot and turning while walking: feet still stand where they land.
local ways = {
	backward = { Vector3.new(0, 0, 60), 0 },
	sideways = { Vector3.new(40, 0, 0), 0 },
	["on the spot"] = { Vector3.zero, 1.5 },
	["in a curve"] = { Vector3.new(0, 0, -60), 1 },
}
for name, way in ways do
	local seen = walk(3, way[1], way[2])
	assert(seen.gap < 1.5 and seen.ankle < 0.01 and seen.sink < 0.01, `A leg came apart or sank while walking {name}`)
	assert(seen.slip < 0.5, `A planted foot slid {seen.slip} studs while walking {name}`)
	assert(seen.apart > 0.5, `The feet came within {seen.apart} studs of each other while walking {name}`)
	-- Two legs in a line take shorter and lower steps, so their knees bend less.
	local bent = if name == "sideways" then 6 else 10
	assert(seen.knee > bent and #seen.every >= 2, `Knees bend forward and feet stomp while walking {name}`)
end
-- A slow mech takes the same slow steps, only shorter and softer.
local slow = walk(3, Vector3.new(0, 0, -8), 0)
assert(slow.slip < 0.5 and slow.lift < ahead.lift * 0.6 and stomps[1].force < 0.6, "A slow mech should shuffle")

-- Another player's mech moves in uneven jumps, and its feet still stand where they land.
pilot = "2"
-- The last two are owners at 15 and 10 frames a second, seen at 60.
for _, pattern in { { 0, 1.7, 0.3, 2 }, { 0, 0, 0, 4 }, { 0, 0, 0, 0, 0, 6 } } do
	jumps = pattern
	for name, way in { ahead = Vector3.new(0, 0, -60), sideways = Vector3.new(40, 0, 0) } do
		local seen = walk(3, way, 0)
		assert(seen.slip < 0.5, `Another player's planted foot slid {seen.slip} studs {name}, every {#pattern} frames`)
		assert(#seen.every >= 2 and seen.gap < 1.5, `Another player's mech should walk whole {name}`)
	end
end
pilot = "1"

-- A mech on one leg bounces and nods too.
local hopping = walk(3, Vector3.new(0, 0, -60), 0, { 0 })
assert(hopping.drop > dip * 0.85 and hopping.nod > 0.5, "A mech on one leg should bounce")
assert(hopping.gap < 1.5 and hopping.slip < 0.5 and hopping.left < 0.01 and hopping.right < 0.01)

-- The body of a mech can hang as low as its soles. Its blocks are solid, so a bounce may never take them into the
-- ground, or the mech would stop with every step. It still leans, and a body with room below it bounces as before.
do
	-- How deep the lowest corner of the body gets below the soles, and how far the body leans, in degrees. `low` is how
	-- high above the soles the body starts.
	local function dips(low: number): (number, number, number)
		local mech, root, legs = mechWith(3, { 60, -60 })
		local corners = { Vector3.new(-40, low - HEIGHT, -20), Vector3.new(40, low - HEIGHT + 40, 20) }
		local own = mech.GetAttribute
		mech.GetAttribute = function(self, name: string): any
			return if name == "BodyLow" then corners[1] elseif name == "BodyHigh" then corners[2] else own(self, name)
		end
		local deepest, lean, drop = -math.huge, 0, 0
		run(mech, root, legs, 3, Vector3.new(0, 0, -60), 0, function()
			local body = root.bounce.Transform
			for _, x in { -40, 40 } do
				for _, z in { -20, 20 } do
					deepest = math.max(deepest, -HEIGHT - (body * Vector3.new(x, low - HEIGHT, z)).Y)
				end
			end
			lean = math.max(lean, math.deg(math.acos(math.clamp(body.UpVector.Y, -1, 1))))
			drop = math.max(drop, -body.Position.Y)
		end)
		return deepest, lean, drop
	end
	local deepest, lean = dips(0)
	assert(deepest < 0.01, `A low body went {deepest} studs into the ground`)
	assert(lean > 1, `A low body only leans {lean} degrees`)
	local _, highLean, drop = dips(30)
	assert(drop > dip * 0.85 and math.abs(lean - highLean) < 0.01, `A body with room below it only drops {drop} studs`)
end

-- Models without a foot, or in one piece, still step and stomp.
for pieces = 1, 2 do
	local seen = walk(pieces, Vector3.new(0, 0, -60), 0)
	assert(#seen.every >= 5 and seen.lift > 5, `A leg in {pieces} pieces should step`)
end

-- A mech that stops puts its feet together, and its joints are left alone after that.
local mech, root, legs = mechWith(3)
run(mech, root, legs, 2, Vector3.new(0, 0, -60), 0)
run(mech, root, legs, 2, Vector3.zero, 0)
for _, block in legs do
	for name, joint in block.joints do
		local turned = (joint.C0.LookVector + Vector3.zAxis).Magnitude + (joint.C0.UpVector - Vector3.yAxis).Magnitude
		assert(joint.C0.Position.Magnitude < 1e-4 and turned < 1e-4, `{name} isn't at rest`)
	end
end
assert(root.bounce.Transform == CFrame.identity, "The body isn't at rest")
local mark = CFrame.new(1, 2, 3)
legs[1].joints.Knee.C0 = mark
run(mech, root, legs, 0.5, Vector3.zero, 0)
assert(legs[1].joints.Knee.C0 == mark, "The joints of a standing mech were moved")
legs[1].joints.Knee.C0 = CFrame.identity

-- A mech that starts leaves its body behind for a moment, and one that stops nods forward. Returns how far the body
-- tipped back while it got to full speed and forward while it stopped, in degrees, and how far it dropped.
local function startAndStop(seconds: number, heft: number?): (number, number, number)
	local starter, base, both = mechWith(3, nil, heft)
	run(starter, base, both, 0.5, Vector3.zero, 0)
	local back, forward, drop = 0, 0, 0
	local function look()
		local up = base.bounce.Transform.UpVector
		back, forward = math.max(back, math.deg(math.asin(up.Z))), math.max(forward, -math.deg(math.asin(up.Z)))
		drop = math.max(drop, -base.bounce.Transform.Position.Y)
	end
	local frames = math.round(seconds / FRAME)
	for frame = 1, frames do
		run(starter, base, both, FRAME, Vector3.new(0, 0, -150 * frame / frames), 0, look)
	end
	local started = back
	run(starter, base, both, 1.5, Vector3.new(0, 0, -150), 0, look)
	forward = 0
	for frame = frames - 1, 0, -1 do
		run(starter, base, both, FRAME, Vector3.new(0, 0, -150 * frame / frames), 0, look)
	end
	run(starter, base, both, 2, Vector3.zero, 0, look)
	assert(base.bounce.Transform == CFrame.identity, "The body should come to rest after a stop")
	return started, forward, drop
end
-- The starter mech gets to full speed in 0.4 seconds.
local tippedBack, nodded, dropped = startAndStop(0.4)
assert(tippedBack > 3 and tippedBack < 5.5, `The body tipped {tippedBack} degrees back on a start`)
assert(nodded > 3 and nodded < 5.5, `The body nodded {nodded} degrees forward on a stop`)
-- More heft on the same legs sways further and drops deeper, and less heft does the opposite.
local heavyBack, heavyNod, heavyDrop = startAndStop(0.4, 1.5)
local lightBack, lightNod, lightDrop = startAndStop(0.4, 0.85)
assert(heavyBack > tippedBack * 1.4 and heavyNod > nodded * 1.4 and lightBack < tippedBack and lightNod < nodded)
assert(heavyDrop > dropped * 1.4 and lightDrop < dropped)
-- It never leans further than the limit, even when it stops dead.
local stopper, stopped, feet = mechWith(3, nil, 1.5)
run(stopper, stopped, feet, 1, Vector3.new(0, 0, -225), 0)
run(stopper, stopped, feet, 1, Vector3.zero, 0, function()
	local up = stopped.bounce.Transform.UpVector
	assert(math.acos(math.clamp(up.Y, -1, 1)) <= math.rad(8) + 1e-4, "The body leaned past its limit")
end)
-- A mech that is put somewhere else at once, such as by a lift, doesn't sway.
local placed, placedRoot, placedLegs = mechWith(3)
run(placed, placedRoot, placedLegs, 0.5, Vector3.zero, 0)
run(placed, placedRoot, placedLegs, FRAME, Vector3.new(0, 0, -400), 0)
run(placed, placedRoot, placedLegs, FRAME, Vector3.zero, 0)
local jolted = placedRoot.bounce.Transform.UpVector
assert(math.abs(jolted.X) < 1e-6 and math.abs(jolted.Z) < 1e-6, "A mech that was placed shouldn't sway")

-- In the air the legs tuck up without a sound. On landing both feet come down hard.
grounded = false
table.clear(stomps)
local tucked = 0
run(mech, root, legs, 0.8, Vector3.new(0, -90, 0), 0, function()
	local _, _, foot = frames(legs[1])
	tucked = math.max(tucked, (foot * Vector3.new(0, -HALF, 0)).Y + HALF)
end)
assert(math.abs(tucked - Gait.TUCK * LEG) < 0.5 and #stomps == 0, "Legs should tuck up in the air")
grounded = true
local landed = 0
run(mech, root, legs, 0.5, Vector3.zero, 0, function()
	landed = math.max(landed, -root.bounce.Transform.Position.Y)
	local top = root.bounce.Transform * Vector3.new(0, 30, 0)
	assert(math.abs(top.X) < 0.01 and math.abs(top.Z) < 0.01, "A mech that lands on both feet shouldn't lean")
end)
assert(#stomps == 2 and stomps[1].force == 1.5 and stomps[2].force == 1.5, "Both feet should land hard")
-- The body drops 1.5 times as far as for a step, not 3 times: two feet that land together count once.
assert(math.abs(landed - dip * 1.5) < 0.1, `The body dropped {landed} studs on landing`)
-- The same fall on a lift makes no stomp, because the mech is being carried.
grounded = false
run(mech, root, legs, 0.8, Vector3.new(0, -90, 0), 0)
root.Anchored = true
table.clear(stomps)
run(mech, root, legs, 2, Vector3.zero, 0)
assert(#stomps == 0 and root.bounce.Transform == CFrame.identity, "A carried mech shouldn't stomp or bounce")

grounded = true
-- A spider mech with three legs on each side, 20 studs apart. Its hips are 10 studs from the middle and 20 up.
local function spiderWith(job: string)
	local spider, body, spiderLegs = mechWith(3, { 1, 2, 3, 4, 5, 6 })
	spider.GetAttribute = function(_, name: string)
		return if name == "Height" then 20 else nil
	end
	for index, block in spiderLegs do
		local right, row = index % 2 == 1, math.ceil(index / 2) - 2
		block.Name = `Junk{job}`
		block.Size = Vector3.new(30, 40, 12)
		block.offset = CFrame.new(if right then 25 else -25, 0, row * 20)
			* CFrame.Angles(0, if right then 0 else math.pi, 0)
	end
	return spider, body, spiderLegs
end
local spiderWays = {
	ahead = { Vector3.new(0, 0, -55), 0 },
	backward = { Vector3.new(0, 0, 55), 0 },
	sideways = { Vector3.new(55, 0, 0), 0 },
	["in a curve"] = { Vector3.new(0, 0, -40), 1 },
}
for _, job in { "SpiderLeg", "ArchSpiderLeg" } do
	local arch = LegSkin.SHAPES[job]
	local archHip, archKnee = Vector3.new(arch.hip.x, arch.hip.y, 0), Vector3.new(arch.knee.x, arch.knee.y, 0)
	local archAnkle, archTip = Vector3.new(arch.ankle.x, arch.ankle.y, 0), Vector3.new(arch.tip.x, arch.tip.y, 0)
	for name, way in spiderWays do
		local spider, body, spiderLegs = spiderWith(job)
		run(spider, body, spiderLegs, 1, way[1], way[2])
		local planted: { [number]: any } = {}
		run(spider, body, spiderLegs, 2, way[1], way[2], function()
			local ground = body.CFrame.Position.Y - 20
			local up: { boolean } = {}
			local tips, shins = {}, {}
			for index, block in spiderLegs do
				local thigh, shin, foot = frames(block)
				local hip, knee, tip = thigh * archHip, thigh * archKnee, foot * archTip
				assert((shin * archAnkle - foot * archAnkle).Magnitude < 0.01, `A {job} lost its tip {name}`)
				-- The tip keeps pointing down while the shin above it swings.
				assert((foot.UpVector - Vector3.yAxis).Magnitude < 0.45, `The tip of a {job} fell over {name}`)
				assert((knee - shin * archKnee).Magnitude < 0.1, `A spider leg's knee came apart {name}`)
				-- The leg swings up to a straight reach and folds in, but its knee always bends up and it never points inward.
				local line = (foot * archAnkle - hip).Unit
				local bend = (knee - hip) - line * (knee - hip):Dot(line)
				assert(bend.Y > -0.01, `A spider leg's knee bent down {name}`)
				assert(tip.X > hip.X + 3, `A spider leg should reach outward {name}, not {tip.X - hip.X}`)
				local carried = block.offset:Inverse() * (body.bounce.Transform * (block.offset * archHip))
				assert((hip - carried).Magnitude < 0.1, `A spider leg left its hip {name}`)
				local at = block.CFrame * tip
				local height, spot = at.Y - ground, Vector3.new(at.X, 0, at.Z)
				assert(height > -0.01, `A spider leg's tip went into the ground {name}`)
				up[index], tips[index] = height > 0.5, body.CFrame:PointToObjectSpace(at)
				-- From the knee to the middle of the shin, where the armor is, and the thin end above the tip.
				shins[index] = {}
				for step = 0, 4 do
					local along = archKnee + (archTip - archKnee) * step / 4
					table.insert(shins[index], (block.offset * (shin * along)).Z)
				end
				if height > 0.02 then
					planted[index] = nil
				elseif planted[index] then
					assert((spot - planted[index]).Magnitude < 0.5, `A planted tip slid {name}`)
				else
					planted[index] = spot
				end
			end
			assert(table.find(up, false), `A spider mech had every foot in the air {name}`)
			for index = 1, 4 do
				assert(tips[index + 2].Z > tips[index].Z + 1, `A leg crossed the one behind it {name}`)
				-- A shin's armor is as deep as its block, 12 studs.
				for step, z in shins[index] do
					local gap = shins[index + 2][step] - z
					assert(gap > 12, `Two shins came within {gap} studs of each other {name}`)
				end
			end
		end)
		run(spider, body, spiderLegs, 2, Vector3.zero, 0)
		for _, block in spiderLegs do
			for _, joint in block.joints do
				local turned = (joint.C0.LookVector + Vector3.zAxis).Magnitude
				assert(joint.C0.Position.Magnitude < 1e-3 and turned < 1e-3, "A spider leg should rest as it was made")
			end
		end
	end
end

-- Reverse-joint legs under a mech's hips, and four quadruped legs on its sides, which stand on a point.
local function bentWith(job: string)
	local shape, isQuad = LegSkin.SHAPES[job], job == "QuadLeg"
	local size = Parts.list[`Junk{job}`].size
	local walker, body, walkerLegs = mechWith(3, if isQuad then { 1, 2, 3, 4 } else { 14, -14 })
	local tall = if isQuad then 21.5 else HEIGHT
	walker.GetAttribute = function(_, name: string)
		return if name == "Height" then tall else nil
	end
	for index, block in walkerLegs do
		block.Name = `Junk{job}`
		block.Size = Vector3.new(size[1], size[2], size[3])
		if isQuad then
			local right, front = index % 2 == 1, index <= 2
			block.offset = CFrame.new(if right then 30 else -30, size[2] / 2 - tall, if front then -20 else 20)
				* CFrame.Angles(0, if right then 0 else math.pi, 0)
		end
	end
	return walker, body, walkerLegs, shape, tall
end
local function at(point: { x: number, y: number, z: number })
	return Vector3.new(point.x, point.y, point.z)
end
local bentWays = {
	ahead = { Vector3.new(0, 0, -60), 0 },
	backward = { Vector3.new(0, 0, 60), 0 },
	sideways = { Vector3.new(40, 0, 0), 0 },
	["in a curve"] = { Vector3.new(0, 0, -50), 1 },
}
for _, job in { "Leg", "ReverseLeg", "QuadLeg" } do
	for name, way in bentWays do
		local walker, body, walkerLegs, shape, tall = bentWith(job)
		local hipRest, kneeRest, ankleRest, tip = at(shape.hip), at(shape.knee), at(shape.ankle), at(shape.tip)
		local bend = at(shape.pole)
		run(walker, body, walkerLegs, 1.5, way[1], way[2])
		table.clear(stomps)
		local planted: { [number]: any } = {}
		local lifted = 0
		run(walker, body, walkerLegs, 3, way[1], way[2], function()
			local ground = body.CFrame.Position.Y - tall
			for index, block in walkerLegs do
				local thigh, shin, foot = frames(block)
				local hip, knee, ankle = thigh * hipRest, thigh * kneeRest, shin * ankleRest
				local carried = block.offset:Inverse() * (body.bounce.Transform * (block.offset * hipRest))
				local gap = math.max((hip - carried).Magnitude, (knee - shin * kneeRest).Magnitude)
				assert(gap < 1.5, `A {job} came {gap} studs apart {name}`)
				assert((ankle - foot * ankleRest).Magnitude < 0.01, `A {job} lost its foot {name}`)
				-- The knee stays on its own side of the line from the hip to the ankle.
				local line = (ankle - hip).Unit
				local out = (knee - hip) - line * (knee - hip):Dot(line)
				assert(out:Dot(bend) > -0.01, `The knee of a {job} bent the wrong way {name}`)
				local low = math.huge
				-- A foot that is one sharp point has no corners.
				local sole = if shape.point then 0 else 1
				for _, x in { -shape.width / 2 * sole, shape.width / 2 * sole } do
					for _, z in { -block.Size.Z / 2 * sole, block.Size.Z / 2 * sole } do
						low = math.min(low, (block.CFrame * (foot * (tip + Vector3.new(x, 0, z)))).Y - ground)
					end
				end
				assert(low > -0.01, `A {job} went {-low} studs into the ground {name}`)
				lifted = math.max(lifted, low)
				local middle = block.CFrame * (foot * tip)
				local spot = Vector3.new(middle.X, 0, middle.Z)
				if low > 0.02 then
					planted[index] = nil
				elseif planted[index] then
					assert((spot - planted[index]).Magnitude < 0.5, `A planted {job} slid {name}`)
				else
					planted[index] = spot
				end
			end
		end)
		assert(lifted > 3 and #stomps >= 4, `A {job} should take real steps {name}`)
		run(walker, body, walkerLegs, 2, Vector3.zero, 0)
		for _, block in walkerLegs do
			for _, joint in block.joints do
				local turned = (joint.C0.LookVector + Vector3.zAxis).Magnitude
				assert(joint.C0.Position.Magnitude < 1e-3 and turned < 1e-3, `A {job} should rest as it was made`)
			end
		end
	end
end

-- No piece of a leg may turn over: the lower half of a spider leg spun 180 degrees around its own length in one frame
-- when it swung past straight down. This measures every piece in each frame, at the legs' top speeds, with starts and
-- stops as quick as the game's 375 studs a second in each second. The limits, an eighth of a turn of spin and a sixth in
-- all, are Claude's choice.
local TOP = { SpiderLeg = 165, ArchSpiderLeg = 165, QuadLeg = 125, Leg = 188, ReverseLeg = 195 }
grounded, skating, pilot, hill = true, false, "1", nil
-- How far a piece turned, and how much of that was a spin around its own length, in degrees.
local function turnBetween(from, to, long): (number, number)
	local by = to * from:Inverse()
	local cosine = (by.RightVector.X + by.UpVector.Y - by.LookVector.Z - 1) / 2
	local before, after = from:VectorToWorldSpace(long), to:VectorToWorldSpace(long)
	-- The shortest way from the old direction to the new one has no spin. What is left of the turn is spin.
	local side = before:Cross(Vector3.new(0.31, 0.53, 0.79)).Unit
	local over = before:Cross(after)
	local swung = if over.Magnitude > 1e-6
		then CFrame.fromAxisAngle(over.Unit, math.atan2(over.Magnitude, before:Dot(after))):VectorToWorldSpace(side)
		else side
	local spin = math.acos(math.clamp(swung:Dot(by:VectorToWorldSpace(side)), -1, 1))
	return math.deg(math.acos(math.clamp(cosine, -1, 1))), math.deg(spin)
end
for job, top in TOP do
	local shape = LegSkin.SHAPES[job]
	local thighWay, shinWay = (at(shape.knee) - at(shape.hip)).Unit, (at(shape.ankle) - at(shape.knee)).Unit
	for _, slope in { 0, 20, -20 } do
		local build = if job == "SpiderLeg" or job == "ArchSpiderLeg" then spiderWith else bentWith
		local walker, body, walkerLegs = build(job)
		local tall = walker:GetAttribute("Height")
		local rise = math.tan(math.rad(slope))
		if slope ~= 0 then
			hill = function(from, _way)
				return { Position = Vector3.new(from.X, -from.Z * rise, from.Z), Normal = Vector3.new(0, 1, rise).Unit }
			end
		end
		local before: { [number]: any } = {}
		local moving = Vector3.zero
		-- Its feet find the slope first.
		local isSettled = slope == 0
		-- Takes the mech to a velocity and keeps it there. `isCarried` lets it jump or fall.
		local function go(what: string, seconds: number, velocity, turn: number, isCarried: boolean?)
			for _ = 1, math.round(seconds / FRAME) do
				local more = velocity - moving
				moving = if isCarried or more.Magnitude < 375 * FRAME
					then velocity
					else moving + more.Unit * 375 * FRAME
				run(walker, body, walkerLegs, FRAME, moving, turn)
				if not isCarried then
					local spot = body.CFrame.Position
					body.CFrame += Vector3.new(0, tall - spot.Z * rise - spot.Y, 0)
				end
				for index, block in walkerLegs do
					local thigh, shin = frames(block)
					if isSettled and before[index] then
						for piece, now in { thigh = { thigh, thighWay }, shin = { shin, shinWay } } do
							local turned, spun = turnBetween(before[index][piece], now[1], now[2])
							local found = `The {piece} of a {job} {what} on a slope of {slope}`
							assert(spun < 45, `{found} spun {spun} degrees around its own length in a frame`)
							assert(turned < 60, `{found} turned {turned} degrees in a frame`)
						end
					end
					before[index] = { thigh = thigh, shin = shin }
				end
			end
		end
		go("standing", 0.5, Vector3.zero, 0)
		isSettled = true
		for _, share in { 0.6, 1 } do
			for name, way in
				{
					ahead = Vector3.new(0, 0, -1),
					backward = Vector3.new(0, 0, 1),
					sideways = Vector3.new(1, 0, 0),
					aslant = Vector3.new(-0.7, 0, -0.7),
				}
			do
				local fast = way * top * share
				go(`{name} at {top * share}`, 1, fast, 0)
				go(`in a curve {name} at {top * share}`, 1, fast, 1.5)
				go(`turning around from {name} at {top * share}`, 1, fast * -1, 0)
				go(`stopping from {name} at {top * share}`, 0.8, Vector3.zero, 0)
			end
		end
		go("turning on the spot", 1, Vector3.zero, 1.5)
		go("turning on the spot the other way", 1, Vector3.zero, -2)
		if slope == 0 then
			go("before a jump", 0.7, Vector3.new(0, 0, -top), 0)
			grounded = false
			go("jumping", 0.5, Vector3.new(0, 60, -top), 0, true)
			go("falling", 0.5, Vector3.new(0, -60, -top), 0, true)
			grounded = true
			go("landing", 1, Vector3.new(0, 0, -top), 0)
			go("standing after landing", 0.5, Vector3.zero, 0)
		end
		hill = nil
	end
end

-- Legs never step so quickly that they flicker, however close together they sit: Justin saw that on a spider mech on
-- 2026-12-24, while it walked and while it turned. Mech Revolution's spider legs take 0.57 seconds for a step, and Justin
-- wants ours slower. The mechs here turn at 2 radians a second, the most a mech can, and go at their legs' top speeds.
-- No leg jumps to another pose either, whether it stands, lifts, swings or lands: in Mech Revolution a thigh turns about 15.5
-- degrees in 1/60 of a second at most, as traced from video. In Studio, thighs turned by 38 on a mech that walked sideways.
local MOST_TURN = 15.5
-- How far the thigh or the shin of any leg turned since the last time, in degrees.
local function mostTurned(mechLegs, before: { [number]: { any } }): number
	local most = 0
	for index, block in mechLegs do
		local thigh, shin = frames(block)
		local last = before[index]
		if last then
			local swung, bent = turnBetween(last[1], thigh, Vector3.xAxis), turnBetween(last[2], shin, Vector3.xAxis)
			most = math.max(most, swung, bent)
		end
		before[index] = { thigh, shin }
	end
	return most
end
grounded = true
for _, job in { "SpiderLeg", "QuadLeg" } do
	local size = Parts.list[`Junk{job}`].size
	local tip, top = at(LegSkin.SHAPES[job].tip), TOP[job]
	-- Below 2/5 of its top speed it walks, and faster it runs.
	local calm = top * 0.4
	-- How far apart the legs on a side sit in studs, and how many there are on each side.
	for _, row in { { 10, 3 }, { 10, 5 }, { 20, 3 }, { 20, 4 }, { 50, 2 } } do
		for name, way in
			{
				["ahead at a walk"] = { Vector3.new(0, 0, -calm), 0 },
				["sideways at a walk"] = { Vector3.new(calm, 0, 0), 0 },
				ahead = { Vector3.new(0, 0, -top), 0 },
				sideways = { Vector3.new(top, 0, 0), 0 },
				["turning on the spot"] = { Vector3.zero, 2 },
				["ahead in a turn"] = { Vector3.new(0, 0, -top), 1.5 },
				["sideways in a turn"] = { Vector3.new(top, 0, 0), -1.5 },
			}
		do
			local mech, body, mechLegs = mechWith(3, table.create(row[2] * 2, 0))
			local tall = size[2] / 2
			mech.GetAttribute = function(_, child: string)
				return if child == "Height" then tall else nil
			end
			for index, block in mechLegs do
				local isRight = index % 2 == 1
				block.Name = `Junk{job}`
				block.Size = Vector3.new(size[1], size[2], size[3])
				block.offset = CFrame.new(
					(size[1] / 2 + 10) * (if isRight then 1 else -1),
					0,
					(math.ceil(index / 2) - (row[2] + 1) / 2) * row[1]
				) * CFrame.Angles(0, if isRight then 0 else math.pi, 0)
			end
			run(mech, body, mechLegs, 1.5, way[1], way[2])
			local steps, slid, turned = 0, 0, 0
			local stood: { [number]: any }, poses: { [number]: { any } } = {}, {}
			run(mech, body, mechLegs, 3, way[1], way[2], function()
				local down = 0
				for index, block in mechLegs do
					local _, _, foot = frames(block)
					local spot = block.CFrame * (foot * tip)
					local isDown = spot.Y - (body.CFrame.Position.Y - tall) < 0.02
					if isDown and stood[index] then
						slid = math.max(slid, (spot - stood[index]).Magnitude)
					end
					steps += if stood[index] and not isDown then 1 else 0
					down += if isDown then 1 else 0
					stood[index] = if isDown then spot else nil
				end
				-- Only a mech that runs leaves the ground for a moment.
				assert(down > 0 or way[1].Magnitude > calm, `Every {job} was in the air {name}`)
				turned = math.max(turned, mostTurned(mechLegs, poses))
			end)
			local found = `{row[2]} {job}s on each side, {row[1]} studs apart, {name}`
			assert(steps / #mechLegs < 3 / 0.57, `{found} took {steps / #mechLegs} steps in 3 seconds`)
			assert(steps / #mechLegs >= 1, `{found} took only {steps / #mechLegs} steps in 3 seconds`)
			-- At its top speed a foot may slide along with up to an eighth of the way.
			local most = if way[1].Magnitude > calm then top * FRAME / 8 else 0.1
			assert(
				slid < most or way[2] ~= 0 and way[1] ~= Vector3.zero,
				`{found}: a standing foot slid {slid} studs in a frame`
			)
			assert(turned <= MOST_TURN, `{found}: a leg turned {turned} degrees in a frame`)
			-- Then it goes back the way it came.
			for frame = 1, 90 do
				local share = math.max(1 - frame / 45, -1)
				run(mech, body, mechLegs, FRAME, way[1] * share, way[2] * share)
				turned = math.max(turned, mostTurned(mechLegs, poses))
			end
			assert(turned <= MOST_TURN, `{found} and back: a leg turned {turned} degrees in a frame`)
		end
	end
end

-- A pilot who looks left and right quickly turns the mech back and forth. In Studio, the legs of a spider mech snapped to
-- another pose then, a thigh by 46 degrees in a frame. The feet on the ground stay where they are. Two studs, a fiftieth of
-- a mech's height, is Claude's choice.
for _, job in { "SpiderLeg", "QuadLeg" } do
	for _, gap in { 10, 20 } do
		for _, every in { 0.35, 0.6, 1.2 } do
			-- How far apart the two ways are that the pilot looks, in radians.
			for _, apart in { 0.7, 3 } do
				local mech, body, mechLegs = mechWith(3, table.create(6, 0))
				local size, tip = Parts.list["Junk" .. job].size, at(LegSkin.SHAPES[job].tip)
				mech.GetAttribute = function(_, child: string)
					return if child == "Height" then size[2] / 2 else nil
				end
				for index, block in mechLegs do
					local isRight = index % 2 == 1
					block.Name = "Junk" .. job
					block.Size = Vector3.new(size[1], size[2], size[3])
					block.offset = CFrame.new(if isRight then 25 else -25, 0, (math.ceil(index / 2) - 2) * gap)
						* CFrame.Angles(0, if isRight then 0 else math.pi, 0)
				end
				run(mech, body, mechLegs, 0.5, Vector3.zero, 0)
				local poses: { [number]: { any } }, spots: { [number]: any } = {}, {}
				local facing, most, slid = 0, 0, 0
				for frame = 1, 360 do
					local goal = if frame * FRAME // every % 2 == 0 then apart / 2 else -apart / 2
					-- A mech turns at most this fast, and faster the further it has to go, as in the game.
					local turn = math.clamp((goal - facing) * 15, -2, 2)
					facing += turn * FRAME
					run(mech, body, mechLegs, FRAME, Vector3.zero, turn)
					most = math.max(most, mostTurned(mechLegs, poses))
					for index, block in mechLegs do
						local _, _, foot = frames(block)
						local spot = block.CFrame * (foot * tip)
						local isDown = spot.Y - (body.CFrame.Position.Y - size[2] / 2) < 0.02
						if isDown and spots[index] then
							slid = math.max(slid, (spot - spots[index]).Magnitude)
						end
						spots[index] = if isDown then spot else nil
					end
				end
				local found = `{job}s {gap} studs apart, looking {apart} radians to the other side every {every} s`
				assert(most <= MOST_TURN, `{found}: a leg turned {most} degrees in a frame`)
				assert(slid < 2, `{found}: a standing foot slid {slid} studs in a frame`)
			end
		end
	end
end

-- Four-legged legs move like Mech Revolution's, as traced from video, only slower. The numbers are from docs/DESIGN.md.
grounded = true
do
	local crawler, body, crawlLegs, shape, tall = bentWith("QuadLeg")
	local length, tip, hip = crawlLegs[1].Size.Y, at(shape.tip), at(shape.hip)
	-- Far enough apart for full steps.
	for index, block in crawlLegs do
		block.offset = CFrame.new(0, 0, if index <= 2 then -10 else 10) * block.offset
	end
	local highest, furthest, stood, frame = 0, 0, 0, 0
	local up: { boolean } = {}
	-- How far each foot was from its hip when it last landed and lifted, and the frame it landed in.
	local landed: { [number]: number }, lifted: { [number]: number }, when: { [number]: number } = {}, {}, {}
	local function look()
		local down = 0
		frame += 1
		for index, block in crawlLegs do
			local _, _, foot = frames(block)
			local spot = body.CFrame:PointToObjectSpace(block.CFrame * (foot * tip))
			local lift = spot.Y + tall
			highest = math.max(highest, lift)
			local reach = ((foot * tip - hip) * Vector3.new(1, 0, 1)).Magnitude
			furthest = math.max(furthest, reach)
			local isUp = lift > 0.02
			if up[index] ~= nil and up[index] ~= isUp then
				if isUp then
					lifted[index] = reach
				else
					landed[index], when[index] = reach, frame
				end
			end
			up[index] = isUp
			down += if isUp then 0 else 1
		end
		stood += down
		assert(down >= 1, "A four-legged mech had every foot in the air")
	end
	run(crawler, body, crawlLegs, 2, Vector3.new(0, 0, -50), 0)
	table.clear(stomps)
	local rolled = 0
	run(crawler, body, crawlLegs, 5, Vector3.new(0, 0, -50), 0, function()
		look()
		rolled = math.max(rolled, math.abs(math.deg(math.asin(body.bounce.Transform.RightVector.Y))))
	end)
	-- Only the lean of each step, 2 degrees.
	assert(rolled < 2.5, `The body rolled {rolled} degrees`)
	local high = highest / (hip.Y - tip.Y)
	assert(math.abs(high - 0.97) < 0.05, `A four-legged foot lifted {high} times as high as its hip`)
	-- Justin found that legs that stretch out straight shoot out too far.
	local far = furthest / (hip.Y - tip.Y)
	assert(far > 1.48 and far < 1.68, `A four-legged foot went {far} times as far out as its hip is high`)
	assert(math.abs(stood / frame / 4 - 0.57) < 0.03, `A foot stood for {stood / frame / 4} of the time`)
	-- Theirs takes 0.57 seconds, which was too quick for Justin.
	local cycle = 5 * 4 / #stomps
	assert(cycle > 0.75, `A full cycle took {cycle} seconds`)
	for index = 1, 4 do
		local change = landed[index] - lifted[index]
		if index <= 2 then
			assert(change > 5, `A front leg should lift folded and land stretched, but got {change} studs longer`)
		else
			assert(change < -5, `A back leg should lift stretched and land folded, but got {change} studs longer`)
		end
	end
	-- Legs 1 and 4 step together, and so do 2 and 3.
	for front, back in { 4, 3 } do
		local behind = (when[back] - when[front]) * FRAME / cycle % 1
		assert(math.abs(behind - 0.18) < 0.04, `A back foot landed {behind} of a cycle after its front one`)
	end

	-- When it stops, no foot slides home. Each lifts and steps there.
	local before: { [number]: any } = {}
	run(crawler, body, crawlLegs, 1, Vector3.zero, 0, function()
		look()
		for index, block in crawlLegs do
			local _, _, foot = frames(block)
			local spot = block.CFrame * (foot * tip)
			local flat = Vector3.new(spot.X, 0, spot.Z)
			if not up[index] and before[index] then
				assert((flat - before[index]).Magnitude < 0.2, "A foot slid along the ground after a stop")
			end
			before[index] = if up[index] then nil else flat
		end
	end)
	run(crawler, body, crawlLegs, 1, Vector3.zero, 0)
	for _, block in crawlLegs do
		assert(block.joints.SkinJoint.C0.Position.Magnitude < 1e-3, "A stopped leg should rest as it was made")
	end

	-- In a jump the legs spread instead of tucking up.
	grounded = false
	run(crawler, body, crawlLegs, 1, Vector3.new(0, -60, 0), 0)
	for _, block in crawlLegs do
		local _, _, foot = frames(block)
		local out = (foot * tip - tip).X / length
		assert(math.abs(out - 0.12) < 0.02, `A leg spread {out} of its length in the air`)
	end
	grounded = true
	table.clear(stomps)
	run(crawler, body, crawlLegs, 2, Vector3.zero, 0)
	assert(#stomps == 8, "Four feet should land and then each step back to where they rest")
end

-- A mech whose speed goes up and down never drags a foot that stands: around the speed where its feet step home (25), when
-- it speeds up again in the middle of that, and when its pilot taps the key, with 120 studs a second gained per second and
-- 160 lost.
for _, job in { "QuadLeg", "SpiderLeg", "ArchSpiderLeg" } do
	-- Two speeds and for how many frames each lasts.
	for name, way in
		{
			["at 24 and 26 studs a second"] = { 26, 1, 24, 1 },
			["at 24 and 26 studs a second, six frames each"] = { 26, 6, 24, 6 },
			["at 20 and 28 studs a second"] = { 28, 5, 20, 5 },
			["when it speeds up in its first step home"] = { 50, 90, 10, 7 },
			["when it speeds up in its second step home"] = { 50, 90, 10, 21 },
			["when it speeds up and slows down again and again"] = { 50, 12, 10, 9, true },
			["when its pilot taps the key"] = { 50, 24, 0, 24, true },
			["when its pilot holds the key now and then"] = { 50, 70, 0, 35, true },
		} :: { [string]: { any } }
	do
		local mech, body, mechLegs = (if job == "QuadLeg" then bentWith else spiderWith)(job)
		local tall = if job == "QuadLeg" then 21.5 else 20
		local tip = at(LegSkin.SHAPES[job].tip)
		local before: { [number]: any } = {}
		local worst, furthest, steps = 0, 0, 0
		local function look()
			for index, block in mechLegs do
				local _, _, foot = frames(block)
				local spot = block.CFrame * (foot * tip)
				local isDown = spot.Y - (body.CFrame.Position.Y - tall) < 0.02
				if isDown and before[index] then
					worst = math.max(worst, (spot - before[index]).Magnitude)
				end
				steps += if before[index] and not isDown then 1 else 0
				before[index] = if isDown then spot else nil
				furthest = math.max(furthest, ((foot * tip - tip) * Vector3.new(1, 0, 1)).Magnitude)
			end
		end
		local speed = 0
		if not way[5] then
			run(mech, body, mechLegs, 2, Vector3.new(0, 0, -50), 0)
		end
		for _ = 1, math.ceil(300 / (way[2] + way[4])) do
			for frame = 1, way[2] + way[4] do
				local goal = if frame <= way[2] then way[1] else way[3]
				speed += if way[5] then math.clamp(goal - speed, -160 * FRAME, 120 * FRAME) else goal - speed
				run(mech, body, mechLegs, FRAME, Vector3.new(0, 0, -speed), 0, look)
			end
		end
		assert(worst < 1, `A {job} foot on the ground jumped {worst} studs {name}`)
		assert(furthest < 40, `A {job} foot was left {furthest} studs behind {name}`)
		assert(steps >= #mechLegs, `A {job} took only {steps} steps {name}`)
	end
end

-- On uneven ground every foot stands on the ground under it and lies flat on it, and no leg comes apart. The mech itself
-- rides level over the highest ground its feet cover, as MechDrive does.
local function slopeOf(rise: number, aside: number)
	local normal = Vector3.new(-aside, 1, rise).Unit
	local function height(x: number, z: number): number
		return x * aside - z * rise
	end
	return height, normal
end
for name, ground in
	{
		["over flat ground"] = { 0, 0, -60 },
		["on flat ground, standing"] = { 0, 0, 0 },
		uphill = { math.tan(math.rad(20)), 0, -60 },
		downhill = { -math.tan(math.rad(20)), 0, -60 },
		across = { 0, math.tan(math.rad(15)), -60 },
		["uphill, standing"] = { math.tan(math.rad(20)), 0, 0 },
		["across, standing"] = { 0, math.tan(math.rad(15)), 0 },
	}
do
	local height, normal = slopeOf(ground[1], ground[2])
	hill = function(from, _way)
		return { Position = Vector3.new(from.X, height(from.X, from.Z), from.Z), Normal = normal }
	end
	local climber, body, climbLegs = mechWith(3)
	local stood: { [number]: any } = {}
	local worst, tilted, count, gap, frame = 0, 0, 0, 0, 0
	-- The box under its feet reaches 6 studs past them.
	local function ride()
		local high = -math.huge
		for _, x in { -20, 20 } do
			for _, z in { -14, 14 } do
				high = math.max(high, height(x, body.Position.Z + z))
			end
		end
		body.CFrame = CFrame.new(0, high + CLEARANCE + HEIGHT, body.Position.Z)
		body.Position = body.CFrame.Position
	end
	ride()
	local function look()
		frame += 1
		if frame < 90 then
			return
		end
		for index, block in climbLegs do
			local thigh, shin, foot = frames(block)
			local carried = block.offset:Inverse() * (body.bounce.Transform * (block.offset * Vector3.new(0, HALF, 0)))
			gap = math.max(gap, (thigh * Vector3.new(0, HALF, 0) - carried).Magnitude)
			gap = math.max(gap, (thigh * PLAIN_KNEE - shin * PLAIN_KNEE).Magnitude)
			local sole = block.CFrame * (foot * Vector3.new(0, -HALF, 0))
			local over = sole.Y - height(sole.X, sole.Z)
			local flat = (block.CFrame * foot).UpVector:Dot(normal)
			-- A foot that stays where it is and lies flat carries the mech. One that swings moves 1 stud a frame or more.
			local last = stood[index]
			local moved = if last then ((sole - last) * Vector3.new(1, 0, 1)).Magnitude else math.huge
			if moved < 0.1 and flat > 0.9999 then
				count += 1
				worst = math.max(worst, math.abs(over))
				tilted = math.max(tilted, math.deg(math.acos(math.min(flat, 1))))
			end
			stood[index] = sole
		end
	end
	for _ = 1, 240 do
		body.CFrame = CFrame.new(0, body.Position.Y, body.Position.Z + ground[3] * FRAME)
		body.Position = body.CFrame.Position
		ride()
		body.AssemblyLinearVelocity = Vector3.new(0, 0, ground[3])
		for _, block in climbLegs do
			block.CFrame = body.CFrame * block.offset
		end
		animate(climber, body, FRAME)
		look()
	end
	assert(worst < 0.5, `A foot was {worst} studs off the ground {name}`)
	assert(tilted < 1, `A foot lay {tilted} degrees off the ground {name}`)
	-- Both feet stand still for about a third of each step.
	assert(count > 60, `The feet only stood on the ground in {count} frames {name}`)
	assert(gap < 1.5, `A leg came {gap} studs apart {name}`)
end
-- Over rolling hills a mech always has a foot on the ground, also in a hard turn at full speed. The bumps are 6 studs
-- high and one leg stands lower than the other. This is the ground of the videos where both feet hung in the air.
local function bumps(x: number, z: number): number
	return 0.16 * x + 3 * math.sin(z / 21) * math.cos(x / 15) + 1.2 * math.sin(z / 11 - x / 9)
end
hill = function(from, _way)
	local x, z = from.X, from.Z
	local slope = Vector3.new(bumps(x - 1, z) - bumps(x + 1, z), 2, bumps(x, z - 1) - bumps(x, z + 1))
	-- Terrain is rough up close: one spot faces up to 20 degrees another way than the ground around it.
	local off = CFrame.Angles(math.rad(20) * math.sin(x * 1.7 + z), 0, math.rad(20) * math.sin(z * 1.3 - x))
	return { Position = Vector3.new(x, bumps(x, z), z), Normal = off * slope.Unit }
end
for name, turn in { ["straight ahead"] = 0, ["in a hard turn"] = 2 } do
	local hiker, body, hikeLegs = mechWith(3, { 25, -25 })
	local at, facing, high = Vector3.zero, 0, nil :: number?
	local highest, deepest = -math.huge, math.huge
	for frame = 1, 600 do
		facing += turn * FRAME
		local way = CFrame.Angles(0, facing, 0)
		local velocity = way * Vector3.new(0, 0, -60)
		at += velocity * FRAME
		-- It rides level over the highest ground under the box around its feet, and gets there as MechDrive's lift does.
		local top = -math.huge
		for x = -37, 37, 5 do
			for z = -14, 14, 4 do
				local spot = at + way * Vector3.new(x, 0, z)
				top = math.max(top, bumps(spot.X, spot.Z))
			end
		end
		local goal = top + CLEARANCE + HEIGHT
		local now = high or goal
		high = now + math.clamp((goal - now) * 15, -60, 60) * FRAME
		body.CFrame = CFrame.new(at.X, high :: number, at.Z) * way
		body.Position = body.CFrame.Position
		body.AssemblyLinearVelocity, body.AssemblyAngularVelocity = velocity, Vector3.new(0, turn, 0)
		for _, block in hikeLegs do
			block.CFrame = body.CFrame * block.offset
		end
		animate(hiker, body, FRAME)
		-- The lowest point of the lowest foot over the ground right under it.
		local least = math.huge
		for _, block in hikeLegs do
			local _, _, foot = frames(block)
			for _, x in { -WIDE, 0, WIDE } do
				for _, z in { -LONG, 0, LONG } do
					local point = block.CFrame * (foot * Vector3.new(x, -HALF, z))
					least = math.min(least, point.Y - bumps(point.X, point.Z))
				end
			end
		end
		if frame > 90 then
			highest, deepest = math.max(highest, least), math.min(deepest, least)
		end
	end
	-- A foot is 16 studs long, so 1 stud on uneven ground still looks planted.
	assert(highest < 1, `Both feet hung {highest} studs over the hills {name}`)
	-- A fiftieth of a mech's height still looks like weight on soft ground.
	assert(deepest > -2, `A foot sank {-deepest} studs into the hills {name}`)
end
-- Four legs far apart need more reach. Up or down a hill at an angle, one corner is highest and the two next to it, which
-- step together, both stand about 20 studs lower.
for name, ahead in { ["uphill at an angle"] = 0.5, ["downhill at an angle"] = -0.5 } do
	local function steep(x: number, z: number): number
		return 0.33 * x - ahead * z
	end
	hill = function(from, _way)
		return { Position = Vector3.new(from.X, steep(from.X, from.Z), from.Z), Normal = Vector3.yAxis }
	end
	local crawler, body, crawlLegs, shape, tall = bentWith("QuadLeg")
	local long = crawlLegs[1].Size.Z / 2
	local highest = -math.huge
	for frame = 1, 480 do
		local z = -50 * frame * FRAME
		local top = -math.huge
		for x = -50, 50, 5 do
			for aside = -29, 29, 4 do
				top = math.max(top, steep(x, z + aside))
			end
		end
		body.CFrame = CFrame.new(0, top + CLEARANCE + tall, z)
		body.Position = body.CFrame.Position
		body.AssemblyLinearVelocity = Vector3.new(0, 0, -50)
		for _, block in crawlLegs do
			block.CFrame = body.CFrame * block.offset
		end
		animate(crawler, body, FRAME)
		local least = math.huge
		for _, block in crawlLegs do
			local _, _, foot = frames(block)
			for _, z2 in { -long, 0, long } do
				local point = block.CFrame * (foot * (at(shape.tip) + Vector3.new(0, 0, z2)))
				least = math.min(least, point.Y - steep(point.X, point.Z))
			end
		end
		if frame > 90 then
			highest = math.max(highest, least)
		end
	end
	assert(highest < 1.5, `All four feet hung {highest} studs over the ground {name}`)
end
-- On a 20 degree hill the low feet of a mech on four legs stand up to 40 studs under the ground it rides over. They
-- still reach it, whichever side is downhill. Danny's agent saw two feet hang 38 studs over it in Studio.
for degrees = 0, 315, 45 do
	local down = Vector3.new(math.cos(math.rad(degrees)), 0, math.sin(math.rad(degrees))) * math.tan(math.rad(20))
	local normal = (Vector3.yAxis + down).Unit
	local function height(x: number, z: number): number
		return -(x * down.X + z * down.Z)
	end
	hill = function(from, _way)
		return { Position = Vector3.new(from.X, height(from.X, from.Z), from.Z), Normal = normal }
	end
	for pace, speed in { walking = 43, standing = 0 } do
		local crawler, body, crawlLegs, shape, tall = bentWith("QuadLeg")
		local stood: { [number]: any } = {}
		local highest, gap, count = 0, 0, 0
		for frame = 1, 300 do
			local z = -speed * frame * FRAME
			-- It rides over the highest ground under the box around its feet.
			local top = -math.huge
			for _, x in { -50, 50 } do
				for _, along in { -29, 29 } do
					top = math.max(top, height(x, z + along))
				end
			end
			body.CFrame = CFrame.new(0, top + CLEARANCE + tall, z)
			body.Position = body.CFrame.Position
			body.AssemblyLinearVelocity = Vector3.new(0, 0, -speed)
			for _, block in crawlLegs do
				block.CFrame = body.CFrame * block.offset
			end
			animate(crawler, body, FRAME)
			for index, block in crawlLegs do
				local thigh, shin, foot = frames(block)
				local tip = block.CFrame * (foot * at(shape.tip))
				local last = stood[index]
				stood[index] = tip
				if frame > 90 then
					gap = math.max(gap, (thigh * at(shape.knee) - shin * at(shape.knee)).Magnitude)
					-- A foot that stands doesn't move over the ground. One that swings goes further than this in a frame.
					if last and ((tip - last) * Vector3.new(1, 0, 1)).Magnitude < 0.1 then
						count += 1
						highest = math.max(highest, math.abs(tip.Y - height(tip.X, tip.Z)))
					end
				end
			end
		end
		assert(count > 200, `The feet only stood in {count} frames {pace}, downhill at {degrees} degrees`)
		assert(highest < 1, `A foot hung {highest} studs off the hill {pace}, downhill at {degrees} degrees`)
		assert(gap < 1.5, `A leg came {gap} studs apart {pace}, downhill at {degrees} degrees`)
	end
end
hill = nil

-- Skating legs glide without a stomp. The legs stay whole, the soles stay on the ground and the feet point where the
-- mech goes. The wheels roll.
skating = true
local skateWays = {
	ahead = { Vector3.new(0, 0, -250), 0 },
	backward = { Vector3.new(0, 0, 250), 0 },
	right = { Vector3.new(250, 0, 0), -60 },
	left = { Vector3.new(-250, 0, 0), 60 },
	["ahead and right"] = { Vector3.new(150, 0, -150), -45 },
	["backward and right"] = { Vector3.new(150, 0, 150), 45 },
}
for name, way in skateWays do
	local skater, body, skateLegs = mechWith(3)
	local rollers = {}
	for index, block in skateLegs do
		local hold: any = weld()
		hold.Part1 = { Size = Vector3.new(2, 8, 8) }
		hold.GetAttribute = function()
			return CFrame.identity
		end
		block.joints.Roller1 = {
			Value = hold,
			IsA = function()
				return true
			end,
		}
		rollers[index] = hold
	end
	run(skater, body, skateLegs, 1.5, way[1], 0)
	table.clear(stomps)
	local reach, rolled = 0, 0
	local before = rollers[1].C0
	run(skater, body, skateLegs, 3, way[1], 0, function()
		for _, block in skateLegs do
			local thigh, shin, foot = frames(block)
			local knee, ankle = PLAIN_KNEE, PLAIN_ANKLE
			local hip = block.offset:Inverse() * (body.bounce.Transform * (block.offset * Vector3.new(0, HALF, 0)))
			local hipGap = (thigh * Vector3.new(0, HALF, 0) - hip).Magnitude
			local gap = math.max(hipGap, (thigh * knee - shin * knee).Magnitude)
			assert(gap < 1.5, `A skating leg came {gap} studs apart {name}`)
			assert((shin * ankle - foot * ankle).Magnitude < 0.01, `A skating leg lost its foot {name}`)
			local sole = foot * Vector3.new(0, -HALF, 0)
			assert(math.abs(sole.Y + HALF) < 0.01, `A skate left the ground {name}`)
			reach = math.max(reach, math.abs(sole.X))
			local front = foot.LookVector
			local turned = math.deg(math.atan2(-front.X, -front.Z))
			assert(math.abs(turned - way[2]) < 3, `The feet turned {turned} degrees {name}`)
		end
		local top = before:ToObjectSpace(rollers[1].C0).UpVector
		rolled += if top.Z < 0 then 1 else -1
		before = rollers[1].C0
	end)
	assert(#stomps == 0, `A skating mech shouldn't stomp {name}`)
	assert(reach > 3 and rolled ~= 0, `The legs should push and the wheels roll {name}`)
	assert((rolled > 0) == not string.find(name, "backward"), `The wheels rolled the wrong way {name}`)
	-- It stands still on its wheels, and walks again after it switches back.
	run(skater, body, skateLegs, 2, Vector3.zero, 0)
	assert(math.abs(body.bounce.Transform.Position.Y + 3) < 0.01, "A skating mech should stay low")
	skating = false
	run(skater, body, skateLegs, 2, Vector3.zero, 0)
	for _, block in skateLegs do
		for joint, held in block.joints do
			local turned = if joint == "Roller1" then 0 else (held.C0.LookVector + Vector3.zAxis).Magnitude
			assert(turned < 1e-3, "A skating leg should stand straight on foot")
		end
	end
	run(skater, body, skateLegs, 2, Vector3.new(0, 0, -45), 0)
	assert(#stomps >= 2, "It should walk again")
	skating = true
end
skating = false
-- A mech that starts to skate in the middle of a step doesn't stomp, but one that lands from a jump still does.
for frames = 120, 150, 3 do
	local switcher, body, switchLegs = mechWith(3)
	run(switcher, body, switchLegs, frames * FRAME, Vector3.new(0, 0, -38), 0)
	skating = true
	table.clear(stomps)
	run(switcher, body, switchLegs, 1, Vector3.new(0, 0, -38), 0)
	assert(#stomps == 0, `It stomped while it started to skate after {frames} frames`)
	grounded = false
	run(switcher, body, switchLegs, 0.5, Vector3.new(0, -60, -38), 0)
	grounded = true
	body.CFrame = CFrame.new(0, HEIGHT + CLEARANCE, 0)
	run(switcher, body, switchLegs, 1, Vector3.new(0, 0, -38), 0)
	assert(#stomps >= 1, "Landing on skates from a jump should stomp")
	skating = false
end

-- A wheel turns around its own axle, whichever way it was put on, and only as far as the mech went across that axle.
-- `turned` is how far it was turned on its mount, in degrees. The last number is how far it rolls for each stud the
-- mech goes, where negative is toward the wheel's own back.
local wheelWays = {
	{ turned = 0, way = Vector3.new(0, 0, -30), rolls = 1 },
	{ turned = 0, way = Vector3.new(0, 0, 30), rolls = -1 },
	{ turned = 0, way = Vector3.new(30, 0, 0), rolls = 0 },
	{ turned = 180, way = Vector3.new(0, 0, -30), rolls = -1 },
	{ turned = 90, way = Vector3.new(0, 0, -30), rolls = 0 },
	{ turned = 90, way = Vector3.new(-30, 0, 0), rolls = 1 },
	{ turned = 270, way = Vector3.new(30, 0, 0), rolls = 1 },
}
for _, case in wheelWays do
	local cart, body, wheels = mechWith(1, { 14 })
	local wheel = wheels[1]
	wheel.Name, wheel.Size = "JunkWheel", Vector3.new(10, 24, 24)
	wheel.offset = CFrame.new(14, 12 - HEIGHT, 0) * CFrame.Angles(0, math.rad(case.turned), 0)
	-- 3 studs, which is a quarter of a radian on a wheel this big.
	run(cart, body, wheels, 0.1, case.way, 0)
	local rolled = wheel.joints.SkinJoint.C0
	assert((rolled.RightVector - Vector3.xAxis).Magnitude < 1e-3, "A wheel left its axle")
	local angle = math.atan2(-rolled.UpVector.Z, rolled.UpVector.Y)
	assert(math.abs(angle - case.rolls * 0.25) < 1e-3, `A wheel turned {case.turned} degrees rolled {angle} radians`)
end
-- Another player's wheels and skates roll as far as their mech moves on this screen, also while it speeds up and turns
-- from forward to sideways. `turned` is how far a wheel was turned on its mount, in degrees.
pilot, jumps = "2", { 1 }
local function apart(a: number, b: number): number
	local gap = (a - b) % (2 * math.pi)
	return math.min(gap, 2 * math.pi - gap)
end
local function rolledBy(joint: any): number
	local up = joint.C0.UpVector
	return math.atan2(-up.Z, up.Y)
end
for _, turned in { 0, 90 } do
	local cart, body, wheels = mechWith(1, { 14 })
	wheels[1].Name, wheels[1].Size = "JunkWheel", Vector3.new(10, 24, 24)
	wheels[1].offset = CFrame.new(14, 12 - HEIGHT, 0) * CFrame.Angles(0, math.rad(turned), 0)
	run(cart, body, wheels, FRAME, Vector3.zero, 0)
	for frame = 1, 72 do
		local aside = math.clamp((frame - 48) / 24, 0, 1)
		local speed = math.min(6.25 * frame, 150)
		run(cart, body, wheels, FRAME, Vector3.new(-speed * aside, 0, -speed * (1 - aside)), 0)
		local gone = if turned == 0 then -body.Position.Z else -body.Position.X
		local off = apart(rolledBy(wheels[1].joints.SkinJoint), gone / 12)
		assert(off < 0.02, `A wheel turned {turned} degrees is {off} radians off after {frame} frames`)
	end
end
skating = true
for _, who in { "1", "2" } do
	pilot = who
	local skater, body, skateLegs = mechWith(3)
	local holds = {}
	for index, block in skateLegs do
		local hold: any = weld()
		hold.Part1 = { Size = Vector3.new(2, 8, 8) }
		hold.GetAttribute = function()
			return CFrame.identity
		end
		block.joints.Roller1 = {
			Value = hold,
			IsA = function()
				return true
			end,
		}
		holds[index] = hold
	end
	-- The wheels start to follow once the mech skates.
	run(skater, body, skateLegs, 2, Vector3.zero, 0)
	local from = body.Position.Z
	-- It speeds up, brakes and goes straight on into reverse.
	for frame = 1, 90 do
		local speed = if frame <= 36 then math.min(6.25 * frame, 150) else math.max(150 - 6.25 * (frame - 36), -150)
		if math.abs(speed) < 1 then
			continue
		end
		run(skater, body, skateLegs, FRAME, Vector3.new(0, 0, -speed), 0)
		local off = apart(rolledBy(holds[1]), (from - body.Position.Z) / 4)
		assert(off < 0.02, `The skates of player {who} are {off} radians off after {frame} frames`)
	end
	-- The place and the speed of another player's mech arrive apart, so it can step back while it reads as going ahead.
	if who == "2" then
		jumps = { -0.5 }
		for _ = 1, 10 do
			run(skater, body, skateLegs, FRAME, Vector3.new(0, 0, -150), 0)
			local off = apart(rolledBy(holds[1]), (from - body.Position.Z) / 4)
			assert(off < 0.02, `The skates roll against the way they go, {off} radians off`)
		end
		jumps = { 1 }
	end
end
skating = false
pilot = "1"

local function near(value: number, goal: number, within: number): boolean
	return math.abs(value - goal) <= within
end

-- A mech without legs rides on its wheels, tracks or rotors. `name` is its movement part.
local function riderWith(name: string, heft: number?)
	local rider, base = mechWith(3, {}, heft)
	local blocks = {}
	for _ = 1, 2 do
		table.insert(blocks, {
			Name = name,
			offset = CFrame.identity,
			IsA = function(_, class: string)
				return class == "BasePart"
			end,
			FindFirstChild = function()
				return nil
			end,
		})
	end
	rider.GetChildren = function()
		return blocks
	end
	rider.PrimaryPart = base
	return rider, base, blocks
end
local function tilt(base): (number, number)
	local up = base.bounce.Transform.UpVector
	return math.deg(math.asin(up.X)), math.deg(math.asin(up.Z))
end

-- Tracks tip the body back on a start, like legs do, and it comes to rest.
local tank, tankRoot, treads = riderWith("JunkTrack")
run(tank, tankRoot, treads, 0.5, Vector3.zero, 0)
local tankBack = 0
for frame = 1, 24 do
	run(tank, tankRoot, treads, FRAME, Vector3.new(0, 0, -150 * frame / 24), 0, function()
		tankBack = math.max(tankBack, select(2, tilt(tankRoot)))
	end)
end
assert(tankBack > 2 and tankBack < 8 + 1e-4, `A tank's body tipped {tankBack} degrees back on a start`)
run(tank, tankRoot, treads, 3, Vector3.zero, 0)
assert(tankRoot.bounce.Transform == CFrame.identity, "A tank's body should come to rest")

-- A heavy hit from the left rocks it to the right by about 2.5 degrees, and it comes to rest again.
Walk.rock(tank, tankRoot.CFrame.RightVector, 300, math.rad(2.5))
local rocked = 0
run(tank, tankRoot, treads, 0.5, Vector3.zero, 0, function()
	rocked = math.max(rocked, (tilt(tankRoot)))
end)
assert(rocked > 2 and rocked < 3, `A heavy hit rocked a tank {rocked} degrees`)
run(tank, tankRoot, treads, 3, Vector3.zero, 0)
assert(tankRoot.bounce.Transform == CFrame.identity, "A tank's body should come to rest after a hit")

-- A tank that lands drops its body.
grounded = false
run(tank, tankRoot, treads, 0.5, Vector3.new(0, -90, 0), 0)
grounded = true
local slammed = 0
run(tank, tankRoot, treads, 0.5, Vector3.zero, 0, function()
	slammed = math.max(slammed, -tankRoot.bounce.Transform.Position.Y)
end)
assert(slammed > 1, `A tank that landed dropped {slammed} studs`)

-- A mech on rotors bobs about 0.8 studs up and down while it stands still, and never comes to rest.
local floater, floatRoot, pads = riderWith("JunkRotor")
local highest, lowest = -math.huge, math.huge
run(floater, floatRoot, pads, 6, Vector3.zero, 0, function()
	local y = floatRoot.bounce.Transform.Position.Y
	highest, lowest = math.max(highest, y), math.min(lowest, y)
end)
assert(near(highest, 0.8, 0.15) and near(lowest, -0.8, 0.15), `A hover mech bobbed from {lowest} to {highest} studs`)
-- Turning left at speed banks it to the left.
local banked = 0
run(floater, floatRoot, pads, 2, Vector3.new(0, 0, -150), 1, function()
	banked = math.min(banked, (tilt(floatRoot)))
end)
assert(banked < -3 and banked > -7, `A hover mech banked {banked} degrees into a left turn`)
-- With tracks in the mix it stands on the ground and doesn't bob.
pads[2].Name = "JunkTrack"
run(floater, floatRoot, pads, 4, Vector3.zero, 0)
assert(floatRoot.bounce.Transform == CFrame.identity, "A mech with tracks too shouldn't hover")

-- Wheels and tracks stand on the ground, although the blocks of the mech ride 1 stud over the highest ground under it.
-- `name` is the part, and `long` and `tall` its size next to a width of 10.
-- The body part over each is shorter than a track, as on the bots' tank.
local BODY_LONG = 20
-- `back` is how far the body part sits behind the middle of its wheel or track.
local function carWith(name: string, long: number, tall: number, back: number?)
	local car, base = mechWith(3, {})
	local blocks = {}
	for _, spot in { { -20, -25 }, { 20, -25 }, { -20, 25 }, { 20, 25 } } do
		local drop, axle: any = weld(), {}
		local held: { [string]: any } = {}
		axle.IsA = function(_, class: string)
			return class == "BasePart"
		end
		axle.FindFirstChild = function(_, child: string)
			return if child == "Drop" then drop else nil
		end
		local body = {
			Name = "JunkFrame",
			Size = Vector3.new(20, 20, BODY_LONG),
			IsA = axle.IsA,
			FindFirstChild = function() end,
		}
		setmetatable(body, {
			__index = function(_, key: string)
				return if key == "CFrame"
					then base.CFrame * base.bounce.Transform * CFrame.new(
						spot[1],
						tall + 10 - HEIGHT,
						spot[2] + (back or 0)
					)
					else nil
			end,
		})
		table.insert(blocks, {
			Parent = {
				GetChildren = function()
					return { body }
				end,
			},
			Name = name,
			Size = Vector3.new(10, tall, long),
			offset = CFrame.new(spot[1], tall / 2 - HEIGHT, spot[2]),
			drop = drop,
			IsA = axle.IsA,
			FindFirstChild = function(_, child: string)
				return if child == "Axle" then axle else held[child]
			end,
			children = held,
		})
	end
	car.GetChildren = function()
		return blocks
	end
	return car, base, blocks
end
-- Each wheel or track hangs on struts from the body to its axle, and no gap opens in them.
local function checkStruts(what: string, block, isWheel: boolean)
	local model, half = block.CFrame * block.drop.C0, block.Size / 2
	for index = 1, if isWheel then 1 else 2 do
		local sleeve, piston = block.children[`Sleeve{index}`], block.children[`Piston{index}`]
		assert(sleeve and piston, `{what} hangs loose under the body`)
		local one, two = block.CFrame * sleeve.children.Hold.C0, block.CFrame * piston.children.Hold.C0
		local down = one.RightVector * (if one.RightVector.Y < 0 then 1 else -1)
		local top, mouth = one.Position - down * sleeve.Size.X / 2, one.Position + down * sleeve.Size.X / 2
		local upper, lower = two.Position - down * piston.Size.X / 2, two.Position + down * piston.Size.X / 2
		local mount, hub = block.CFrame:PointToObjectSpace(top), model:PointToObjectSpace(lower)
		-- All of the round piece that holds it, or it sticks out of the front of the body (Studio, 2026-12-22).
		local far = math.abs(mount.Z) + block.children[`Yoke{index}`].Size.Y / 2
		assert(far < BODY_LONG / 2, `{what} has a strut whose top reaches {far} studs along, past the body`)
		assert(near(hub.Y, 0, 0.01), `{what} has a strut that ends {hub.Y} from the axle`)
		local stage = block.children[`Stage{index}`]
		local middle = (block.CFrame * stage.children.Hold.C0).Position
		local first, last = middle - down * stage.Size.X / 2, middle + down * stage.Size.X / 2
		assert((mouth - first):Dot(down) > -0.01, `{what} has a stage that came out of its sleeve`)
		assert((last - upper):Dot(down) > -0.01, `{what} has a piston that came out of its stage`)
		assert(math.abs(mount.X) > half.X, `{what} has a strut through it`)
		assert(mount.X * block.offset.Position.X < 0, `{what} has a strut on the outer side`)
	end
end
-- The struts start at the underside of the body part over a wheel or track, where a player sees it: the body comes down with its
-- wheels. What is as high as that part stays inside it. Struts that leaned to the front of a track came out of the front of a
-- shorter body, and later ones that started higher did on rough ground (Studio, 2026-12-22).
local function checkInside(what: string, base, block, isWheel: boolean, back: number)
	local over = block.offset.Position + Vector3.new(0, block.Size.Y / 2 + 10, back)
	local body = base.CFrame * base.bounce.Transform * CFrame.new(over)
	for index = 1, if isWheel then 1 else 2 do
		local yoke = block.children[`Yoke{index}`]
		local start = body:PointToObjectSpace(block.CFrame * yoke.children.Hold.C0.Position).Y + 10
		assert(start > -yoke.Size.Y / 2, `{what} has a strut that starts {-start} studs under the body`)
		for _, name in { "Sleeve", "Collar", "Stage", "Piston" } do
			local round = block.children[`{name}{index}`]
			for x = -10, 10 do
				for side = -1, 1, 2 do
					local spot = round.children.Hold.C0 * Vector3.new(x / 20 * round.Size.X, 0, 0)
					local edge = block.CFrame * (spot + Vector3.new(0, 0, side * round.Size.Y / 2))
					local at = body:PointToObjectSpace(edge)
					local out = math.abs(at.Z) - BODY_LONG / 2
					assert(at.Y < -10 or out < 0, `{what} has a {name} that comes {out} studs out of the body`)
				end
			end
		end
	end
end
local grounds: { [string]: (x: number, z: number) -> number } = {
	["flat ground"] = function()
		return 0
	end,
	["a slope"] = function(_, z)
		return -0.1 * z
	end,
	["a side slope"] = function(x)
		return 0.1 * x
	end,
	["bumps"] = function(x, z)
		return 1.5 * math.sin(z / 20) * math.cos(x / 17)
	end,
}
local looks = 0
for name, height in grounds do
	hill = function(from, way)
		looks += 1
		local y = height(from.X, from.Z)
		return if from.Y >= y and from.Y + way.Y <= y
			then { Position = Vector3.new(from.X, y, from.Z), Normal = Vector3.yAxis }
			else nil
	end
	for _, kind in { { "JunkWheel", 24, 24 }, { "JunkTrack", 48, 20 } } do
		local isWheel = kind[1] == "JunkWheel"
		local car, base, blocks = carWith(kind[1] :: string, kind[2] :: number, kind[3] :: number)
		local widest, deepest = 0, 0
		for frame = 1, 240 do
			-- It stands for a second, then speeds up to 150 studs a second.
			local speed = 150 * math.clamp((frame - 60) / 24, 0, 1)
			local at, top = base.Position, -math.huge
			for x = -31, 31 do
				for z = -31 - (kind[2] :: number) / 2, 31 + (kind[2] :: number) / 2 do
					top = math.max(top, height(at.X + x, at.Z - speed * FRAME + z))
				end
			end
			base.CFrame = CFrame.new(at.X, top + CLEARANCE + HEIGHT, at.Z)
			run(car, base, blocks, FRAME, Vector3.new(0, 0, -speed), 0)
			for _, block in if frame > 30 then blocks else {} do
				local model, half = block.CFrame * block.drop.C0, block.Size / 2
				checkStruts(`A {kind[1]} on {name}`, block, isWheel)
				checkInside(`A {kind[1]} on {name}`, base, block, isWheel, 0)
				local gap = math.huge
				for step = 0, 71 do
					local angle = step / 36 * math.pi
					local y, z = math.sin(angle), math.cos(angle)
					if not isWheel then
						local stretch = 1 / math.max(math.abs(y), math.abs(z))
						y, z = y * stretch, z * stretch
					end
					for x = -1, 1 do
						local rim = model * Vector3.new(x * half.X, y * half.Y, z * half.Z)
						gap = math.min(gap, rim.Y - height(rim.X, rim.Z))
					end
				end
				widest, deepest = math.max(widest, gap), math.max(deepest, -gap)
			end
		end
		local what = `A {kind[1]} on {name}`
		assert(widest < 0.25, `{what} hung {widest} studs over the ground`)
		-- A long track lies over the top of a bump.
		assert(deepest < 0.6, `{what} went {deepest} studs into the ground`)
		if name == "flat ground" then
			-- The body comes down with its wheels, and a mech that stands still stops looking for the ground.
			run(car, base, blocks, 3, Vector3.zero, 0)
			local body = base.bounce.Transform.Position
			assert(near(body.Y, -CLEARANCE, 0.01), `{what} left the body {body.Y} studs from where it should be`)
			looks = 0
			run(car, base, blocks, 1, Vector3.zero, 0)
			assert(looks == 0, `{what} looked for the ground {looks} times while it stood still`)
			-- In the air they go back up to the body.
			grounded = false
			run(car, base, blocks, 1, Vector3.new(0, -60, 0), 0)
			grounded = true
			assert(blocks[1].drop.C0.Position.Magnitude < 0.01, `{what} hung down in the air`)
		end
	end
end
-- A track that reaches far out in front of the body part over it, as on the test mech in Studio. It lies along a hill, `over`
-- studs above it.
for _, back in { -15, -5, 5, 15 } do
	for _, steep in { -15, 0, 15 } do
		for _, over in { CLEARANCE, 8, 14 } do
			hill = function(from, way)
				local y = -math.tan(math.rad(steep)) * from.Z
				return if from.Y >= y and from.Y + way.Y <= y
					then { Position = Vector3.new(from.X, y, from.Z), Normal = Vector3.yAxis }
					else nil
			end
			local car, base, blocks = carWith("JunkTrack", 48, 20, back)
			base.CFrame = CFrame.Angles(math.rad(steep), 0, 0) * CFrame.new(0, over + HEIGHT, 0)
			run(car, base, blocks, 3, Vector3.zero, 0)
			local what = `A JunkTrack {over} studs over a {steep} degree hill, with its body {back} studs back,`
			for _, block in blocks do
				checkInside(what, base, block, false, back)
				local yoke = block.children.Yoke1.children.Hold.C0.Position.Y
				local under = block.Size.Y / 2 + base.bounce.Transform.Position.Y
				assert(near(yoke, under, 1), `{what} has a strut that starts {yoke - under} studs up in the body`)
			end
		end
	end
end
-- A strut that is put up while the body is off its place, such as after a repair on the run, holds the same spot of the body as
-- one that was put up at rest.
hill = function(from, way)
	return if from.Y + way.Y <= 0 then { Position = Vector3.new(from.X, 0, from.Z), Normal = Vector3.yAxis } else nil
end
for _, back in { -15, 15 } do
	for _, away in
		{ CFrame.new(0, 3.5, 0), CFrame.new(0, 2, 4), CFrame.new(0, 2, 0) * CFrame.Angles(math.rad(5), 0, 0) }
	do
		local car, base, blocks = carWith("JunkTrack", 48, 20, back)
		run(car, base, blocks, 1, Vector3.zero, 0)
		base.bounce.Transform = away
		for _, block in blocks do
			local rest = { block.children.Yoke1, block.children.Yoke2 }
			table.clear(block.children)
			local seat = block.offset:Inverse() * away * block.offset
			modules.Suspension.hold(block, block.drop.C0, 16, seat, block.offset.Position.X < 0, true)
			for index, yoke in rest do
				local spot = block.children[`Yoke{index}`].children.Hold:GetAttribute("Spot")
				local want = yoke.children.Hold:GetAttribute("Spot")
				assert(near(spot, want, 0.01), `A strut under a moving body stands at {spot} instead of {want}`)
			end
		end
	end
end
-- On a mech that leans, and on one that has no ground under it from the start.
for _, kind in { { "JunkWheel", 24, 24 }, { "JunkTrack", 48, 20 } } do
	for _, lean in { -24, 0, 24 } do
		for _, up in { 0, 15, 100 } do
			hill = function(from, way)
				return if from.Y + way.Y <= 0
					then { Position = Vector3.new(from.X, 0, from.Z), Normal = Vector3.yAxis }
					else nil
			end
			local car, base, blocks = carWith(kind[1] :: string, kind[2] :: number, kind[3] :: number)
			base.CFrame = CFrame.new(0, HEIGHT + up, 0) * CFrame.Angles(0, 0, math.rad(lean))
			run(car, base, blocks, 1, Vector3.zero, 0)
			for _, block in blocks do
				checkStruts(`A {kind[1]} {up} studs up, leaning {lean} degrees,`, block, kind[1] == "JunkWheel")
				checkInside(
					`A {kind[1]} {up} studs up, leaning {lean} degrees,`,
					base,
					block,
					kind[1] == "JunkWheel",
					0
				)
			end
		end
	end
end
-- A mech that lies along a hill has its tracks along it too. In Studio, on 2026-12-22, they tipped once with the body and
-- once more by themselves, so one end pointed into the air.
local STEEP = 0.25
hill = function(from, way)
	local y = -STEEP * from.Z
	return if from.Y >= y and from.Y + way.Y <= y
		then { Position = Vector3.new(from.X, y, from.Z), Normal = Vector3.yAxis }
		else nil
end
local climber, climberRoot, climberTracks = carWith("JunkTrack", 48, 20)
climberRoot.CFrame = CFrame.Angles(math.atan(STEEP), 0, 0) * CFrame.new(0, HEIGHT + 5, 0)
run(climber, climberRoot, climberTracks, 1, Vector3.zero, 0)
for _, block in climberTracks do
	local model = block.CFrame * block.drop.C0
	for _, z in { -24, 24 } do
		local edge = model * Vector3.new(0, -10, z)
		local gap = edge.Y + STEEP * edge.Z
		assert(math.abs(gap) < 0.25, `An end of a track on a hill is {gap} studs from the ground`)
	end
end
-- A wheel over a hole that is too deep for it hangs down as far as it goes, and doesn't snap back up to the body.
hill = function(from, way)
	local y = if from.X > 0 and from.Z > 0 then -60 else 0
	return if from.Y >= y and from.Y + way.Y <= y
		then { Position = Vector3.new(from.X, y, from.Z), Normal = Vector3.yAxis }
		else nil
end
local hanger, hangerRoot, hangerWheels = carWith("JunkWheel", 24, 24)
hangerRoot.CFrame = CFrame.new(0, HEIGHT + CLEARANCE, 0)
run(hanger, hangerRoot, hangerWheels, 1, Vector3.zero, 0)
for _, block in hangerWheels do
	local isOverHole = block.offset.Position.X > 0 and block.offset.Position.Z > 0
	local low = -block.drop.C0.Position.Y
	assert(near(low, if isOverHole then 0.8 * 24 else CLEARANCE, 0.01), `A wheel went {low} studs down`)
end
hill = nil

-- Marked road wheels of a track roll with the ground under that track: forward when the mech drives ahead, and the
-- other way on each side when it turns on the spot. Marked fans of a rotor keep spinning.
local function spinner(diameter: number, width: number)
	local hold = {
		C0 = CFrame.identity,
		-- A pair of wheels on one axle is wider than it is high, and says how high.
		Part1 = {
			Size = Vector3.new(width, diameter, diameter),
			GetAttribute = function(_, name: string)
				return if name == "RollerDiameter" and width > diameter then diameter else nil
			end,
		},
		attributes = { Rest = CFrame.identity },
		IsA = function(_, class: string)
			return class == "Weld"
		end,
		GetAttribute = function(self, name: string)
			return self.attributes[name]
		end,
	}
	return hold, {
		Value = hold,
		IsA = function(_, class: string)
			return class == "ObjectValue"
		end,
	}
end
local function spinningRider(name: string, mark: string)
	local rider, base, blocks = riderWith(name)
	local holds = {}
	for side, block in blocks do
		local hold, link = spinner(10, if side == 1 then 4 else 25)
		holds[side] = hold
		block.offset = CFrame.new(if side == 1 then -20 else 20, 0, 0)
		block.FindFirstChild = function(_, child: string)
			return if child == `{mark}1` then link else nil
		end
	end
	return rider, base, blocks, holds
end
-- How far a wheel turned forward, in radians: its top going ahead.
local function rolled(hold): number
	local look = hold.C0.LookVector
	return math.atan2(-look.Y, -look.Z)
end
-- How far a wheel turned from `from`, between half a turn back and half a turn forward.
local function turnedFrom(hold, from: number): number
	return (rolled(hold) - from + math.pi) % (2 * math.pi) - math.pi
end
local roller, rollerRoot, rollerTracks, wheels = spinningRider("JunkTrack", "Roller")
-- At a steady 20 studs a second, a wheel 10 studs across turns once every 31.4 studs, so a quarter of that is a
-- quarter turn forward.
run(roller, rollerRoot, rollerTracks, 2, Vector3.new(0, 0, -20), 0)
local starts = { rolled(wheels[1]), rolled(wheels[2]) }
local quarter = 10 * math.pi / 4
run(roller, rollerRoot, rollerTracks, quarter / 20, Vector3.new(0, 0, -20), 0)
for side = 1, 2 do
	local turned = turnedFrom(wheels[side], starts[side])
	assert(near(turned, math.pi / 2, 0.1), `Track {side} rolled {turned} radians`)
end
-- On the spot, turning left, the left track rolls back and the right one forward.
run(roller, rollerRoot, rollerTracks, 2, Vector3.zero, 0)
starts = { rolled(wheels[1]), rolled(wheels[2]) }
run(roller, rollerRoot, rollerTracks, 0.2, Vector3.zero, 1)
assert(turnedFrom(wheels[1], starts[1]) < -0.05, "The left track should roll back while turning left on the spot")
assert(turnedFrom(wheels[2], starts[2]) > 0.05, "The right track should roll forward while turning left on the spot")
-- The belt goes with the wheels: ahead when the mech drives ahead, back when it backs up, and the other way on each side when it
-- turns on the spot. Its links are 4 studs apart, so it looks the same again after 4 studs of ground.
local belted, beltRoot, beltTracks = spinningRider("JunkTrack", "Roller")
local links = {}
for side, block in beltTracks do
	local find = block.FindFirstChild
	local straight, bend = spinner(4, 4), spinner(4, 4)
	links[side] = { straight, bend }
	for index, hold in links[side] do
		local own = { BeltPitch = 4, BeltSlide = if index == 1 then 4 else 0, BeltTurn = if index == 1 then 0 else 0.4 }
		hold.Part1.GetAttribute = function(_, name: string)
			return own[name]
		end
	end
	block.FindFirstChild = function(self, child: string): any
		local index = tonumber(string.match(child, "^Belt(%d)$"))
		if not index then
			return find(self, child)
		end
		local hold = links[side][index]
		return hold
			and {
				Value = hold,
				IsA = function(_, class: string)
					return class == "ObjectValue"
				end,
			}
	end
end
-- How many studs the straight piece went ahead of where it was, from half a link back to half a link ahead.
local function ran(side: number, from: number): number
	return (-links[side][1].C0.Position.Z - from + 2) % 4 - 2
end
for _, case in { { speed = -20, turn = 0, want = { 1, 1 } }, { speed = 20, turn = 0, want = { -1, -1 } } } do
	run(belted, beltRoot, beltTracks, 2, Vector3.new(0, 0, case.speed), case.turn)
	local from = { -links[1][1].C0.Position.Z, -links[2][1].C0.Position.Z }
	-- One stud of ground.
	run(belted, beltRoot, beltTracks, 1 / 20, Vector3.new(0, 0, case.speed), case.turn)
	for side = 1, 2 do
		assert(near(ran(side, from[side]), case.want[side], 0.1), `Belt {side} went {ran(side, from[side])} studs`)
		-- The bend turns by the same share of a link as the straight piece goes.
		local look = links[side][2].C0.LookVector
		local share = -links[side][1].C0.Position.Z / 4
		assert(near(math.atan2(-look.Y, -look.Z), share * 0.4, 0.001), "A bend should keep up with the straight piece")
	end
end
-- Another player's mech, or a bot, covers more or less ground on the screen than its speed says. The belt follows the ground it
-- covers, or it would slip.
pilot, jumps = "2", { 1.08 }
do
	local other, otherRoot, otherTracks, otherWheels = spinningRider("JunkTrack", "Roller")
	run(other, otherRoot, otherTracks, 2, Vector3.new(0, 0, -20), 0)
	local from, stood = rolled(otherWheels[1]), otherRoot.Position.Z
	run(other, otherRoot, otherTracks, 0.5, Vector3.new(0, 0, -20), 0)
	local covered = stood - otherRoot.Position.Z
	-- The wheel is 10 studs across.
	local studs = turnedFrom(otherWheels[1], from) % (2 * math.pi) * 5
	assert(near(studs, covered, 0.1), `The track rolled {studs} studs over {covered} studs of ground`)
end
pilot, jumps = "1", { 1 }
run(belted, beltRoot, beltTracks, 2, Vector3.zero, 0)
local before = { -links[1][1].C0.Position.Z, -links[2][1].C0.Position.Z }
run(belted, beltRoot, beltTracks, 0.05, Vector3.zero, 1)
assert(ran(1, before[1]) < -0.05, "The left belt should go back while turning left on the spot")
assert(ran(2, before[2]) > 0.05, "The right belt should go ahead while turning left on the spot")
local fanned, fanRoot, fanPads, fans = spinningRider("JunkRotor", "Fan")
run(fanned, fanRoot, fanPads, 0.1, Vector3.zero, 0)
local fanFrom = fans[1].C0.LookVector
run(fanned, fanRoot, fanPads, 0.1, Vector3.zero, 0)
assert(fans[1].C0.LookVector:Dot(fanFrom) < 0.95, "A rotor's blades should spin while the mech stands")
-- A drone floats all the time, so its rotor still turns after its mech has come to rest.
local flown, flownRoot, drones, rotors = spinningRider("JunkDrone", "Fan")
run(flown, flownRoot, drones, 5, Vector3.zero, 0)
local rotorFrom = rotors[1].C0.LookVector
run(flown, flownRoot, drones, 0.1, Vector3.zero, 0)
assert(rotors[1].C0.LookVector:Dot(rotorFrom) < 0.95, "A drone's rotor should spin while its mech rests")

-- Another player's mech goes down into a crouch, a third of its height in 0.3 seconds, and back up. Its place, its speed
-- and the crouch reach this screen separately, so here the speed never comes and the crouch comes late. The feet stay on
-- the ground (Danny's agent, HANDOFF D120).
hill = function(from, _way)
	return { Position = Vector3.new(from.X, CLEARANCE, from.Z), Normal = Vector3.yAxis }
end
pilot = "2"
for late = 0, 6 do
	local kneeler, body, kneelLegs = mechWith(3)
	local crouches = false
	kneeler.GetAttribute = function(_, name: string): any
		return if name == "Height" then HEIGHT elseif name == "Crouching" then crouches or nil else nil
	end
	run(kneeler, body, kneelLegs, 1, Vector3.zero, 0)
	local off = 0
	for frame = 1, 90 do
		local down = math.clamp(math.min(frame, 78 - frame) / 18, 0, 1)
		crouches = frame > late and frame <= 60 + late
		body.CFrame = CFrame.new(0, HEIGHT + CLEARANCE - 0.35 * HEIGHT * down, 0)
		run(kneeler, body, kneelLegs, FRAME, Vector3.zero, 0, function()
			for _, block in kneelLegs do
				local _, _, foot = frames(block)
				local sole = block.CFrame * (foot * Vector3.new(0, -HALF, 0))
				off = math.max(off, math.abs(sole.Y - CLEARANCE))
			end
		end)
	end
	assert(off < 0.1, `Feet were {off} studs off the ground when the crouch came {late} frames late`)
end

-- 32 mechs can walk in view, and looking for the ground under a whole mech is the most expensive thing they do. This player's own
-- looks once in each frame, and one that another player moves 20 times a second at most.
for name, most in { ["1"] = 60, ["2"] = 21 } do
	pilot = name
	local walker, body, walkerLegs = mechWith(3)
	run(walker, body, walkerLegs, 1, Vector3.new(0, 0, -60), 0)
	-- Its feet look together with it, at up to three spots each. The ground is a slope, and a foot stays on it in between.
	local rays, off = 0, 0
	hill = function(from)
		rays += 1
		return { Position = Vector3.new(from.X, CLEARANCE + from.X / 10, from.Z), Normal = Vector3.new(-1, 10, 0).Unit }
	end
	run(walker, body, walkerLegs, 1, Vector3.new(0, 0, -60), 0)
	checks, rays = 0, 0
	run(walker, body, walkerLegs, 1, Vector3.new(0, 0, -60), 0, function()
		for _, block in walkerLegs do
			local _, _, foot = frames(block)
			local sole = block.CFrame * (foot * Vector3.new(0, -HALF, 0))
			off = math.max(off, CLEARANCE + sole.X / 10 - sole.Y)
		end
	end)
	assert(rays <= most * 2 * 3, `The feet of player {name} looked for the ground {rays} times in a second`)
	assert(off < 1, `A foot of player {name} went {off} studs into the slope`)
	assert(
		checks >= 15 and checks <= most,
		`The mech of player {name} looked for the ground {checks} times in a second`
	)
end
pilot, hill = "1", nil

-- A mech that its thrusters carry leans into where it flies, by up to 6 degrees (Claude's choice in DESIGN.md), on
-- wheels and on legs alike.
for _, kind in { "wheels", "legs" } do
	local it, itsRoot, blocks
	if kind == "wheels" then
		it, itsRoot, blocks = riderWith("JunkWheel")
	else
		it, itsRoot, blocks = mechWith(3)
	end
	local lifting = false
	local attributes = it.GetAttribute
	it.GetAttribute = function(_, name: string): any
		return if name == "Lifting" then lifting or nil else attributes(it, name)
	end
	-- How far its top leans to the right and backward, in degrees, after flying that way for 3 seconds.
	local function lean(velocity): (number, number)
		run(it, itsRoot, blocks, 3, velocity, 0)
		return tilt(itsRoot)
	end
	grounded, lifting = false, true
	for _, speed in { 150, 350 } do
		for name, way in
			{
				ahead = Vector3.new(0, 0, -1),
				back = Vector3.new(0, 0, 1),
				right = Vector3.new(1, 0, 0),
				left = Vector3.new(-1, 0, 0),
				aslant = Vector3.new(1, 0, -1).Unit,
			}
		do
			local right, back = lean(way * speed)
			local into = right * way.X + back * way.Z
			local total = math.deg(math.acos(math.min(itsRoot.bounce.Transform.UpVector.Y, 1)))
			assert(into > 3 and total <= 6.01, `On {kind}, flying {name} at {speed} leaned it {right}, {back}`)
		end
	end
	local right, back = lean(Vector3.zero)
	assert(near(right, 0, 0.1) and near(back, 0, 0.1), `On {kind}, it should be level while it holds still`)
	-- Without thrusters that carry it, it doesn't lean, in the air or on the ground.
	lifting = false
	right, back = lean(Vector3.new(0, 0, -150))
	assert(near(right, 0, 0.1) and near(back, 0, 0.1), `On {kind}, a fall leaned it {back}`)
	grounded, lifting = true, true
	right, back = lean(Vector3.new(150, 0, 0))
	if kind == "wheels" then
		assert(near(right, 0, 0.1) and near(back, 0, 0.1), `On the ground it leaned {right}, {back}`)
	end
	grounded = true
end

-- Rotors and wings lean into where they fly, too. Wings also point up as they climb and down as they dive, by up to 25
-- degrees, and bank into turns by up to 30. The camera and the blocks stay as they are.
do
	local function flyerWith(name: string, glides: boolean, legs: boolean?)
		local it, itsRoot, blocks
		if legs then
			it, itsRoot, blocks = mechWith(3)
		else
			it, itsRoot, blocks = riderWith(name)
		end
		local state = { lifting = true }
		local attributes = it.GetAttribute
		it.GetAttribute = function(_, asked: string): any
			if asked == "Lifting" then
				return state.lifting or nil
			elseif asked == "Glides" then
				return glides
			elseif asked == "AirSpeed" then
				return 288
			elseif asked == "BodyLow" then
				return Vector3.new(-165, -HEIGHT, -20)
			elseif asked == "BodyHigh" then
				return Vector3.new(165, 20 - HEIGHT, 20)
			end
			return attributes(it, asked)
		end
		-- Flies that way for 3 seconds. Returns how far its top leans right and backward, in degrees, and the most that
		-- changed in one frame.
		local function lean(velocity, turn: number?): (number, number, number)
			local most, last = 0, itsRoot.bounce.Transform.UpVector
			run(it, itsRoot, blocks, 3, velocity, turn or 0, function()
				local up = itsRoot.bounce.Transform.UpVector
				most, last = math.max(most, math.deg(math.acos(math.clamp(up:Dot(last), -1, 1)))), up
			end)
			local right, back = tilt(itsRoot)
			return right, back, most
		end
		return lean, state, itsRoot
	end
	grounded = false
	for _, legs in { false, true } do
		local lean, _, itsRoot = flyerWith("JunkWing", true, legs)
		local kind = if legs then "A winged walker" else "A plane"
		local right, back, most = lean(Vector3.new(0, 0, -288))
		assert(back < -3 and back >= -6.01 and near(right, 0, 1), `{kind} leaned {right}, {back} flying level`)
		assert(most < 1, `{kind} leaned {most} degrees in one frame`)
		right, back, most = lean(Vector3.new(0, 150, -150))
		assert(near(back, 25, 0.5), `{kind} pointed {back} degrees up in a steep climb`)
		assert(most < 3, `{kind} pitched up {most} degrees in one frame`)
		right, back = lean(Vector3.new(0, 30, -288))
		assert(back > -1 and back < 8, `{kind} pointed {back} degrees up in a gentle climb`)
		right, back = lean(Vector3.new(0, -200, -100))
		assert(near(back, -25, 0.5), `{kind} pointed {back} degrees down in a dive`)
		for _, turn in { 1.5, -1.5 } do
			right, back = lean(Vector3.new(0, 0, -288), turn)
			local side = -math.sign(turn)
			assert(right * side > 24 and right * side < 31.5, `{kind} banked {right} degrees, turning {turn}`)
		end
		-- In the air there is room for it, so a wide body isn't pushed up out of its bank.
		assert(
			itsRoot.bounce.Transform.Position.Y < 3,
			`{kind} rose {itsRoot.bounce.Transform.Position.Y} as it banked`
		)
		-- Straight up, and standing still, it stays level.
		for _, velocity in { Vector3.new(0, 100, 0), Vector3.zero } do
			right, back = lean(velocity)
			assert(near(right, 0, 1) and near(back, 0, 1), `{kind} leaned {right}, {back} with no way ahead`)
		end
	end
	-- A rotor mech leans like a thruster flyer: by up to 6 degrees, and level as it climbs.
	local lean, state, itsRoot = flyerWith("JunkRotor", false)
	local right, back = lean(Vector3.new(0, 0, -220))
	assert(back < -3 and back >= -6.01, `A rotor mech leaned {back} degrees flying ahead`)
	right, back = lean(Vector3.new(220, 0, 0))
	assert(right > 3 and right <= 6.9, `A rotor mech leaned {right} degrees flying right`)
	right, back = lean(Vector3.new(0, 150, -150))
	assert(back < 0, `A rotor mech pointed {back} degrees up in a climb`)
	-- Standing still in the air it bobs.
	lean(Vector3.zero)
	local highest, lowest = -math.huge, math.huge
	for _ = 1, 30 do
		lean(Vector3.zero)
		local y = itsRoot.bounce.Transform.Position.Y
		highest, lowest = math.max(highest, y), math.min(lowest, y)
	end
	assert(highest - lowest > 0.5 and highest < 1 and lowest > -1, `It bobbed from {lowest} to {highest}`)
	-- Afloat over the ground it banks into its turns as before.
	grounded, state.lifting = true, false
	right = lean(Vector3.new(0, 0, -220), 1)
	assert(right < -3 and right > -7, `Afloat it banked {right} degrees into a left turn`)
	grounded = true
end

-- The blades of a wing on the left turn the other way, as in a mirror.
do
	local function swept(roll: number?): number
		local it, itsRoot, blocks, fans = spinningRider("JunkWing", "Fan")
		for _, block in blocks do
			block.GetAttribute = function(_, name: string): any
				return if name == "Roll" then roll else nil
			end
		end
		run(it, itsRoot, blocks, FRAME, Vector3.zero, 0)
		local from = fans[1].C0.LookVector
		run(it, itsRoot, blocks, FRAME, Vector3.zero, 0)
		return from:Cross(fans[1].C0.LookVector).Y
	end
	assert(swept(nil) * swept(180) < 0, "The blades of both wings turn the same way")
end

print(
	"ok: wheels, skating legs, reverse-joint and quadruped legs, spider legs, feet on slopes, planted feet, whole legs, knees, stomps, a bouncing body, starts and stops, turning, shuffling, uncut models, rest and landings, tanks and hover mechs that sway, rock, land, bob and bank, rolling treads, spinning fans, leaning, pitching and banking in flight"
)
