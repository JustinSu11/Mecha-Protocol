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
-- Solo's platforms, and how far in front of them the docks are.
local SIZE, DOCK = Vector3.new(136, 4, 136), 371
-- Whether the platforms are the places in the hangar's yard, which have no door, and how far in front of them the gates are.
local IS_YARD, GATE = false, 902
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
	-- The same in the gate of the second dock, in the hangar with a yard.
	atGate: number,
	-- Starts the match with this many squads of bots.
	board: (count: number) -> { any },
}

-- A hangar with one bot of this speed that waits at the second airlock, or at the one that is `goal`. With `seconds`, it only had
-- that much time to get there.
local function open(speed: number, start: any, dockX: number?, goal: number?, seconds: number?): World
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
			isInYard = function()
				return IS_YARD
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
		Practice = {
			isInYard = function(position)
				return position.Z < GATE
			end,
		},
	}, services)

	local player = newMech(start, 60, LONG)
	local now = 0
	world.bots, world.closest = bots, math.huge
	world.hangar = { airlocks = airlocks, claims = {}, piloted = { player }, homes = {}, size = 1, spacing = 0 }
	-- The free dock that the next bot comes out of.
	world.dockX = dockX or 1000
	world.aside, world.atGate = 0, 0
	function world.board(count: number): { any }
		return BotSquads.board(count, world.hangar)
	end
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
					if z > GATE and z < GATE + 373 then
						world.atGate =
							math.max(world.atGate, math.abs(bot.PrimaryPart.Position.X - airlocks[2].Position.X))
					end
					if z > SIZE.Z / 2 and z < FRAME_DEEP then
						world.aside =
							math.max(world.aside, math.abs(bot.PrimaryPart.Position.X - airlocks[2].Position.X))
					end
				end
			end
		end
	end
	world.run(seconds or 30)
	if not seconds then
		assert(#bots == 1 and bots[1].PrimaryPart.Anchored, "The bot isn't waiting")
		assert((bots[1].PrimaryPart.Position - airlocks[goal or 2].Position).Magnitude < 6)
	end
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

-- The hangar with a yard, where mechs are ready as soon as they are out of their gate. The places are 451 studs apart, 902 studs
-- in front of the gates, and the docks stand 1,870 studs behind the places. The gates are 373 studs deep and 360 wide.
IS_YARD, SIZE, DOCK = true, Vector3.new(136, 6, 136), 1870
LONG, TOUCHING = 100, 90
for index, airlock in airlocks do
	local platform = airlock.FindFirstChild()
	platform.CFrame, platform.Position = CFrame.new(index * 451, 0, 0), Vector3.new(index * 451, 0, 0)
	platform.Size, airlock.Position = SIZE, platform.Position
end
local AWAY = Vector3.new(0, 0, 9000)
-- Nobody has to make room there: players hang out in the yard, so one that drives up to a bot doesn't chase it off.
local yard = open(150, AWAY, 902)
yard.hangar.piloted[1].PrimaryPart.Position = Vector3.new(902, 0, 300)
yard.run(4, Vector3.new(0, 0, -60))
yard.run(5)
assert(#yard.bots == 1 and not yard.bots[1].gone, "A player chased the bot out of the game")
assert(math.abs(at(yard, 1)) < 6 and yard.bots[1].PrimaryPart.Anchored, "A player chased the bot away")
-- A bot whose place is taken goes to the one beside it, and still straight out of its own gate.
local beside = open(150, airlocks[2].Position, 902, 1)
assert(beside.atGate < 140, `A bot was {beside.atGate} studs off the middle of its gate`)
-- One that finds a player on its place when it is almost there goes on to a free one.
local late = open(150, AWAY, 902, 2, 12)
assert(not late.bots[1].PrimaryPart.Anchored, "The bot is there already")
late.hangar.piloted[1].PrimaryPart.Position = airlocks[2].Position
late.run(20)
assert(#late.bots == 1 and not late.bots[1].gone and late.bots[1].PrimaryPart.Anchored, "The bot gave up")
assert(math.abs(at(late, 1)) > 400, "The bot stopped inside a player's mech")

-- At the launch, a bot in the yard goes from where it is, and one that is still in its dock is put in its place.
for _, seconds in { 12, 4 } do
	local world = open(150, AWAY, 902, 2, seconds)
	local before = world.bots[1].PrimaryPart.Position
	local wasOut = before.Z < GATE
	assert(wasOut == (seconds == 12))
	local boarded = world.board(1)
	assert(#boarded == 1 and boarded[1].mechs[1] == world.bots[1])
	local moved = (world.bots[1].PrimaryPart.Position - before).Magnitude
	assert(if wasOut then moved < 0.01 else math.abs(world.bots[1].PrimaryPart.Position.Z) < 0.01)
end
print(
	"ok: bots go straight through the door from any dock, get out of a player's way in time or leave, and stay when someone only passes by. In the yard nobody chases them off, and they find a free place"
)
