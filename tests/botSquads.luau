-- Drives a player at an airlock where a bot waits, with the real code for the bots. Mechs are points that move.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BotBuilds = require("../src/server/BotBuilds")
local BotPlan = require("../src/server/BotPlan")
local MechSize = require("../src/shared/MechSize")
local Parts = require("../src/shared/Parts")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local FRAME = 1 / 60
-- Whether the platforms are launch pads, which have no door.
local IS_PAD = false
-- Solo's platforms, and how far in front of them the docks are.
local SIZE, DOCK = Vector3.new(136, 4, 136), 371
-- How long the player's mech is. A bot is 80 studs at most, and two mechs this close touch.
local LONG, TOUCHING = 100, 90
-- The frame of the door reaches this far out from the middle of the platform. The widest bot has this much on each side.
local FRAME_DEEP, FREE = 82, 28

local function load(path: string, modules: { [string]: any }, services: { [string]: any }): any
	return luau.load(fs.readFile(path), {
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			script = { Parent = modules },
			require = function(module)
				return module
			end,
			typeof = type,
			CFrame = CFrame,
			Vector3 = Vector3,
			Random = {
				new = function()
					return {
						NextNumber = function(_, least)
							return least or 0
						end,
						NextInteger = function(_, least)
							return least
						end,
					}
				end,
			},
			task = { spawn = function() end },
		},
	})()
end

local function newMech(at: any, speed: number, long: number): any
	local root = { Position = at, Anchored = true, AssemblyLinearVelocity = Vector3.zero }
	function root.SetNetworkOwner() end
	local attributes: { [string]: any } = { Speed = speed, Size = long }
	local mech: any = { PrimaryPart = root, Parent = "Mechs", gone = false }
	function mech.GetPivot()
		return CFrame.new(root.Position)
	end
	function mech.PivotTo(_, frame)
		root.Position = frame.Position
	end
	function mech.GetAttribute(_, name)
		return attributes[name]
	end
	function mech.SetAttribute(_, name, value)
		attributes[name] = value
	end
	function mech.Destroy()
		mech.gone, mech.Parent = true, nil
	end
	return mech
end

local airlocks: { any } = {}
for index = 1, 4 do
	local platform: any = { CFrame = CFrame.new(index * 500, 0, 0), Position = Vector3.new(index * 500, 0, 0) }
	platform.Size = SIZE
	function platform.IsA()
		return true
	end
	airlocks[index] = {
		Name = `Airlock{index}`,
		Position = platform.Position,
		FindFirstChild = function()
			return platform
		end,
	}
end

type World = {
	bots: { any },
	hangar: any,
	dockX: number,
	-- Lets `seconds` go by with the player's mech at this velocity.
	run: (seconds: number, velocity: any?) -> (),
	-- How close a bot and the player's mech ever came.
	closest: number,
	-- How far from the middle of its airlock's door a bot ever went through it.
	aside: number,
}

-- A hangar with one bot of this speed that waits at the second airlock.
local function open(speed: number, start: any, dockX: number?): World
	local tick
	local bots: { any } = {}
	local world: any = {}
	local MechDrive = {
		forget = function() end,
		getUp = function() end,
		step = function(mech, direction, seconds)
			mech.PrimaryPart.Position += direction * mech:GetAttribute("Speed") * seconds
		end,
	}
	local services: { [string]: any } = {
		ReplicatedStorage = { Shared = { MechDrive = MechDrive, MechSize = MechSize, Parts = Parts } },
		RunService = {
			PreSimulation = {
				Connect = function(_, run)
					tick = run
				end,
			},
		},
		Workspace = {
			FindFirstChild = function()
				return "Mechs"
			end,
		},
	}
	local nothing = function() end
	local BotSquads = load("src/server/BotSquads.luau", {
		ArenaLaunch = {
			isPad = function()
				return IS_PAD
			end,
			isAboard = function(airlock, mech)
				local at = mech.PrimaryPart.Position - airlock.Position
				return math.abs(at.X) <= SIZE.X / 2 and math.abs(at.Z) <= SIZE.Z / 2
			end,
		},
		BotBrain = {},
		BotBuilds = BotBuilds,
		BotPilots = { seat = nothing, die = nothing, remove = nothing },
		BotPlan = BotPlan,
		BotWalk = load("src/server/BotWalk.luau", { Detour = { needed = nothing } }, services),
		Bots = {},
		Collisions = { add = nothing },
		Docks = {
			lend = function()
				return { ground = CFrame.new(world.dockX, 0, DOCK) }
			end,
			takeBack = nothing,
		},
		Fights = { unrank = nothing },
		Leaving = {
			remove = function(mech)
				mech:Destroy()
			end,
		},
		MechAssembly = {
			create = function(_, ground)
				local mech = newMech(ground.Position, speed, 80)
				table.insert(bots, mech)
				return mech
			end,
		},
		MechHealth = { add = nothing },
	}, services)

	local player = newMech(start, 60, LONG)
	local now = 0
	world.bots, world.closest = bots, math.huge
	world.hangar = { airlocks = airlocks, claims = {}, piloted = { player }, homes = {}, size = 1, spacing = 0 }
	-- The free dock that the next bot comes out of.
	world.dockX = dockX or 1000
	world.aside = 0
	function world.run(seconds: number, velocity: any?)
		local speedNow = velocity or Vector3.zero
		player.PrimaryPart.AssemblyLinearVelocity = speedNow
		for frame = 1, math.floor(seconds / FRAME + 0.5) do
			now += FRAME
			player.PrimaryPart.Position += speedNow * FRAME
			tick(FRAME)
			-- The match looks every 0.2 seconds.
			if frame % 12 == 0 then
				BotSquads.gather(1, world.hangar, now)
			end
			for _, bot in bots do
				if not bot.gone then
					local away = (bot.PrimaryPart.Position - player.PrimaryPart.Position).Magnitude
					world.closest = math.min(world.closest, away)
					local z = bot.PrimaryPart.Position.Z
					if z > SIZE.Z / 2 and z < FRAME_DEEP then
						world.aside =
							math.max(world.aside, math.abs(bot.PrimaryPart.Position.X - airlocks[2].Position.X))
					end
				end
			end
		end
	end
	world.run(30)
	assert(#bots == 1 and bots[1].PrimaryPart.Anchored, "The bot isn't waiting")
	assert((bots[1].PrimaryPart.Position - airlocks[2].Position).Magnitude < 6)
	world.closest, world.dockX = math.huge, 2000
	return world
end

local function at(world: World, index: number): number
	return (world.bots[index].PrimaryPart.Position.X - airlocks[2].Position.X)
end

local function makesRoom()
	-- From the dock in front of it, the player is there before any bot can be out of the door.
	for _, speed in { 45, 60 } do
		local world = open(speed, Vector3.new(1000, 0, DOCK + 200))
		world.run(0.5, Vector3.new(0, 0, 0))
		world.hangar.piloted[1].PrimaryPart.Position = Vector3.new(1000, 0, DOCK)
		world.run(DOCK / 60, Vector3.new(0, 0, -60))
		assert(world.bots[1].gone, "The bot stays in the way")
		assert(world.closest > TOUCHING, `They came within {world.closest} studs`)
		world.hangar.claims = { [airlocks[2]] = 1 }
		world.run(30)
		assert(#world.bots >= 2 and not world.bots[#world.bots].gone, "No other bot came")
		assert(math.abs(at(world, #world.bots)) > 400, "The new bot went to the player's airlock")
	end

	-- From farther away, it makes room and goes to another airlock.
	local far = DOCK + 530
	local world = open(60, Vector3.new(1000, 0, far))
	world.run(far / 60, Vector3.new(0, 0, -60))
	assert(not world.bots[1].gone and world.closest > TOUCHING, `They came within {world.closest} studs`)
	world.hangar.claims = { [airlocks[2]] = 1 }
	world.run(30)
	assert(#world.bots == 1 and math.abs(at(world, 1)) > 400 and world.bots[1].PrimaryPart.Anchored)
end
makesRoom()

-- Driving past doesn't chase it away, straight or at a slant.
local world = open(60, Vector3.new(400, 0, 218))
world.run(20, Vector3.new(60, 0, 0))
assert(not world.bots[1].gone and math.abs(at(world, 1)) < 6)
world = open(60, Vector3.new(875, 0, 210))
world.run(4, Vector3.new(57, 0, -19))
assert(not world.bots[1].gone and math.abs(at(world, 1)) < 6, "A slanted pass chased the bot away")

-- Bots leave the airlock in front of a player's dock to them.
world = open(60, Vector3.new(0, 0, 2000))
world.hangar.homes, world.dockX = { Vector3.new(1000, 0, DOCK) }, 1000
world.hangar.claims = { [airlocks[2]] = 1 }
world.run(1)
world.hangar.claims = {}
world.run(40)
local last = world.bots[#world.bots]
assert(not last.gone and math.abs(at(world, #world.bots)) > 400, "The new bot took the airlock at a player's dock")
-- The docks beside a practice arena stand 210 studs to the side of their airlock. A bot from there still goes straight
-- through the door, or it gets stuck on the frame.
for _, speed in { 45, 60 } do
	world = open(speed, Vector3.new(0, 0, 2000), 790)
	assert(world.aside < FREE, `A bot went through the door {world.aside} studs off the middle`)
end

-- The same in the hangar for mechs of 330 studs (docs/maps/giant-bay.md), with one of the biggest and with a small one.
-- The numbers above are for today's hangar.
SIZE, DOCK, FRAME_DEEP, FREE = Vector3.new(360, 6, 360), 784, 200, 140
for index, airlock in airlocks do
	local platform = airlock.FindFirstChild()
	platform.CFrame, platform.Position = CFrame.new(index * 665 - 330, 0, 0), Vector3.new(index * 665 - 330, 0, 0)
	platform.Size, airlock.Position = SIZE, platform.Position
end
for _, long in { 330, 100 } do
	LONG, TOUCHING = long, long / 2 + 40
	makesRoom()
end
-- Launch pads: the same platforms without a door, out in the yard. A bot walks straight from its dock to the pad ahead of
-- it and stops there. Mechs drive around the yard all the time, so it only leaves once a squad holds its pad.
IS_PAD = true
LONG, TOUCHING = 100, 90
local pads = open(60, Vector3.new(0, 0, 3000), airlocks[2].Position.X)
assert(
	math.abs(at(pads, 1)) < 6 and math.abs(pads.bots[1].PrimaryPart.Position.Z) < 6,
	"The bot didn't stop on its pad"
)
assert(pads.aside < 1, `The bot came in {pads.aside} studs off the line from its dock`)
pads.hangar.piloted[1].PrimaryPart.Position = Vector3.new(airlocks[2].Position.X, 0, DOCK)
pads.run(DOCK / 200, Vector3.new(0, 0, -200))
local parked = pads.bots[1].PrimaryPart
assert(
	not pads.bots[1].gone and parked.Anchored and math.abs(at(pads, 1)) < 6 and math.abs(parked.Position.Z) < 6,
	"A mech that only drove across chased the bot off its pad"
)
pads.hangar.piloted[1].PrimaryPart.Position = Vector3.new(0, 0, 3000)
pads.hangar.claims = { [airlocks[2]] = 1 }
pads.run(30)
assert(not pads.bots[1].gone and math.abs(at(pads, 1)) > 400, "The bot stays on the pad that a squad holds")
assert(pads.bots[1].PrimaryPart.Anchored, "The bot doesn't stop on its next pad")
print(
	"ok: bots go straight through the door from any dock, get out of a player's way in time or leave, and stay when someone only passes by"
)
