-- Flies a bot with the real code for the bots and movement. The physics are simple stand-ins: gravity, the force of
-- `Move`, and ground that is higher in places.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BotBuilds = require("../src/server/BotBuilds")
local MechStats = require("../src/shared/MechStats")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local FRAME, GRAVITY = 1 / 60, 196.2
-- Half as wide as the mech in this test.
local WIDE = 30

-- How high the ground is, which changes only along z. The bot goes toward minus z.
local ground = function(_z: number): number
	return 0
end
-- Something that hangs in the air, from `low` to `high` and between two places along z.
local hanging: { near: number, far: number, low: number, high: number }? = nil
local function isUnder(near: number, far: number): boolean
	return hanging ~= nil and near <= hanging.far and far >= hanging.near
end
-- The highest ground under a strip of z that a cast from `from` down to `to` hits. Like Roblox, it misses what it
-- starts inside of.
local function highest(near: number, far: number, from: number, to: number): number?
	local best: number? = nil
	for z = near, far, 5 do
		local at = ground(z)
		if at <= from and at >= to and (not best or at > best) then
			best = at
		end
	end
	if hanging and isUnder(near, far) and hanging.high <= from and hanging.high >= to then
		best = math.max(best or hanging.high, hanging.high)
	end
	return best
end

-- What the bot's `Random` gives.
local roll = 0
local ticks: { (number) -> () } = {}
local function none() end
-- What the ground is part of: no mech.
local GROUND = {
	FindFirstAncestorWhichIsA = function() end,
}
local environment: { [string]: any } = {
	typeof = function(value): string
		return if type(value) == "userdata" then "Vector3" else type(value)
	end,
	workspace = {
		Gravity = GRAVITY,
		FindFirstChild = none,
		Raycast = function(_, from, way)
			if way.X ~= 0 or way.Z ~= 0 then
				-- Its enemy is out of sight, so it only heads there.
				return {
					Instance = {
						IsDescendantOf = function()
							return false
						end,
					},
				}
			end
			local at = highest(from.Z, from.Z, from.Y, from.Y + way.Y)
			return if at then { Position = Vector3.new(from.X, at, from.Z), Instance = GROUND } else nil
		end,
		Blockcast = function(_, start, size, way)
			local half = (math.abs(start.RightVector.Z) * size.X + math.abs(start.LookVector.Z) * size.Z) / 2
			local from = start.Position
			if way.Y >= 0 then
				local isHit = hanging
					and isUnder(from.Z - half, from.Z + half)
					and hanging.low >= from.Y
					and hanging.low <= from.Y + way.Y
				return if hanging and isHit then { Distance = hanging.low - from.Y } else nil
			end
			local at = highest(from.Z - half, from.Z + half, from.Y, from.Y + way.Y)
			return if at
				then { Position = Vector3.new(from.X, at, from.Z), Distance = from.Y - at, Instance = GROUND }
				else nil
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
	os = {
		clock = function()
			return 0
		end,
	},
	Random = {
		new = function()
			return {
				NextNumber = function()
					return roll
				end,
				NextInteger = function(_, low)
					return low
				end,
			}
		end,
	},
}
local function load(path: string, extra: { [string]: any }): any
	local all = table.clone(environment)
	for name, value in extra do
		all[name] = value
	end
	return luau.load(fs.readFile(path), { environment = all })()
end

local Flight = require("../src/shared/Flight")
local modules: { [string]: any } = {
	["./Boost"] = require("../src/shared/Boost"),
	["./Climb"] = require("../src/shared/Climb"),
	["./Flight"] = Flight,
	["./Pace"] = require("../src/shared/Pace"),
	["./Parts"] = require("../src/shared/Parts"),
	["./Steering"] = require("../src/shared/Steering"),
	["./Tipping"] = load("src/shared/Tipping.luau", {
		require = function()
			return require("../src/shared/Pace")
		end,
	}),
}
local MechDrive = load("src/shared/MechDrive.luau", {
	require = function(name)
		return assert(modules[name], name)
	end,
})
local services: { [string]: any } = {
	ReplicatedStorage = {
		Shared = {
			Aim = require("../src/shared/Aim"),
			Boost = require("../src/shared/Boost"),
			Flight = Flight,
			MechDrive = MechDrive,
			Pace = require("../src/shared/Pace"),
			Parts = require("../src/shared/Parts"),
			WeaponPick = {},
		},
	},
	RunService = {
		PreSimulation = {
			Connect = function(_, run)
				table.insert(ticks, run)
			end,
		},
	},
}
-- Where the way around the ridges and wrecks of the arena goes next, for a bot on the ground.
local around: Vector3? = nil
local siblings: { [string]: any } = {
	ArenaWays = {
		toward = function()
			return around
		end,
		forget = none,
	},
	BotBrain = require("../src/server/BotBrain"),
	Detour = {
		needed = none,
		isClear = function()
			return true
		end,
		start = none,
	},
	Dome = { model = none },
	-- No closing circle here.
	ArenaStorm = {
		way = none,
		holds = function()
			return true
		end,
	},
	Remotes = { Fire = {} },
	MechHealth = {
		hitSince = none,
		condition = function()
			return 1
		end,
	},
	Weapons = { release = none },
}
local Bots = load("src/server/Bots.luau", {
	game = {
		GetService = function(_, service)
			return services[service]
		end,
	},
	script = { Parent = siblings },
	require = function(module)
		return module
	end,
})

-- The bots' own flying build.
local stats
for _, build in BotBuilds.list do
	local found = MechStats.of(build)
	if found.fly > 0 then
		stats = found
		break
	end
end
assert(stats, "No bot flies")

local function thing(class: string): any
	return {
		IsA = function(_, asked: string)
			return asked == class
		end,
	}
end

-- A mech with that build's numbers, standing at the start and looking toward minus z. `told` counts how often the
-- server changed whether it shows flames.
local function newMech(): any
	local move, face = thing("LinearVelocity"), thing("AlignOrientation")
	move.VectorVelocity = Vector3.zero
	face.CFrame = CFrame.lookAlong(Vector3.zero, -Vector3.zAxis)
	face.MaxAngularVelocity = 0
	local position = Vector3.new(0, stats.height + 1, 0)
	local root: any = {
		Anchored = false,
		AssemblyMass = 1000,
		AssemblyLinearVelocity = Vector3.zero,
		AssemblyAngularVelocity = Vector3.zero,
		Position = position,
		CFrame = CFrame.new(position),
		SetNetworkOwner = none,
		FindFirstChild = function(_, name: string)
			return if name == "Move" then move elseif name == "Face" then face else nil
		end,
	}
	local attributes: { [string]: any } = {
		Height = stats.height,
		HoverGap = 0,
		AirSpeed = 0,
		FeetLow = Vector3.new(-10, -stats.height, -10),
		FeetHigh = Vector3.new(10, 0, 10),
		BodyLow = Vector3.new(-10, -10, -10),
		BodyHigh = Vector3.new(10, 10, 10),
		Speed = stats.speed,
		TurnRate = stats.turnRate,
		Steer = stats.steer,
		Balance = 1,
		Climb = 1,
		Push = Vector3.zero,
		Hold = stats.hold,
		Heft = stats.heft,
		Fly = stats.fly,
		Float = 0,
		Jump = stats.jump,
		Spin = 0,
		SkateSpeed = 0,
	}
	local mech: any = {
		PrimaryPart = root,
		Parent = "Mechs",
		Destroying = { Once = none },
		told = 0,
		GetChildren = function()
			return {}
		end,
		GetExtentsSize = function()
			return Vector3.new(WIDE * 2, stats.height, WIDE * 2)
		end,
		GetAttribute = function(_, name)
			return attributes[name]
		end,
	}
	function mech.SetAttribute(_, name, value)
		mech.told += if name == "Lifting" then 1 else 0
		attributes[name] = value
	end
	return mech
end

local function feet(mech): number
	return mech.PrimaryPart.Position.Y - stats.height
end

-- What one frame of physics does to a mech.
local function physics(mech)
	local root = mech.PrimaryPart
	local move = root:FindFirstChild("Move")
	local velocity = root.AssemblyLinearVelocity - Vector3.yAxis * GRAVITY * FRAME
	local wanted, force = move.VectorVelocity, move.MaxAxesForce
	local function toward(speed: number, goal: number, most: number): number
		local step = most / root.AssemblyMass * FRAME
		return speed + math.clamp(goal - speed, -step, step)
	end
	velocity = Vector3.new(
		toward(velocity.X, wanted.X, force.X),
		toward(velocity.Y, wanted.Y, force.Y),
		toward(velocity.Z, wanted.Z, force.Z)
	)
	local position = root.Position + velocity * FRAME
	local floor = ground(position.Z)
	if position.Y - stats.height < floor then
		position = Vector3.new(position.X, floor + stats.height, position.Z)
		velocity = Vector3.new(velocity.X, math.max(velocity.Y, 0), velocity.Z)
	end
	-- Its top ends as far over its middle as its feet are under it.
	local top = position.Y + stats.height
	if hanging and isUnder(position.Z - WIDE, position.Z + WIDE) and top > hanging.low and position.Y < hanging.low then
		position = Vector3.new(position.X, hanging.low - stats.height, position.Z)
		velocity = Vector3.new(velocity.X, math.min(velocity.Y, 0), velocity.Z)
	end
	root.Position, root.AssemblyLinearVelocity = position, velocity
	root.CFrame = CFrame.new(position)
end

-- One frame: the bot thinks and drives, and then the physics move it.
local function frame(mech)
	for _, tick in ticks do
		tick(FRAME)
	end
	physics(mech)
end

local function run(mech, seconds: number)
	for _ = 1, math.round(seconds / FRAME) do
		frame(mech)
	end
end

-- Puts a bot in a fight against an enemy far ahead. `height` is what `Random` gives for it, from 0 to 1.
local function fight(height: number, walks: boolean?): any
	local mech, enemy = newMech(), newMech()
	enemy.PrimaryPart.Position = Vector3.new(0, stats.height, -100000)
	roll = height
	Bots.add(mech, { miss = 0, reaction = math.huge }, function()
		return { mech, enemy }
	end, false, walks)
	return mech
end

-- The loop drives every bot there is, so this one stops.
local function retire(mech)
	mech.Parent, mech.PrimaryPart = nil, nil
end

-- The last two fly fast and rise slowly, like a bot under a single rotor (220 and 73 studs a second), and one as fast as
-- the fastest wheels (275). They have to rise on the spot before higher ground, or they fly into it.
for index, height in { 0, 0.5, 1, 0, 0 } do
	-- It takes off, and then stays 90 to 150 studs over the ground, with its flames on.
	local mech = fight(height)
	if index >= 4 then
		mech:SetAttribute("Fly", 73)
		mech:SetAttribute("Speed", if index == 4 then 220 else 275)
	end
	run(mech, 6)
	for _ = 1, 10 / FRAME do
		frame(mech)
		assert(feet(mech) >= 90 and feet(mech) <= 150, `It flies {feet(mech) // 1} studs over the ground`)
	end
	assert(mech:GetAttribute("Lifting") == true and mech.told == 1, "Its flames aren't on, or were set again and again")
	-- What bots on the ground go around, it flies over in a straight line.
	around = Vector3.new(5000, 0, 0)
	run(mech, 3)
	assert(math.abs(mech.PrimaryPart.Position.X) < 1, "In the air it goes around things on the ground")
	around = nil
	-- It goes toward its enemy at its normal speed, to ground that is 200 studs higher, and never touches the step.
	local edge = mech.PrimaryPart.Position.Z - 600
	ground = function(z)
		return if z < edge then 200 else 0
	end
	local seconds = 0
	while mech.PrimaryPart.Position.Z > edge - 900 do
		frame(mech)
		seconds += FRAME
		assert(seconds < 60, "It got stuck at the higher ground")
		if mech.PrimaryPart.Position.Z - WIDE < edge then
			assert(feet(mech) > 200, "It flew into the higher ground")
		end
	end
	local over = feet(mech) - 200
	assert(over >= 90 and over <= 150, `Over the higher ground it flies {over // 1} studs up`)
	-- Over a thin wall too.
	local wall = mech.PrimaryPart.Position.Z - 600
	ground = function(z)
		return if z <= wall and z > wall - 10 then 450 elseif z < edge then 200 else 0
	end
	while mech.PrimaryPart.Position.Z > wall - 100 do
		frame(mech)
		if math.abs(mech.PrimaryPart.Position.Z - wall) < WIDE then
			assert(feet(mech) > 450, "It flew into the wall")
		end
	end
	ground = function()
		return 0
	end
	-- With too many thrusters shot off it comes down, puts its flames out and walks on.
	mech:SetAttribute("Fly", 30)
	run(mech, 20)
	assert(feet(mech) < 2, `Without lift it is still {feet(mech) // 1} studs up`)
	assert(mech:GetAttribute("Lifting") == nil and mech.told == 2, "A bot on the ground shows flames")
	local from = mech.PrimaryPart.Position.Z
	run(mech, 2)
	assert(from - mech.PrimaryPart.Position.Z > stats.speed, "It doesn't fight on foot")
	around = Vector3.new(5000, 0, 0)
	run(mech, 3)
	assert(mech.PrimaryPart.Position.X > stats.speed, "On foot it doesn't go around things")
	around = nil
	retire(mech)
end

-- Far under its ceiling it flies as usual, and a low ceiling keeps it well below it.
local mech = fight(1)
mech:SetAttribute("Ceiling", 250)
for _ = 1, 20 / FRAME do
	frame(mech)
	assert(feet(mech) < 150, `It flies {feet(mech) // 1} studs up under a ceiling of 250`)
end
retire(mech)

-- "Bots walk up to enemies" (DESIGN, "Bots"). One that starts under a hanging wreck, 800 studs long, flies out from under
-- it toward its enemy. In a test on 2026-12-24 it took the top of the wreck for the ground, and pressed against its
-- underside for a minute.
for _, low in { 200, 434 } do
	local under = fight(0.5)
	local start = under.PrimaryPart.Position.Z
	hanging = { near = start - 400, far = start + 400, low = low, high = low + 60 }
	run(under, 6 + 2 * 400 / stats.speed)
	local way = start - under.PrimaryPart.Position.Z
	assert(way > 400, `Under a wreck that hangs at {low} studs, it only got {way // 1} studs far`)
	hanging = nil
	retire(under)
end

-- One that was told to walk, as in a new player's first matches, stays on the ground.
local walker = fight(0.5, true)
for _ = 1, 10 / FRAME do
	frame(walker)
	assert(feet(walker) < 2, "A bot that has to walk took off")
end
assert(walker.told == 0)
retire(walker)

-- DESIGN, "Movement and controls": quadruped legs hover for 4 seconds while the jump key is held, and only thrusters that lift the mech
-- replace that. "With a lift under 50 the mech is too heavy to fly." So a thruster that is too weak takes nothing away.
for _, lift in { 0, 25, 49 } do
	local hovering = newMech()
	hovering:SetAttribute("Fly", lift)
	hovering:SetAttribute("Float", 4)
	hovering.PrimaryPart.Position += Vector3.yAxis * 1000
	local start = feet(hovering)
	local function hold(seconds: number)
		for _ = 1, math.round(seconds / FRAME) do
			MechDrive.step(hovering, Vector3.zero, FRAME, false, nil, false, true, false)
			physics(hovering)
		end
	end
	hold(3.9)
	assert(math.abs(feet(hovering) - start) < 10, `With a lift of {lift} it moved {feet(hovering) - start} studs`)
	hold(3)
	assert(feet(hovering) < start - 20, `With a lift of {lift} it hovers for more than 4 seconds`)
end

print("ok: a bot takes off, keeps its height, gets over higher ground and walls, lands without lift and can stay down")
