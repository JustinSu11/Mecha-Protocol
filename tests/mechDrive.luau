-- Drives a mech with the real movement code over flat ground. The game's services are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BotBuilds = require("../src/server/BotBuilds")
local Climb = require("../src/shared/Climb")
local Flight = require("../src/shared/Flight")
local MechLayout = require("../src/shared/MechLayout")
local MechStats = require("../src/shared/MechStats")
local Pace = require("../src/shared/Pace")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")
local Steering = require("../src/shared/Steering")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local GRAVITY, FRAME, TICK, HEIGHT = 196.2, 1 / 60, 1 / 240, 50
local Tipping = luau.load(fs.readFile("src/shared/Tipping.luau"), {
	environment = {
		Vector3 = Vector3,
		CFrame = CFrame,
		require = function()
			return require("../src/shared/Pace")
		end,
	},
})()
local modules: { [string]: any } = {
	["./Climb"] = Climb,
	["./Flight"] = Flight,
	["./Pace"] = Pace,
	["./Parts"] = Parts,
	["./Steering"] = Steering,
	["./Tipping"] = Tipping,
}
-- How much the ground rises toward positive X and Z, for each stud. It goes through 0, 0, 0.
local slopeX, slopeZ = 0, 0
-- How high the ground is at a spot. Without it, a box finds level ground at 0.
local land: ((x: number, z: number) -> number)? = nil
-- What the ground is part of: no mech.
local GROUND = {
	FindFirstAncestorWhichIsA = function() end,
}
local environment = {
	require = function(name: string)
		return assert(modules[name], name)
	end,
	typeof = function(value): string
		return if type(value) == "userdata" then "Vector3" else type(value)
	end,
	workspace = {
		Gravity = GRAVITY,
		-- The ground is at 0.
		Blockcast = function(_, start, size, way)
			if land then
				local least = math.huge
				for x = -0.5, 0.5, 0.05 do
					for z = -0.5, 0.5, 0.05 do
						local spot = start * (Vector3.new(x, -0.5, z) * size)
						least = math.min(least, spot.Y - land(spot.X, spot.Z))
					end
				end
				-- What it already touches doesn't count.
				return if least < 0 or least > -way.Y
					then nil
					else {
						Position = start.Position - Vector3.yAxis * (least + 0.5),
						Distance = least,
						Instance = GROUND,
					}
			end
			return if start.Position.Y + way.Y <= 0
				then { Position = Vector3.zero, Distance = start.Position.Y - 0.5, Instance = GROUND }
				else nil
		end,
		Raycast = function(_, from, way)
			if land then
				local y = land(from.X, from.Z)
				return if from.Y + way.Y <= y
					then { Position = Vector3.new(from.X, y, from.Z), Instance = GROUND }
					else nil
			end
			return { Position = Vector3.new(from.X, from.X * slopeX + from.Z * slopeZ, from.Z), Instance = GROUND }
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

-- The same code on the device of someone who only watches, so it never drives a mech there.
local Watching = luau.load(fs.readFile("src/shared/MechDrive.luau"), { environment = environment })()

local function thing(class: string)
	return {
		IsA = function(_, asked: string)
			return asked == class
		end,
	}
end

local function fallFace(mech): any
	return mech.PrimaryPart:FindFirstChild("Face").CFrame
end

local function mechWith(jump: number, float: number)
	local move: any, face: any = thing("LinearVelocity"), thing("AlignOrientation")
	move.VectorVelocity = Vector3.zero
	face.CFrame = CFrame.new()
	local root = {
		Anchored = false,
		AssemblyMass = 1000,
		AssemblyLinearVelocity = Vector3.zero,
		AssemblyAngularVelocity = Vector3.zero,
		CFrame = CFrame.new(0, HEIGHT + 1, 0),
		Position = Vector3.new(0, HEIGHT + 1, 0),
		FindFirstChild = function(_, name: string)
			return if name == "Move" then move elseif name == "Face" then face else nil
		end,
	}
	local stats: { [string]: any } = {
		Height = HEIGHT,
		HoverGap = 0,
		AirSpeed = 0,
		FeetLow = Vector3.new(-10, -HEIGHT, -10),
		FeetHigh = Vector3.new(10, 0, 10),
		BodyLow = Vector3.new(-10, -HEIGHT / 2, -10),
		BodyHigh = Vector3.new(10, HEIGHT / 2, 10),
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
		Jump = jump,
		Float = float,
		Fly = 0,
		Spin = 0,
		TurnRate = 1,
	}
	local mech = {
		PrimaryPart = root,
		GetAttribute = function(_, name: string)
			return stats[name]
		end,
		GetChildren = function()
			return {}
		end,
	}
	return mech, root, move, stats
end

-- Runs the mech for `seconds` and returns its highest point over where it stands, and for how long it was in the air.
-- Physics runs in small steps between frames.
local function run(
	mech,
	root,
	move,
	seconds: number,
	jumping: boolean,
	frame: number?,
	sinking: boolean?
): (number, number)
	local every = frame or FRAME
	local highest, air = 0, 0
	for _ = 1, math.round(seconds / every) do
		MechDrive.step(mech, Vector3.zero, every, nil, jumping, sinking)
		for _ = 1, math.round(every / TICK) do
			local speed = root.AssemblyLinearVelocity.Y - GRAVITY * TICK
			local most = move.MaxAxesForce.Y / root.AssemblyMass * TICK
			speed += math.clamp(move.VectorVelocity.Y - speed, -most, most)
			root.AssemblyLinearVelocity = Vector3.new(0, speed, 0)
			root.Position += Vector3.new(0, speed * TICK, 0)
			root.CFrame = CFrame.new(root.Position)
			local up = root.Position.Y - HEIGHT - 1
			highest = math.max(highest, up)
			air += if up > 6 then TICK else 0
		end
	end
	return highest, air
end

-- A jump goes up and comes down once, however long the key is held.
local mech, root, move = mechWith(math.sqrt(2 * GRAVITY * 35), 0)
local highest, air = run(mech, root, move, 4, true)
assert(math.abs(highest - 35) < 3 and air < 1.5, `It jumped {highest} studs and stayed up for {air} seconds`)

-- Pressing again in the air doesn't store up another jump for the landing.
run(mech, root, move, 0.1, false)
run(mech, root, move, 0.3, true)
run(mech, root, move, 0.1, false)
_, air = run(mech, root, move, 4, true)
assert(air < 1 and root.Position.Y < HEIGHT + 2, `A press in the air jumped after landing, {air} seconds in the air`)
run(mech, root, move, 0.1, false)
highest = run(mech, root, move, 1, true)
assert(highest > 30, "A new press on the ground should jump")

-- Legs that hover hold the mech at the top of its jump for their time, then it falls and can't hover again in the air.
local hover, hoverRoot, hoverMove = mechWith(math.sqrt(2 * GRAVITY * 18), 4)
highest, air = run(hover, hoverRoot, hoverMove, 8, true)
assert(highest > 16 and highest < 25, `It hovered {highest} studs up`)
assert(air > 3.9 and air < 5, `It stayed up for {air} seconds`)
assert(hoverRoot.Position.Y < HEIGHT + 2, "A mech that hovered should land")
-- Landing gives the time back. Letting go drops the mech at once.
run(hover, hoverRoot, hoverMove, 0.1, false)
_, air = run(hover, hoverRoot, hoverMove, 2, true)
assert(air > 1.5, "A mech that landed should jump and hover again")
_, air = run(hover, hoverRoot, hoverMove, 2, false)
assert(air < 0.6 and hoverRoot.Position.Y < HEIGHT + 2, "Letting go of the jump key should drop the mech")
-- A slow device hovers as long as a fast one.
for _, frame in { 1 / 30, 1 / 15 } do
	local slow, slowRoot, slowMove = mechWith(math.sqrt(2 * GRAVITY * 18), 4)
	_, air = run(slow, slowRoot, slowMove, 8, true, frame)
	assert(air > 3.9 and air < 5.2, `It stayed up for {air} seconds at {1 / frame} frames a second`)
end
-- A body that lies on a girder with its feet off the ground gets off it. In test fights on 2026-12-23 the artillery bot hung
-- on one for 25 seconds and moved 0 studs. The girder is 6 wide and lies across the way, between legs that stop at it.
do
	local GIRDER, BELLY, RUB = 25, 22, 0.3
	local flat = environment.workspace.Blockcast
	-- The box finds the girder only if it starts above it. What it already touches doesn't count.
	environment.workspace.Blockcast = function(_, start, size, way)
		local bottom, z = start.Position.Y - 0.5, start.Position.Z
		local isOver = math.abs(z) < size.Z / 2 + 3 and bottom >= GIRDER
		local top = if isOver then GIRDER else 0
		return if bottom + way.Y <= top
			then { Position = Vector3.new(0, top, 0), Distance = bottom - top, Instance = GROUND }
			else nil
	end
	-- Walks for `seconds` and returns how high its feet got.
	local function walk(it, itsRoot, itsMove, way: Vector3, seconds: number): number
		local highest = 0
		for _ = 1, math.round(seconds / FRAME) do
			MechDrive.step(it, way, FRAME)
			for _ = 1, math.round(FRAME / TICK) do
				local mass, now, at = itsRoot.AssemblyMass, itsRoot.AssemblyLinearVelocity, itsRoot.Position
				local most = itsMove.MaxAxesForce / mass * TICK
				local goal = itsMove.VectorVelocity
				local fallen = now.Y - GRAVITY * TICK
				local up = fallen + math.clamp(goal.Y - fallen, -most.Y, most.Y)
				local along = now.Z + math.clamp(goal.Z - now.Z, -most.Z, most.Z)
				local feet, z = at.Y - HEIGHT, at.Z
				-- The girder carries the body, and rubs as hard as the body is pressed onto it.
				if feet + BELLY <= GIRDER and math.abs(z) < 7 + 3 and up < 0 then
					local rub = -up * RUB
					along -= math.clamp(along, -rub, rub)
					up = 0
				end
				-- The legs are 7 to 10 studs in front of the middle and behind it.
				local ahead = z + along * TICK
				local isInside = math.abs(math.abs(ahead) - 8.5) < 1.5 + 3
				if feet < GIRDER and isInside then
					along = 0
				end
				if feet <= 0 and up < 0 then
					up = 0
				end
				itsRoot.AssemblyLinearVelocity = Vector3.new(0, up, along)
				itsRoot.Position = at + Vector3.new(0, up, along) * TICK
				itsRoot.CFrame = CFrame.new(itsRoot.Position)
				highest = math.max(highest, itsRoot.Position.Y - HEIGHT)
			end
		end
		return highest
	end
	local hung, hungRoot, hungMove, hungStats = mechWith(0, 0)
	hungStats.BodyLow = Vector3.new(-10, BELLY - HEIGHT, -7)
	local function hang()
		hungRoot.Position = Vector3.new(0, HEIGHT + GIRDER - BELLY, 0)
		hungRoot.CFrame = CFrame.new(hungRoot.Position)
		hungRoot.AssemblyLinearVelocity = Vector3.zero
	end
	for _, way in { Vector3.new(0, 0, -1), Vector3.new(0, 0, 1) } do
		hang()
		local top = walk(hung, hungRoot, hungMove, way, 4)
		local got = hungRoot.Position.Z * way.Z
		assert(got > 60, `A mech that hung on a girder got {got} studs away in 4 seconds`)
		assert(top < GIRDER + 6, `It rose {top} studs to get over a girder {GIRDER} high`)
		assert(hungRoot.Position.Y < HEIGHT + 2, "It stands on the ground again")
	end
	-- It only pushes itself up to walk away, so a pilot who stands still isn't moved.
	hang()
	walk(hung, hungRoot, hungMove, Vector3.zero, 2)
	assert(math.abs(hungRoot.Position.Y - HEIGHT - 3) < 0.5, "A mech whose pilot stands still stays where it hangs")
	-- A mech that lost everything it walks on has nothing to push with, so it stays there too.
	hang()
	hungStats.Speed = 0
	walk(hung, hungRoot, hungMove, Vector3.new(0, 0, 1), 2)
	assert(math.abs(hungRoot.Position.Y - HEIGHT - 3) < 0.5, "A mech without legs isn't lifted")
	hungStats.Speed = 60
	-- Nor does walking on level ground, or coming down from a jump, ever lift it.
	environment.workspace.Blockcast = flat
	hungRoot.Position = Vector3.new(0, HEIGHT + 30, 100)
	local top = walk(hung, hungRoot, hungMove, Vector3.new(0, 0, 1), 3)
	assert(top <= 30.1, `It rose to {top} studs while it fell`)
	assert(hungRoot.Position.Y < HEIGHT + 2, "It lands as before")
end

-- A mech that walks off a ledge can catch its body on the lip. It gets off without flying up, however far its pilot pushes
-- the stick. The ledge ends at 0, and the mech walks toward negative Z. In Studio on 2026-12-24 the artillery bot, whose
-- body is 1.5 studs over its feet, stayed stuck on ledges of 6 and 10 studs.
do
	local RUB = 0.3
	local ledge = 200
	local flat = environment.workspace.Blockcast
	environment.workspace.Blockcast = function(_, start, size, way)
		local bottom = start.Position.Y - 0.5
		local isOver = start.Position.Z + size.Z / 2 >= 0 and bottom >= ledge
		local top = if isOver then ledge else 0
		return if bottom + way.Y <= top
			then { Position = Vector3.new(0, top, 0), Distance = bottom - top, Instance = GROUND }
			else nil
	end
	local function toVector(vec): any
		return Vector3.new(vec.x, vec.y, vec.z)
	end
	-- Walks a build off the ledge with the stick at `share`. The block that catches the lip is `belly` studs over the feet.
	-- Returns whether it caught.
	local function walkOff(who: string, shape: MechStats.Stats, belly: number, share: number): boolean
		local walker, walkerRoot, walkerMove, walkerStats = mechWith(0, 0)
		walkerStats.Height, walkerStats.Speed = shape.height, shape.speed
		walkerStats.Hold, walkerStats.Heft = shape.hold, shape.heft
		walkerStats.FeetLow, walkerStats.FeetHigh = toVector(shape.feetLow), toVector(shape.feetHigh)
		walkerStats.BodyLow, walkerStats.BodyHigh = toVector(shape.bodyLow), toVector(shape.bodyHigh)
		walkerRoot.Position = Vector3.new(0, ledge + shape.height + 1, 5 - shape.feetLow.z)
		walkerRoot.CFrame = CFrame.new(walkerRoot.Position)
		local top, isCaught = 0, false
		for _ = 1, 12 / FRAME do
			MechDrive.step(walker, Vector3.new(0, 0, -share), FRAME)
			for _ = 1, math.round(FRAME / TICK) do
				local now, at = walkerRoot.AssemblyLinearVelocity, walkerRoot.Position
				local most = walkerMove.MaxAxesForce / walkerRoot.AssemblyMass * TICK
				local goal = walkerMove.VectorVelocity
				local fallen = now.Y - GRAVITY * TICK
				local up = fallen + math.clamp(goal.Y - fallen, -most.Y, most.Y)
				local along = now.Z + math.clamp(goal.Z - now.Z, -most.Z, most.Z)
				-- The back of the body rests on the lip and rubs on it.
				local feet = at.Y - shape.height
				local over = feet + belly - ledge
				if over <= 0 and over > -2 and at.Z + shape.bodyHigh.z >= 0 and up < 0 then
					local rub = -up * RUB
					along -= math.clamp(along, -rub, rub)
					up, isCaught = 0, true
				end
				local floor = if at.Z + shape.feetHigh.z >= 0 and feet >= ledge - 1 then ledge else 0
				if feet <= floor and up < 0 then
					up = 0
				end
				walkerRoot.AssemblyLinearVelocity = Vector3.new(0, up, along)
				walkerRoot.Position = at + Vector3.new(0, up, along) * TICK
				walkerRoot.CFrame = CFrame.new(walkerRoot.Position)
				top = math.max(top, walkerRoot.Position.Y - shape.height - ledge)
			end
			if walkerRoot.Position.Z + math.max(shape.bodyHigh.z, shape.feetHigh.z) < -30 then
				break
			end
		end
		local name = `{who} with the stick at {share} on a ledge of {ledge} studs, caught {belly} over its feet,`
		assert(top < 3, `{name} rose {top} studs`)
		local left = walkerRoot.Position.Z + shape.bodyHigh.z
		assert(left < 0, `{name} still has {left} studs of its body over it`)
		return isCaught
	end
	local builds = table.clone(BotBuilds.list)
	table.insert(builds, StarterKit.build)
	local caught = 0
	for index, build in builds do
		local shape = MechStats.of(build)
		for _, share in { 1, 0.5, 0.25 } do
			caught += if walkOff(`Build {index}`, shape, shape.height + shape.bodyLow.y, share) then 1 else 0
		end
	end
	assert(caught > 0, "None of the mechs caught its body on the lip, so this tested nothing")
	-- The artillery bot. The lower ground is within reach of its feet while its body rests on the lip.
	local artillery = MechStats.of(BotBuilds.list[9])
	assert(artillery.height == 11.5, "Build 9 isn't the artillery bot any more")
	for _, high in { 4, 6, 8, 10, 14, 20, 60 } do
		ledge = high
		for _, belly in { 1.5, 4, 6, 8, 12 } do
			for _, share in { 1, 0.5, 0.25 } do
				walkOff("The artillery bot", artillery, belly, share)
			end
		end
	end
	environment.workspace.Blockcast = flat
end

-- A mech that is thrown up, such as by a ram from below or over the top of a hill with boost, comes back down at once.
for _, speed in { 10, 30, 60 } do
	local thrown, thrownRoot, thrownMove = mechWith(0, 0)
	thrownRoot.Position += Vector3.yAxis * 0.5
	thrownRoot.CFrame = CFrame.new(thrownRoot.Position)
	thrownRoot.AssemblyLinearVelocity = Vector3.new(0, speed, 0)
	local over = run(thrown, thrownRoot, thrownMove, 2, false)
	assert(over < 2, `Thrown up at {speed} studs a second, it rose {over} studs`)
	assert(math.abs(thrownRoot.Position.Y - HEIGHT - 1) < 0.1, "It stands where it stood")
end

-- Walking over an edge and down a slope of 30 degrees keeps the feet on the ground at any speed, and so does walking up.
do
	local STEEP = math.tan(math.rad(30))
	for name, build in { artillery = BotBuilds.list[9], starter = StarterKit.build } do
		local shape = MechStats.of(build)
		for _, share in { 1, 0.5, 0.25 } do
			for _, way in { "down", "up", "over the top of" } do
				-- Level ground first, then the slope. The top is 60 studs along, and level behind it.
				land = function(_, z)
					local along = math.max(-z, 0)
					return if way == "down"
						then -along * STEEP
						elseif way == "up" then along * STEEP
						else math.min(along, 60) * STEEP
				end
				local hiker, hikerRoot, hikerMove, hikerStats = mechWith(0, 0)
				hikerStats.Height, hikerStats.Speed = shape.height, shape.speed
				hikerStats.Hold, hikerStats.Heft = shape.hold, shape.heft
				local low, high = shape.feetLow, shape.feetHigh
				hikerStats.FeetLow = Vector3.new(low.x, low.y, low.z)
				hikerStats.FeetHigh = Vector3.new(high.x, high.y, high.z)
				hikerRoot.Position = Vector3.new(0, shape.height + 1, 30)
				hikerRoot.CFrame = CFrame.new(hikerRoot.Position)
				local most = 0
				for _ = 1, 4 / FRAME do
					MechDrive.step(hiker, Vector3.new(0, 0, -share), FRAME)
					for _ = 1, math.round(FRAME / TICK) do
						local now, at = hikerRoot.AssemblyLinearVelocity, hikerRoot.Position
						local force = hikerMove.MaxAxesForce / hikerRoot.AssemblyMass * TICK
						local goal = hikerMove.VectorVelocity
						local fallen = now.Y - GRAVITY * TICK
						local up = fallen + math.clamp(goal.Y - fallen, -force.Y, force.Y)
						local along = now.Z + math.clamp(goal.Z - now.Z, -force.Z, force.Z)
						local spot = at + Vector3.new(0, up, along) * TICK
						local ground = math.max(land(0, spot.Z + low.z), land(0, spot.Z + high.z)) + shape.height
						if spot.Y < ground then
							spot, up = Vector3.new(0, ground, spot.Z), math.max(up, 0)
						end
						hikerRoot.AssemblyLinearVelocity = Vector3.new(0, up, along)
						hikerRoot.Position, hikerRoot.CFrame = spot, CFrame.new(spot)
						most = math.max(most, spot.Y - ground)
					end
				end
				-- It rides 1 stud over the highest ground within 6 studs of its feet, which is 4.5 studs here. At the 113 to
				-- 150 studs a second of these mechs, the slope drops up to 1.4 studs more in every frame.
				local which = `{name} walking {way} the hill with the stick at {share}`
				assert(most < 10, `The {which} left the ground by {most} studs`)
			end
		end
	end
	land = nil
end

-- Skating is faster and grips less, but only with legs that can do it.
local skater, skaterRoot, skaterMove, skaterStats = mechWith(0, 0)
local ahead = Vector3.new(0, 0, -1)
local function drive(): (number, number)
	MechDrive.step(skater, ahead, FRAME)
	return skaterMove.VectorVelocity.Magnitude, skaterMove.MaxAxesForce.X / skaterRoot.AssemblyMass
end
local walkSpeed, walkForce = drive()
skaterStats.Skating = true
assert(drive() == walkSpeed and not MechDrive.isSkating(skater), "A mech without skating legs can't skate")
skaterStats.SkateSpeed = 250
local skateSpeed, skateForce = drive()
assert(math.abs(walkSpeed - 150) < 1e-6 and math.abs(skateSpeed - 250) < 1e-6, `It skated at {skateSpeed}`)
assert(math.abs(skateForce / walkForce - 0.5) < 1e-6, "Skating should have half the grip")

-- Justin on 2026-12-25: "However robocraft does it". So there is no sprint, and each thruster fires by itself while the mech is
-- steered the way it pushes, never on another side or while it stands. This one walks 150 studs a second, and its thrusters
-- add 75 ahead, 40 back and 30 to its right.
do
	local pushed, pushedRoot, pushedMove, pushedStats = mechWith(0, 0)
	pushedStats.PushAhead, pushedStats.PushBack, pushedStats.PushRight = 75, 40, 30
	local diagonal = math.sqrt(0.5)
	for _, turned in { 0, 90, 200 } do
		pushedRoot.CFrame = CFrame.new(pushedRoot.Position) * CFrame.Angles(0, math.rad(turned), 0)
		for _, case in
			{
				{ x = 0, z = -1, right = 0, back = -225, burnX = 0, burnZ = -1 },
				{ x = 0, z = 1, right = 0, back = 190, burnX = 0, burnZ = 1 },
				{ x = 1, z = 0, right = 180, back = 0, burnX = 1, burnZ = 0 },
				{ x = -1, z = 0, right = -150, back = 0, burnX = 0, burnZ = 0 },
				{ x = diagonal, z = -diagonal, right = 180 * diagonal, back = -225 * diagonal, burnX = 1, burnZ = -1 },
				-- A stick that is only half over gives half of both.
				{ x = 0, z = -0.5, right = 0, back = -112.5, burnX = 0, burnZ = -1 },
				-- It hardly goes to its side, so only the ones on its back fire.
				{ x = 0.05, z = -0.99, right = 7.5, back = -222.75, burnX = 0, burnZ = -1 },
				{ x = 0, z = 0, right = 0, back = 0, burnX = 0, burnZ = 0 },
			}
		do
			local steered = pushedRoot.CFrame:VectorToWorldSpace(Vector3.new(case.x, 0, case.z))
			MechDrive.step(pushed, steered, FRAME, pushedRoot.CFrame.LookVector)
			local going = pushedMove.VectorVelocity
			local own = pushedRoot.CFrame:VectorToObjectSpace(Vector3.new(going.X, 0, going.Z))
			local which = `Steered {case.x} to its right and {case.z} back, turned by {turned}`
			assert(
				math.abs(own.X - case.right) < 0.01 and math.abs(own.Z - case.back) < 0.01,
				`{which}: it goes {own.X} and {own.Z}`
			)
			local burning = MechDrive.burning(pushed)
			assert(burning == Vector3.new(case.burnX, 0, case.burnZ), `{which}: {burning} burns`)
		end
	end
	-- It crouches at half of what it goes with them.
	pushedStats.CanCrouch = true
	pushedRoot.CFrame = CFrame.new(pushedRoot.Position)
	MechDrive.step(pushed, ahead, FRAME, ahead, false, true)
	assert(math.abs(pushedMove.VectorVelocity.Z + 112.5) < 0.01, "Thrusters push a crouched mech at full speed")
	-- Off-center ones turn it only while they fire.
	pushedStats.CanCrouch, pushedStats.Spin = false, -3
	local face = pushedRoot:FindFirstChild("Face")
	local function turns(way: Vector3): number
		MechDrive.forget(pushed)
		for _ = 1, 600 do
			MechDrive.step(pushed, way, FRAME, ahead)
		end
		return face.MaxAngularVelocity
	end
	assert(turns(ahead) > 3, "An off-center thruster didn't turn it")
	assert(turns(Vector3.new(-1, 0, 0)) <= 1 and turns(Vector3.zero) <= 1, "It spins while no thruster fires")
	MechDrive.forget(pushed)
	assert(MechDrive.burning(pushed) == Vector3.zero)
end
-- A mech on rotors floats 8 studs over the ground and stays there (the gap is Claude's choice), wherever they sit, so
-- its lowest part never drags.
local floater, floaterRoot, floaterMove, floaterStats = mechWith(0, 0)
floaterStats.HoverGap = 8
run(floater, floaterRoot, floaterMove, 3, false)
local gap = floaterRoot.Position.Y - HEIGHT
assert(gap > 8.5 and gap < 9.5, `A floating mech's lowest part floats {gap} studs up, not 8 plus the usual 1`)
-- Wheels drive like a car, as in Robocraft: only the way the body points, and they need speed to turn.
local car, carRoot, carMove, carStats = mechWith(0, 0)
carStats.Steer = "car"
local north, east = Vector3.new(0, 0, -1), Vector3.new(1, 0, 0)
MechDrive.step(car, east, FRAME, north)
assert(carMove.VectorVelocity.X == 0 and carMove.VectorVelocity.Z == 0, "A car can't slide sideways")
MechDrive.step(car, north, FRAME, north)
assert(math.abs(carMove.VectorVelocity.Z + 150) < 1e-6, "A car drives forward at its speed")
local carFace = carRoot:FindFirstChild("Face")
assert(math.abs(carFace.MaxAngularVelocity - 0.25) < 1e-6, "A car standing still turns at a quarter of its rate")
carRoot.AssemblyLinearVelocity = north * 150
MechDrive.step(car, north, FRAME, north)
assert(math.abs(carFace.MaxAngularVelocity - 1) < 1e-6, "A car at full speed turns at its full rate")

-- Only the pilot's device moves a floating mech. Everyone else sees it on the ground while it floats at 8 studs, and in
-- the air once it flies.
local floating, floatingRoot, _floatingMove, floatingStats = mechWith(0, 0)
floatingStats.HoverGap = 8
for _, studs in { 8, 40 } do
	floatingRoot.Position = Vector3.new(0, HEIGHT + 1 + studs, 0)
	floatingRoot.CFrame = CFrame.new(floatingRoot.Position)
	assert(Watching.grounded(floating, floatingRoot) == (studs == 8), `Others are wrong {studs} studs up`)
end
assert(Watching.hoverGap(floating) == 8)
-- A mech on legs stands on the ground for everyone.
local walker, walkerRoot = mechWith(0, 0)
assert(Watching.grounded(walker, walkerRoot) and Watching.hoverGap(walker) == 0, "Legs don't float")

-- Legs crouch with the sink key, as Robocraft's mech legs do: the body drops 35% of its height in 0.3 seconds, and
-- the mech walks at half speed. Anything that isn't all legs doesn't crouch.
local kneeler, _kneelRoot, kneelMove, kneelStats = mechWith(0, 0)
kneelStats.CanCrouch = true
for _ = 1, 30 do
	MechDrive.step(kneeler, north, FRAME, north, false, true)
end
assert(math.abs(MechDrive.crouchDepth(kneeler) - HEIGHT * 0.35) < 1e-6, "It crouches 35% of its height")
assert(math.abs(kneelMove.VectorVelocity.Z + 75) < 1e-6, "It walks at half speed while crouched")
for _ = 1, 9 do
	MechDrive.step(kneeler, Vector3.zero, FRAME, nil, false, false)
end
assert(MechDrive.crouchDepth(kneeler) > 0, "Standing up takes a moment")
for _ = 1, 20 do
	MechDrive.step(kneeler, Vector3.zero, FRAME, nil, false, false)
end
assert(MechDrive.crouchDepth(kneeler) == 0, "It stands up in 0.3 seconds")
for _ = 1, 30 do
	MechDrive.step(car, north, FRAME, north, false, true)
end
assert(MechDrive.crouchDepth(car) == 0, "Wheels don't crouch")
-- The last leg is shot off while it crouches. A mech without legs isn't crouched, or it would sink into the ground.
for _ = 1, 30 do
	MechDrive.step(kneeler, Vector3.zero, FRAME, nil, false, true)
end
kneelStats.CanCrouch = false
MechDrive.step(kneeler, Vector3.zero, FRAME, nil, false, false)
assert(MechDrive.crouchDepth(kneeler) == 0, "It stayed crouched after losing its legs")

-- A mech knocked onto its side lies there: it can't drive, and nothing holds it up. After 3 seconds the jump key rights
-- it, as Robocraft's flip-back timer does, and then it drives again.
local faller, fallRoot, fallMove = mechWith(0, 0)
MechDrive.tip(faller, Vector3.xAxis, 1, false)
for _ = 1, 60 do
	MechDrive.step(faller, north, FRAME, north, true)
end
assert(MechDrive.tipWait(faller) ~= nil, "A hit that takes its whole health knocks it over")
assert(fallMove.MaxAxesForce == Vector3.zero, "Nothing holds a mech up while it lies on its side")
assert(
	fallRoot.Position.Y == HEIGHT + 1 and (fallMove.VectorVelocity * Vector3.new(1, 0, 1)).Magnitude == 0,
	"It can't drive"
)
MechDrive.getUp(faller)
assert(MechDrive.tipWait(faller) ~= nil, "It can't get up before the wait is over")
for _ = 1, 180 do
	MechDrive.step(faller, Vector3.zero, FRAME, nil, false)
end
assert(MechDrive.tipWait(faller) == 0, "It can get up 3 seconds after it fell")
for _ = 1, 75 do
	MechDrive.step(faller, Vector3.zero, FRAME, nil, true)
end
assert(MechDrive.tipWait(faller) == nil, "The jump key rights it in about a second")
MechDrive.step(faller, north, FRAME, north)
assert(math.abs(fallMove.VectorVelocity.Z + 150) < 1e-6, "Once up, it drives again")
assert(fallFace(faller).UpVector.Y > 0.999, "Once up, it stands straight")

-- On a hill it lies down along the slope, whichever way it falls. In Studio, on 2026-12-22, it hung level over the hill
-- with one foot on the ground. The side that is down on flat ground is down on the hill too.
for _, way in { Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis } do
	local sides = {}
	for index, slope in { { 0, 0 }, { math.tan(math.rad(20)), 0 }, { 0.2, -0.3 } } do
		slopeX, slopeZ = slope[1], slope[2]
		local hiker = mechWith(0, 0)
		MechDrive.tip(hiker, way, 1, false)
		for _ = 1, 90 do
			MechDrive.step(hiker, Vector3.zero, FRAME)
		end
		sides[index] = fallFace(hiker):VectorToObjectSpace(Vector3.new(-slopeX, 1, -slopeZ).Unit)
		assert(sides[index]:Dot(sides[1]) > 0.999, `It lies along slope {index} when it falls toward {way}`)
	end
end
slopeX, slopeZ = 0, 0

-- A fast car in a hard turn leans out of it, as Robocraft's fast wheels tip. Legs in the same turn don't.
local racer, racerRoot, _, racerStats = mechWith(0, 0)
racerStats.Steer = "car"
racerRoot.AssemblyLinearVelocity = Vector3.new(0, 0, -275)
racerRoot.AssemblyAngularVelocity = Vector3.new(0, 2, 0)
for _ = 1, 30 do
	MechDrive.step(racer, Vector3.zero, FRAME)
end
local leaned = fallFace(racer).UpVector
-- Turning left (counterclockwise from above) while going north, the middle of the turn is to the west: it leans east.
assert(leaned.X > 0.1, `A fast car leans out of a hard turn, up is {leaned}`)
-- The body really leans that far while it turns, and stays on its outer wheels. In Studio, on 2026-12-22, a car that rode
-- 1 stud up leaned 3 degrees and then stood on its outer wheels, and after a first fix it leaned with all four wheels in
-- the air. Here the bots' car drives its hardest turn. The design asks for about 25 degrees. `Face` turns the body as
-- Roblox does: along the shortest way, slower as it gets close, and never faster than its limit. The wheels can't go
-- into the ground.
local RESPONSE = 15
-- Puts the blocks of a build around the root of a mech, where Roblox's welds hold them.
local function blocksOf(build, root)
	local blocks = {}
	for index, spot in MechLayout.place(build) do
		local size = Parts.list[build[index].id].size
		local right, up, back = spot.right, spot.up, spot.back
		local offset = CFrame.fromMatrix(
			Vector3.new(spot.position.x, spot.position.y, spot.position.z),
			Vector3.new(right.x, right.y, right.z),
			Vector3.new(up.x, up.y, up.z),
			Vector3.new(back.x, back.y, back.z)
		)
		local block = { Name = build[index].id, Size = Vector3.new(size[1], size[2], size[3]) }
		table.insert(
			blocks,
			setmetatable(block, {
				__index = function(_, name: string)
					return if name == "CFrame"
						then root.CFrame * offset
						elseif name == "IsA" then function()
							return true
						end
						else nil
				end,
			})
		)
	end
	return blocks
end
-- How far the lowest wheel of a car is over the ground. A wheel is round, so its lowest point depends on its axle.
local function wheelGap(blocks): number
	local lowest = math.huge
	for _, block in blocks do
		if Parts.list[block.Name].kind == "Movement" then
			local axle = math.abs(block.CFrame.RightVector.Y)
			local down = axle * block.Size.X / 2 + math.sqrt(1 - axle ^ 2) * block.Size.Y / 2
			lowest = math.min(lowest, block.CFrame.Position.Y - down)
		end
	end
	return lowest
end
local carBuild = BotBuilds.list[3]
local carNumbers = MechStats.of(carBuild)
local turner: any, turnerRoot: any, _, turnerStats = mechWith(0, 0)
local wheels = blocksOf(carBuild, turnerRoot)
turner.GetChildren = function()
	return wheels
end
local feetLow, feetHigh = carNumbers.feetLow, carNumbers.feetHigh
turnerStats.Steer, turnerStats.Speed, turnerStats.TurnRate = "car", carNumbers.speed, carNumbers.turnRate
turnerStats.Height = carNumbers.height
turnerStats.FeetLow = Vector3.new(feetLow.x, feetLow.y, feetLow.z)
turnerStats.FeetHigh = Vector3.new(feetHigh.x, feetHigh.y, feetHigh.z)
turnerRoot.Position = Vector3.new(0, carNumbers.height + 1, 0)
turnerRoot.CFrame = CFrame.new(turnerRoot.Position)
local turnerMove = turnerRoot:FindFirstChild("Move")
local highestWheel = 0
local mostLean, turned, before = 0, 0, turnerRoot.CFrame.LookVector
for frame = 1, 180 do
	local look = turnerRoot.CFrame.LookVector * Vector3.new(1, 0, 1)
	turnerRoot.AssemblyLinearVelocity = look.Unit * carNumbers.speed
	-- Its pilot keeps looking 90 degrees to the left of where it points, and to the right in the second half.
	local side = if frame > 110 then -1 else 1
	local left = Vector3.new(look.Z, 0, -look.X).Unit * side
	MechDrive.step(turner, left, FRAME, left)
	local face = turnerRoot:FindFirstChild("Face")
	local axis, angle = (face.CFrame.Rotation * turnerRoot.CFrame.Rotation:Inverse()):ToAxisAngle()
	local speed = math.min(angle * RESPONSE, face.MaxAngularVelocity)
	turnerRoot.AssemblyAngularVelocity = axis * speed
	turnerRoot.Position += Vector3.yAxis * turnerMove.VectorVelocity.Y * FRAME
	local was, stood = turnerRoot.CFrame.Rotation, nil
	turnerRoot.CFrame = CFrame.new(turnerRoot.Position) * was
	stood = wheelGap(wheels)
	turnerRoot.CFrame = CFrame.new(turnerRoot.Position) * CFrame.fromAxisAngle(axis, speed * FRAME) * was
	if wheelGap(wheels) < math.min(stood, 0) then
		-- The ground holds the low wheels up, so it only turns.
		turnerRoot.CFrame = CFrame.new(turnerRoot.Position) * CFrame.Angles(0, axis.Y * speed * FRAME, 0) * was
	end
	highestWheel = math.max(highestWheel, wheelGap(wheels))
	assert(Watching.grounded(turner, turnerRoot), `Others see a car on the ground in frame {frame} of its turn`)
	mostLean = math.max(mostLean, math.deg(math.acos(math.clamp(turnerRoot.CFrame.UpVector.Y, -1, 1))))
	local now = turnerRoot.CFrame.LookVector * Vector3.new(1, 0, 1)
	if frame > 50 and frame <= 110 then
		turned += math.acos(math.clamp(now.Unit:Dot(before.Unit), -1, 1))
	end
	before = now
end
assert(math.abs(mostLean - 25) < 6, `A steady car leans about 25 degrees in its hardest turn, not {mostLean}`)
-- An eighth of a wheel, which is 24 studs high. Every mech rides 1 stud over the ground.
assert(highestWheel < 3, `Its outer wheels stay on the ground, not {highestWheel} studs up`)
assert(math.abs(turned - carNumbers.turnRate) < 0.2, `It turns at {turned} radians a second`)
-- On hills a car and a tank lie along the ground, so their solid blocks stay just over it: they don't scrape, which stops
-- a mech, and their wheels don't hang in the air (Studio, 2026-12-22: a level car had wheels 27 studs up).
local function ease(from: number, to: number, value: number): number
	local share = math.clamp((value - from) / (to - from), 0, 1)
	return share * share * (3 - 2 * share)
end
local lands: { [string]: (x: number, z: number) -> number } = {
	["flat ground"] = function()
		return 0
	end,
	["a slope of 30%"] = function(_, z)
		return -0.3 * z
	end,
	["a side slope of 30%"] = function(x)
		return 0.3 * x
	end,
	-- So steep both ways that the lowest corner of a level car is out of reach. In Studio, on 2026-12-22, a car that
	-- started on such a hill stayed level, with wheels up to 25 studs up.
	["a steep corner"] = function(x, z)
		return 0.3 * x - 0.3 * z
	end,
	["rolling hills"] = function(x, z)
		return 38 * (ease(60, 270, -z) - ease(330, 540, -z)) + 3 * math.sin(z / 40) * math.cos(x / 30)
	end,
}
for name, height in lands do
	land = height
	for index, kind in { [3] = "car", [4] = "tank" } do
		local numbers = MechStats.of(BotBuilds.list[index])
		local rider: any, riderRoot: any, riderMove, riderStats = mechWith(0, 0)
		local blocks = blocksOf(BotBuilds.list[index], riderRoot)
		rider.GetChildren = function()
			return blocks
		end
		local low, high = numbers.feetLow, numbers.feetHigh
		riderStats.Steer, riderStats.Speed, riderStats.TurnRate = numbers.steer, numbers.speed, numbers.turnRate
		riderStats.Height = numbers.height
		riderStats.FeetLow, riderStats.FeetHigh = Vector3.new(low.x, low.y, low.z), Vector3.new(high.x, high.y, high.z)
		-- It starts level over the highest ground under it, as in the game.
		local top = -math.huge
		for x = -40, 40, 5 do
			for z = -40, 40, 5 do
				top = math.max(top, height(x, z))
			end
		end
		riderRoot.Position = Vector3.new(0, top + numbers.height + 1, 0)
		riderRoot.CFrame = CFrame.new(riderRoot.Position)
		local least, most = math.huge, 0
		for frame = 1, 420 do
			local way = if frame > 60 then north else Vector3.zero
			MechDrive.step(rider, way, FRAME, north)
			local face = riderRoot:FindFirstChild("Face")
			local axis, angle = (face.CFrame.Rotation * riderRoot.CFrame.Rotation:Inverse()):ToAxisAngle()
			local speed = math.min(angle * RESPONSE, face.MaxAngularVelocity)
			riderRoot.AssemblyAngularVelocity = axis * speed
			-- It speeds up as hard as `Move` may push it.
			local flat = Vector3.new(1, 0, 1)
			local gain = (riderMove.VectorVelocity - riderRoot.AssemblyLinearVelocity) * flat
			local hardest = riderMove.MaxAxesForce.X / riderRoot.AssemblyMass * FRAME
			if gain.Magnitude > hardest then
				gain = gain.Unit * hardest
			end
			riderRoot.AssemblyLinearVelocity = riderRoot.AssemblyLinearVelocity * flat
				+ gain
				+ riderMove.VectorVelocity * Vector3.yAxis
			riderRoot.Position += riderRoot.AssemblyLinearVelocity * FRAME
			local was = riderRoot.CFrame.Rotation
			riderRoot.CFrame = CFrame.new(riderRoot.Position)
				* (if angle > 1e-6 then CFrame.fromAxisAngle(axis, speed * FRAME) else CFrame.identity)
				* was
			if frame < 60 then
				continue
			end
			-- In Studio, on 2026-12-22, a device that only watched never put the wheels down on a hill.
			assert(Watching.grounded(rider, riderRoot), `Others see the {kind} on {name} in the air`)
			for _, block in blocks do
				if Parts.list[block.Name].kind ~= "Movement" then
					continue
				end
				local gap = math.huge
				for step = -4, 4 do
					local z = step / 4 * (if kind == "tank" then 0.5 else 0.35)
					local y = if kind == "tank" then -0.5 else -math.sqrt(0.25 - z * z)
					for x = -0.5, 0.5, 0.5 do
						local rim = block.CFrame * (Vector3.new(x, y, z) * block.Size)
						gap = math.min(gap, rim.Y - height(rim.X, rim.Z))
					end
				end
				least, most = math.min(least, gap), math.max(most, gap)
			end
		end
		riderRoot.Position += Vector3.yAxis * 30
		riderRoot.CFrame += Vector3.yAxis * 30
		assert(not Watching.grounded(rider, riderRoot), `Others see the {kind} over {name} on the ground`)
		assert(least > 0, `The {kind} on {name} scraped the ground, {-least} studs deep`)
		-- As far as the models of its wheels and tracks reach down, which is 60% of their height.
		local reach = 0.6 * (if kind == "tank" then 20 else 24)
		assert(most < reach, `A wheel or track of the {kind} on {name} hung {most} studs over the ground`)
	end
end
-- On a bridge 58 studs wide the wheels of a car stand on it, but its corners are past the edges. In Studio, on
-- 2026-12-22, a device that only watched took it for flying and kept the wheels 1 stud up.
land = function(x)
	return if math.abs(x) <= 29 then 0 else -500
end
do
	local numbers = MechStats.of(BotBuilds.list[3])
	local low, high = numbers.feetLow, numbers.feetHigh
	assert(low.x < -29 and high.x > 29, "The corners of this car should be past the edges")
	local parked: any, parkedRoot: any, _, parkedStats = mechWith(0, 0)
	parkedStats.Steer, parkedStats.Height = numbers.steer, numbers.height
	parkedStats.FeetLow, parkedStats.FeetHigh = Vector3.new(low.x, low.y, low.z), Vector3.new(high.x, high.y, high.z)
	for lift, isOn in { [1] = true, [31] = false } do
		parkedRoot.Position = Vector3.new(0, numbers.height + lift, 0)
		parkedRoot.CFrame = CFrame.new(parkedRoot.Position)
		local seen = Watching.grounded(parked, parkedRoot)
		assert(seen == isOn, `Others see a car {lift} studs over a narrow bridge as on the ground: {seen}`)
	end
end
-- A car or a tank that backs off a steep slope onto flat ground lies flat again. Its front wheels stayed in the air for good,
-- because the ground under them was out of reach (Studio, 2026-12-25). The slope of 50 degrees ends at 0.
land = function(_, z)
	return math.max(-z, 0) * math.tan(math.rad(50))
end
for index, kind in { [3] = "car", [4] = "tank" } do
	for _, half in { 30, 80 } do
		local numbers = MechStats.of(BotBuilds.list[index])
		local low, high = numbers.feetLow, numbers.feetHigh
		local backer: any, backerRoot: any, backerMove, backerStats = mechWith(0, 0)
		backerStats.Steer, backerStats.Height = numbers.steer, numbers.height
		backerStats.FeetLow, backerStats.FeetHigh = Vector3.new(low.x, low.y, -half), Vector3.new(high.x, high.y, half)
		backerRoot.Position = Vector3.new(0, numbers.height + 1, half + 40)
		local least = 1
		for frame = 1, 300 do
			MechDrive.step(backer, Vector3.zero, FRAME, north)
			local along = if frame <= 40 + 1.3 * half then -1 else 4
			backerRoot.Position += Vector3.new(0, backerMove.VectorVelocity.Y * FRAME, along)
			backerRoot.CFrame = CFrame.new(backerRoot.Position) * fallFace(backer).Rotation
			least = math.min(least, fallFace(backer).UpVector.Y)
		end
		local lean = math.deg(math.acos(math.min(fallFace(backer).UpVector.Y, 1)))
		assert(least < math.cos(math.rad(30)), `The {kind} never leaned along the slope`)
		assert(lean < 0.5, `On flat ground a {kind} {2 * half} studs long still leans {lean} degrees`)
	end
end
land = nil

-- A car that drives off the end of a ramp keeps rising as fast as the ramp took it up, so it jumps. Legs only make a hop.
do
	local numbers = MechStats.of(BotBuilds.list[3])
	local jumper: any, jumperRoot: any, _, jumperStats = mechWith(0, 0)
	jumperStats.Steer, jumperStats.Height = numbers.steer, numbers.height
	jumperRoot.AssemblyLinearVelocity = Vector3.new(0, 84, -280)
	for _, reach in { 60, -500 } do
		land = function(_, z)
			return if reach == 60 then -0.3 * z else reach
		end
		for frame = 1, if reach == 60 then reach else 1 do
			if reach == 60 then
				jumperRoot.Position = Vector3.new(0, numbers.height + 5, 0) + Vector3.new(0, 0.3, -1) * frame
				jumperRoot.CFrame = CFrame.new(jumperRoot.Position)
			end
			MechDrive.step(jumper, north, FRAME, north)
		end
	end
	local rise = jumperRoot.AssemblyLinearVelocity.Y
	assert(rise > 80, `A car leaves a ramp of 30% at 280 studs a second rising only {rise}`)
end
land = nil
local walker, walkerRoot = mechWith(0, 0)
walkerRoot.AssemblyLinearVelocity = Vector3.new(0, 0, -275)
walkerRoot.AssemblyAngularVelocity = Vector3.new(0, 2, 0)
for _ = 1, 30 do
	MechDrive.step(walker, Vector3.zero, FRAME)
end
assert(MechDrive.tipWait(walker) == nil and fallFace(walker).UpVector.Y > 0.999, "Legs don't lean in a turn")

-- A bot decides for itself to get up. This runs the real decisions of Bots and BotBrain with the real movement: it walks
-- toward an enemy, a hit knocks it over, and once the 3 second wait is over it rights itself and walks on.
local clock, tickBots = 0, nil
local function none() end
local function never(): boolean
	return false
end
local Bots = luau.load(fs.readFile("src/server/Bots.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return if name == "RunService"
					then {
						PreSimulation = {
							Connect = function(_, each)
								tickBots = each
							end,
						},
					}
					else {
						Shared = {
							Aim = require("../src/shared/Aim"),
							Flight = require("../src/shared/Flight"),
							MechDrive = MechDrive,
							Pace = Pace,
							Parts = { list = {} },
							WeaponPick = {},
						},
					}
			end,
		},
		script = {
			Parent = {
				BotBrain = require("../src/server/BotBrain"),
				ArenaWays = { toward = never, forget = never },
				Detour = { needed = never },
				Remotes = { Fire = {} },
				-- No circle closes here.
				ArenaStorm = {
					way = none,
					holds = function()
						return true
					end,
				},
				MechHealth = {
					hitSince = never,
					condition = function()
						return 1
					end,
				},
				Weapons = { release = none },
			},
		},
		require = function(module)
			return module
		end,
		os = {
			clock = function()
				return clock
			end,
		},
		workspace = { Raycast = none },
		RaycastParams = environment.RaycastParams,
		Enum = environment.Enum,
		Random = {
			new = function()
				return {
					NextNumber = function()
						return 0
					end,
				}
			end,
		},
		Vector3 = Vector3,
	},
})()
local function noParts()
	return {}
end
local bot: any, botRoot, botMove = mechWith(0, 0)
local function watch(seconds: number)
	for _ = 1, math.round(seconds / FRAME) do
		clock += FRAME
		tickBots(FRAME)
		botRoot.Position += botMove.VectorVelocity * Vector3.new(1, 0, 1) * FRAME
		botRoot.CFrame = CFrame.new(botRoot.Position)
	end
end
local enemy: any, enemyRoot = mechWith(0, 0)
enemyRoot.Position += Vector3.new(0, 0, -1000)
botRoot.SetNetworkOwner = none
bot.GetChildren, enemy.GetChildren = noParts, noParts
bot.Destroying = { Once = none }
Bots.add(bot, { miss = 0, reaction = 0 }, function()
	return { bot, enemy }
end)
watch(1)
assert(math.abs(botMove.VectorVelocity.Z + 150) < 1e-3, "The bot walks toward the enemy")
MechDrive.tip(bot, Vector3.xAxis, 0.65, false)
watch(2.5)
assert(MechDrive.tipWait(bot) ~= nil, "The hit knocks the bot over, and it can't get up before a player could")
assert(botMove.VectorVelocity == Vector3.zero, "It can't walk while it lies there")
watch(4)
assert(MechDrive.tipWait(bot) == nil, "A bot gets up by itself once the wait is over")
assert(
	math.abs(botMove.VectorVelocity.Z + 150) < 1e-3,
	"It walks on toward the enemy, not backward as if it were stuck"
)

-- Rotors and wings (Justin, 2026-12-24), at the 2.5 times faster pace. A mech on nothing but them floats 8 studs up.
local function flyer(air: number, lift: number, glides: boolean?)
	local mech, root, move, stats = mechWith(0, 0)
	stats.AirSpeed, stats.Speed, stats.Fly = air, air, lift
	stats.Glides, stats.HoverGap = glides == true, 8
	return mech, root, move, stats
end
-- Runs it for `seconds` with keys held, moving along the ground too. It can't go under the ground.
local function pilotFor(mech, root, move, seconds: number, way: Vector3, jump: boolean, sink: boolean, look: Vector3?)
	for _ = 1, math.round(seconds / FRAME) do
		MechDrive.step(mech, way, FRAME, nil, jump, sink, look)
		for _ = 1, math.round(FRAME / TICK) do
			local fallen = root.AssemblyLinearVelocity.Y - GRAVITY * TICK
			local most = move.MaxAxesForce.Y / root.AssemblyMass * TICK
			local speed = fallen + math.clamp(move.VectorVelocity.Y - fallen, -most, most)
			local at = root.Position + Vector3.new(0, speed * TICK, 0)
			if at.Y < HEIGHT and speed < 0 then
				at, speed = Vector3.new(at.X, HEIGHT, at.Z), 0
			end
			root.AssemblyLinearVelocity = Vector3.new(0, speed, 0)
			root.Position = at
			root.CFrame = CFrame.new(at)
		end
	end
end
-- How far its lowest point is over the ground.
local function over(root): number
	return root.Position.Y - HEIGHT
end
local still = Vector3.zero
local function looking(degrees: number): Vector3
	return Vector3.new(0, math.sin(math.rad(degrees)), -math.cos(math.rad(degrees)))
end
local function isGoing(move, x: number, y: number, z: number): boolean
	return (move.VectorVelocity - Vector3.new(x, y, z)).Magnitude < 0.05
end

local rotor, rotorRoot, rotorMove = flyer(220, 100)
pilotFor(rotor, rotorRoot, rotorMove, 2, still, false, false)
assert(math.abs(over(rotorRoot) - 9) < 0.5, `It floats {over(rotorRoot)} studs up, not 8 plus the usual 1`)
assert(not MechDrive.isFlying(rotor), "A floating mech isn't flying")
-- It takes off at once, and the key doesn't change the gap.
pilotFor(rotor, rotorRoot, rotorMove, FRAME, still, true, false)
assert(MechDrive.isFlying(rotor), "A mech without a jump takes off without a wait")
assert(MechDrive.hoverGap(rotor) == 8, "The jump key doesn't change the gap")
pilotFor(rotor, rotorRoot, rotorMove, 2, still, true, false)
local high = over(rotorRoot)
assert(high > 150 and high < 250, `It rose {high} studs in 2 seconds at 100 a second`)
pilotFor(rotor, rotorRoot, rotorMove, 1, still, false, false)
high = over(rotorRoot)
pilotFor(rotor, rotorRoot, rotorMove, 2, still, false, false)
assert(MechDrive.isFlying(rotor) and math.abs(over(rotorRoot) - high) < 0.5, "It holds its height")
-- Without wings it keeps level however its pilot looks.
pilotFor(rotor, rotorRoot, rotorMove, FRAME, looking(0), false, false, looking(45))
assert(isGoing(rotorMove, 0, 0, -220), `It flew at {rotorMove.VectorVelocity}, not level at 220`)
pilotFor(rotor, rotorRoot, rotorMove, 4, still, false, true)
assert(not MechDrive.isFlying(rotor) and math.abs(over(rotorRoot) - 9) < 0.5, "It lands and floats at 8 again")
assert(MechDrive.hoverGap(rotor) == 8, "The sink key doesn't change the gap")

-- Legs with a rotor stand on the ground. A tap only jumps, and holding the key takes off.
local hybrid, hybridRoot, hybridMove, hybridStats = mechWith(math.sqrt(2 * GRAVITY * 20), 0)
hybridStats.AirSpeed, hybridStats.Fly = 287.5, 100
pilotFor(hybrid, hybridRoot, hybridMove, 0.1, still, true, false)
assert(not MechDrive.isFlying(hybrid), "A short press is only a jump")
pilotFor(hybrid, hybridRoot, hybridMove, 3, still, false, false)
assert(not MechDrive.isFlying(hybrid) and math.abs(over(hybridRoot) - 1) < 0.5, "It stands on its legs again")
local ahead = Vector3.new(0, 0, -1)
pilotFor(hybrid, hybridRoot, hybridMove, FRAME, ahead, false, false)
assert(isGoing(hybridMove, 0, hybridMove.VectorVelocity.Y, -150), "On the ground it walks at its legs' speed")
pilotFor(hybrid, hybridRoot, hybridMove, 2, still, true, false)
assert(MechDrive.isFlying(hybrid) and over(hybridRoot) > 50, "Holding jump takes off with the rotor")
pilotFor(hybrid, hybridRoot, hybridMove, FRAME, ahead, false, false)
assert(isGoing(hybridMove, 0, 0, -287.5), `In the air it went at {hybridMove.VectorVelocity}, not 287.5`)
-- A mech that only flies on thrusters keeps its ground speed in the air.
local rocket, rocketRoot, rocketMove, rocketStats = mechWith(50, 0)
rocketStats.Fly = 100
pilotFor(rocket, rocketRoot, rocketMove, 2, still, true, false)
pilotFor(rocket, rocketRoot, rocketMove, FRAME, ahead, false, false)
assert(MechDrive.isFlying(rocket) and isGoing(rocketMove, 0, 0, -150), "A thruster flyer keeps its ground speed")
-- Wheels with a rotor drive like a car on the ground, but go any way in the air.
local car, carRoot, carMove, carStats = mechWith(0, 0)
carStats.Steer, carStats.AirSpeed, carStats.Fly = "car", 220, 100
pilotFor(car, carRoot, carMove, 2, still, true, false)
pilotFor(car, carRoot, carMove, FRAME, Vector3.new(1, 0, 0), false, false)
assert(isGoing(carMove, 220, 0, 0), "In the air nothing grips, so it goes sideways")

-- Wings fly where their pilot looks.
local wing, wingRoot, wingMove = flyer(287.5, 100, true)
local function cruise(way: Vector3, look: Vector3, jump: boolean?, sink: boolean?)
	pilotFor(wing, wingRoot, wingMove, FRAME, way, jump == true, sink == true, look)
end
pilotFor(wing, wingRoot, wingMove, 3, still, true, false, looking(0))
local start = over(wingRoot)
-- Forward and 30 degrees up: along the view at full speed.
cruise(ahead, looking(30))
local across = math.cos(math.rad(30)) * 287.5
assert(isGoing(wingMove, 0, 143.75, -across), `Looking 30 degrees up it went at {wingMove.VectorVelocity}`)
pilotFor(wing, wingRoot, wingMove, 1, ahead, false, false, looking(30))
assert(over(wingRoot) > start + 112, "It climbs along the view")
-- Steeper, it would climb faster than 150, so it slows down along the view.
cruise(ahead, looking(60))
assert(isGoing(wingMove, 0, 150, -150 / math.tan(math.rad(60))), `Looking 60 up: {wingMove.VectorVelocity}`)
cruise(ahead, looking(-30))
assert(isGoing(wingMove, 0, -143.75, -across), `Looking 30 degrees down it went at {wingMove.VectorVelocity}`)
cruise(ahead, looking(-40))
assert(
	math.abs(wingMove.VectorVelocity.Y + 287.5 * math.sin(math.rad(40))) < 0.05,
	"A dive under 200 is along the view"
)
-- Steeper, a fast wing would dive faster than any mech falls, 200 studs a second, so it slows down along the view.
local fast, fastRoot, fastMove = flyer(345, 100, true)
pilotFor(fast, fastRoot, fastMove, 3, still, true, false)
pilotFor(fast, fastRoot, fastMove, FRAME, ahead, false, false, looking(-80))
assert(math.abs(fastMove.VectorVelocity.Y + 200) < 0.05, `A steep dive went at {fastMove.VectorVelocity}`)
-- No direction: it brakes and hovers, wherever the pilot looks.
cruise(still, looking(45))
assert(isGoing(wingMove, 0, 0, 0), `With no direction held it went at {wingMove.VectorVelocity}`)
assert(wingMove.MaxAxesForce.X > 0, "It brakes in the air")
cruise(Vector3.new(1, 0, 0), looking(45))
assert(isGoing(wingMove, 143.75, 0, 0), `Sideways it went at {wingMove.VectorVelocity}, not half speed`)
cruise(-ahead, looking(45))
assert(isGoing(wingMove, 0, 0, 143.75), `Backward it went at {wingMove.VectorVelocity}, not level at half speed`)
-- Jump and sink win over the view.
cruise(ahead, looking(-30), true)
assert(isGoing(wingMove, 0, 100, -287.5), `Jump held, looking down: {wingMove.VectorVelocity}`)
cruise(ahead, looking(30), false, true)
assert(isGoing(wingMove, 0, -150, -287.5), `Sink held, looking up: {wingMove.VectorVelocity}`)
-- The ceiling still holds.
local ceiling, ceilingRoot, ceilingMove, ceilingStats = flyer(287.5, 100, true)
ceilingStats.Ceiling = 200
pilotFor(ceiling, ceilingRoot, ceilingMove, 2, still, true, false)
pilotFor(ceiling, ceilingRoot, ceilingMove, 6, ahead, false, false, looking(45))
assert(over(ceilingRoot) <= 201 and over(ceilingRoot) > 150, `It climbed to {over(ceilingRoot)} under a ceiling of 200`)
-- Diving into the ground just lands it.
pilotFor(wing, wingRoot, wingMove, 8, ahead, false, false, looking(-45))
assert(not MechDrive.isFlying(wing) and math.abs(over(wingRoot) - 9) < 1, `It landed {over(wingRoot)} studs up`)

-- What is left after a fight can't carry it: it sinks, however its pilot looks.
local hurt, hurtRoot, hurtMove, hurtStats = flyer(287.5, 100, true)
pilotFor(hurt, hurtRoot, hurtMove, 3, still, true, false)
start = over(hurtRoot)
hurtStats.Fly = 30
-- It still has the speed of its climb, so it takes a moment to come down.
pilotFor(hurt, hurtRoot, hurtMove, 2, ahead, false, false, looking(45))
assert(over(hurtRoot) < start - 20, "A mech that is too heavy sinks")

print("ok: rotors and wings float at 8, take off at once, fly at their own speed, and wings fly along the view")

-- Thrusters that push up, as Justin decided on 2026-12-24 and DESIGN.md has it. A mech rises 2.5
-- times as fast as its thrust alone would lift it, and jumps at 4 times that thrust, up to 140 studs a second.
do
	local function flyer(lift: number)
		local it, itsRoot, itsMove, stats = mechWith(math.min(4 * lift / 2.5, 140), 0)
		stats.Fly = lift
		return it, itsRoot, itsMove, stats
	end
	local function feet(itsRoot): number
		return itsRoot.Position.Y - HEIGHT - 1
	end
	local function put(itsRoot, high: number, speed: number)
		itsRoot.Position = Vector3.new(0, HEIGHT + 1 + high, 0)
		itsRoot.CFrame = CFrame.new(itsRoot.Position)
		itsRoot.AssemblyLinearVelocity = Vector3.new(0, speed, 0)
	end
	local function speedOf(itsRoot): number
		return itsRoot.AssemblyLinearVelocity.Y
	end

	-- Holding jump rises at its lift, letting go holds the height, and sink takes it down at 150 until it lands.
	for _, lift in { 50, 75, 150 } do
		for _, frame in { 1 / 60, 1 / 15 } do
			local it, itsRoot, itsMove = flyer(lift)
			run(it, itsRoot, itsMove, 8, true, frame)
			assert(MechDrive.isFlying(it), `A lift of {lift} should take off`)
			assert(math.abs(speedOf(itsRoot) - lift) < 1, `With a lift of {lift} it rises at {speedOf(itsRoot)}`)
			run(it, itsRoot, itsMove, 2, false, frame)
			local high = feet(itsRoot)
			run(it, itsRoot, itsMove, 10, false, frame)
			assert(MechDrive.isFlying(it) and high > 100, `It should still fly, {high} studs up`)
			assert(
				math.abs(feet(itsRoot) - high) < 1,
				`It went from {high} to {feet(itsRoot)} while holding its height`
			)
			run(it, itsRoot, itsMove, 1, false, frame, true)
			assert(math.abs(speedOf(itsRoot) + 150) < 1, `It sinks at {-speedOf(itsRoot)}`)
			run(it, itsRoot, itsMove, high / 150 + 1, false, frame, true)
			assert(not MechDrive.isFlying(it) and math.abs(feet(itsRoot)) < 1, `It should land, {feet(itsRoot)} up`)
			-- A second press after landing works.
			run(it, itsRoot, itsMove, 0.5, false, frame)
			run(it, itsRoot, itsMove, 4, true, frame)
			assert(MechDrive.isFlying(it) and feet(itsRoot) > lift * 2, "It should take off again")
		end
	end

	-- Legs don't crouch in the air. Once sink has landed them they may, and they stand again when it is let go.
	local kneeler, kneelRoot, kneelMove, kneelStats = flyer(75)
	kneelStats.CanCrouch = true
	run(kneeler, kneelRoot, kneelMove, 4, true)
	run(kneeler, kneelRoot, kneelMove, 1, false)
	local way = Vector3.new(0, 0, -1)
	for _ = 1, 30 do
		MechDrive.step(kneeler, way, FRAME, way, false, true)
		assert(MechDrive.crouchDepth(kneeler) == 0, "It crouches in the air")
		assert(math.abs(kneelMove.VectorVelocity.Z + 150) < 1e-6, "It steers at its full speed while it sinks")
	end
	run(kneeler, kneelRoot, kneelMove, 8, false, nil, true)
	assert(not MechDrive.isFlying(kneeler), "Sink should land it")
	run(kneeler, kneelRoot, kneelMove, 1, false)
	assert(MechDrive.crouchDepth(kneeler) == 0, "It should stand again")
	assert(math.abs(feet(kneelRoot)) < 1, `It stands {feet(kneelRoot)} studs over the ground`)

	-- A tap of jump under a quarter of a second is only a jump, and a longer hold flies.
	for _, lift in { 50, 75, 150 } do
		local plain, plainRoot, plainMove = mechWith(math.min(4 * lift / 2.5, 140), 0)
		local high, air = run(plain, plainRoot, plainMove, 0.2, true)
		local later, more = run(plain, plainRoot, plainMove, 4, false)
		local it, itsRoot, itsMove = flyer(lift)
		local tapped, taken = run(it, itsRoot, itsMove, 0.2, true)
		local after, rest = run(it, itsRoot, itsMove, 4, false)
		assert(not MechDrive.isFlying(it), `A tap with a lift of {lift} flew`)
		assert(math.abs(math.max(tapped, after) - math.max(high, later)) < 0.1, "A tap should jump as high as ever")
		assert(math.abs(taken + rest - air - more) < 0.05 and math.abs(feet(itsRoot)) < 1, "A tap should land again")
		run(it, itsRoot, itsMove, 0.3, true)
		assert(MechDrive.isFlying(it), `Holding jump for 0.3 seconds with a lift of {lift} should fly`)
	end

	-- Pressing jump in the air catches a falling mech, however short the press.
	local faller, fallRoot, fallMove = flyer(75)
	put(fallRoot, 1000, 0)
	run(faller, fallRoot, fallMove, 2, false)
	assert(not MechDrive.isFlying(faller) and speedOf(fallRoot) < -150, "Nothing should carry it yet")
	run(faller, fallRoot, fallMove, FRAME, true)
	run(faller, fallRoot, fallMove, 2, false)
	local caught = feet(fallRoot)
	run(faller, fallRoot, fallMove, 3, false)
	assert(MechDrive.isFlying(faller) and caught > 100, "A press should catch it")
	assert(math.abs(feet(fallRoot) - caught) < 1, "A caught mech holds its height")

	-- Thrusters that are lost in the air drop it, also when some come back.
	local loser, loseRoot, loseMove, loseStats = flyer(75)
	put(loseRoot, 1000, 0)
	run(loser, loseRoot, loseMove, 1, true)
	loseStats.Fly = 0
	run(loser, loseRoot, loseMove, 2, false)
	assert(not MechDrive.isFlying(loser) and speedOf(loseRoot) < -190, `Without thrusters: {speedOf(loseRoot)}`)
	loseStats.Fly = 75
	run(loser, loseRoot, loseMove, 0.5, false)
	assert(speedOf(loseRoot) < -190, "It only catches itself when jump is pressed")

	-- A lift under 50 is too heavy: it can't take off.
	for _, lift in { 2.5, 25, 49.9 } do
		local it, itsRoot, itsMove = flyer(lift)
		local plain, plainRoot, plainMove = mechWith(math.min(4 * lift / 2.5, 140), 0)
		local jumped = run(plain, plainRoot, plainMove, 3, true)
		local high = run(it, itsRoot, itsMove, 3, true)
		assert(high <= jumped + 0.5, `With a lift of {lift} it got {high} studs up, and a jump is {jumped}`)
		run(it, itsRoot, itsMove, 3, true)
		assert(math.abs(feet(itsRoot)) < 1 and not MechDrive.isFlying(it), `It should be on the ground with {lift}`)
	end
	-- In the air it sinks, more slowly the more lift it has, and never as fast as a fall, which is 200.
	local faster = 200
	for _, lift in { 2.5, 12.5, 25, 37.5, 49.9 } do
		local it, itsRoot, itsMove, stats = flyer(75)
		put(itsRoot, 1000, 0)
		run(it, itsRoot, itsMove, 1, true)
		stats.Fly = lift
		run(it, itsRoot, itsMove, 2, false)
		local drop = -speedOf(itsRoot)
		assert(MechDrive.isFlying(it) and drop > 0 and drop < faster, `With a lift of {lift} it sinks at {drop}`)
		run(it, itsRoot, itsMove, 1, true)
		assert(math.abs(-speedOf(itsRoot) - drop) < 1, "Jump doesn't stop a mech that is too heavy")
		faster = drop
		run(it, itsRoot, itsMove, 1000 / drop + 1, false)
		assert(not MechDrive.isFlying(it) and math.abs(feet(itsRoot)) < 1, "It should come down to the ground")
	end

	-- Under a roof it flies on at close to its speed of 150 while jump is held, and stays up there. Past the edge it rises
	-- as before. In Studio a flyer moved less than 4 studs in 12 seconds under one.
	-- Flies `it` toward negative Z for `seconds` with jump held, under a roof that rubs with `rub`, is ROOF studs up over
	-- 0 and rises `slope` studs for each stud toward negative Z, until `edge` studs that way. Returns the furthest that the
	-- body got from the roof in that time.
	-- A mech that is pressed onto a real roof shakes: in Studio on 2026-12-27 its speed up jumped by about 7 studs a second
	-- from frame to frame, and it got no higher. MechDrive sees that shaking here too.
	local ROOF = 1000
	local function glide(it, itsRoot, itsMove, seconds: number, frame: number, rub: number, slope: number, edge: number)
		local steep, furthest = math.sqrt(1 + slope ^ 2), 0
		local isPressed = false
		for tick = 1, math.round(seconds / frame) do
			local speed, spot = itsRoot.AssemblyLinearVelocity, itsRoot.Position
			if isPressed then
				local shake = if tick % 2 == 0 then 1 else -1
				itsRoot.AssemblyLinearVelocity += Vector3.yAxis * shake * 3.5
				itsRoot.Position += Vector3.yAxis * shake * 0.05
			end
			MechDrive.step(it, Vector3.new(0, 0, -1), frame, nil, true)
			itsRoot.AssemblyLinearVelocity, itsRoot.Position = speed, spot
			for _ = 1, math.round(frame / TICK) do
				local now, at = itsRoot.AssemblyLinearVelocity, itsRoot.Position
				local most = itsMove.MaxAxesForce / itsRoot.AssemblyMass * TICK
				local goal = itsMove.VectorVelocity
				local up = now.Y - GRAVITY * TICK
				up += math.clamp(goal.Y - up, -most.Y, most.Y)
				local along = -now.Z + math.clamp(now.Z - goal.Z, -most.Z, most.Z)
				-- The front or the back of the body's top is 10 studs from its middle, 25 over it.
				local far = -at.Z
				local isUnder = far - 10 < edge
				local top = ROOF + slope * far - 10 * math.abs(slope) - 25
				local into = (up - slope * along) / steep
				isPressed = isUnder and at.Y >= top - 1e-3 and into > 0
				if isPressed then
					-- The roof takes the speed into it, and rubs as hard as the mech is pressed onto it.
					local slide = (along + slope * up) / steep
					slide -= math.clamp(slide, -into * rub, into * rub)
					along, up = slide / steep, slide * slope / steep
				end
				far += along * TICK
				local high = at.Y + up * TICK
				if isUnder then
					top = ROOF + slope * far - 10 * math.abs(slope) - 25
					high = math.min(high, top)
					furthest = math.max(furthest, top - high)
				end
				itsRoot.AssemblyLinearVelocity = Vector3.new(0, up, -along)
				itsRoot.Position = Vector3.new(0, high, -far)
				itsRoot.CFrame = CFrame.new(itsRoot.Position)
			end
		end
		return furthest
	end
	for _, lift in { 50, 75, 150 } do
		for _, frame in { 1 / 240, 1 / 60, 1 / 15 } do
			for _, rub in { 0.3, 0.5, 0.8 } do
				for _, slope in { 0, 0.15, -0.15 } do
					local name =
						`With a lift of {lift}, {1 / frame} frames a second, a rub of {rub} and a slope of {slope}`
					local it, itsRoot, itsMove = flyer(lift)
					put(itsRoot, ROOF - 25 - 10 * math.abs(slope) - HEIGHT - 1, 0)
					glide(it, itsRoot, itsMove, 2, frame, rub, slope, math.huge)
					local early = -itsRoot.AssemblyLinearVelocity.Z
					assert(early > 75, `{name} it flies at {early} 2 seconds after a standstill`)
					local from = itsRoot.Position.Z
					local gap = glide(it, itsRoot, itsMove, 10, frame, rub, slope, math.huge)
					local flown = from - itsRoot.Position.Z
					assert(flown > 1350, `{name} it flew {flown} studs in 10 seconds under a roof`)
					assert(gap < 1, `{name} it came {gap} studs off the roof`)
					assert(MechDrive.isFlying(it), `{name} it should still fly`)
					-- The roof ends right behind it now, so it soon rises at its lift again.
					local edge = -itsRoot.Position.Z - 10
					glide(it, itsRoot, itsMove, 0.8, frame, rub, slope, edge)
					assert(math.abs(speedOf(itsRoot) - lift) < 1, `{name} it rises at {speedOf(itsRoot)} past the edge`)
				end
			end
		end
	end

	-- It can't fly higher than 1,800 studs over the arena's floor, here at 0, and the lift fades over the last 100.
	for _, lift in { 50, 150 } do
		local it, itsRoot, itsMove, stats = flyer(lift)
		stats.Ceiling = 1800
		-- `run` counts from the 1 stud a mech rides over the ground, so its feet are 1 higher than it says.
		local high = run(it, itsRoot, itsMove, 1900 / lift + 30, true) + 1
		assert(high <= 1800 and high > 1790, `With a lift of {lift} it got {high} studs up`)
		-- Under the last 100 the lift is whole, halfway through them about half of it is left.
		for under, share in { [150] = 1, [50] = 0.5, [10] = 0.1 } do
			put(itsRoot, 1800 - under - 1, lift * share)
			run(it, itsRoot, itsMove, FRAME, true)
			assert(
				math.abs(itsMove.VectorVelocity.Y - lift * share) < 0.5,
				`{under} studs under the top it aims to rise at {itsMove.VectorVelocity.Y} with a lift of {lift}`
			)
		end
		-- Thrown over the top, it comes back down.
		put(itsRoot, 1849, 0)
		run(it, itsRoot, itsMove, 10, true)
		assert(feet(itsRoot) + 1 <= 1801, `It stayed {feet(itsRoot)} studs up`)
	end
end

print("ok: bots that get up, skating, jumps, hovering on legs and pads, landing, boosting and flying on thrusters")
