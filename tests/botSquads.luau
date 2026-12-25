-- Drives a player at an airlock where a bot waits, with the real code for the bots. Mechs are points that move.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BotBuilds = require("../src/server/BotBuilds")
local BuildRules = require("../src/shared/BuildRules")
local StarterKit = require("../src/shared/StarterKit")
local BotPlan = require("../src/server/BotPlan")
local MechSize = require("../src/shared/MechSize")
local Parts = require("../src/shared/Parts")
local ReadyBuilds = require("../src/shared/ReadyBuilds")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local FRAME = 1 / 60
-- Solo's platforms, and how far in front of them the docks are.
local SIZE, DOCK = Vector3.new(136, 4, 136), 371
-- Whether the hangar has a yard in the middle, whose places have no door.
local HAS_YARD = false
-- How long the player's mech is. A bot is 80 studs at most, and two mechs this close touch.
local LONG, TOUCHING = 100, 90
-- The frame of the door reaches this far out from the middle of the platform. The widest bot is 108 studs, so it has 14 on
-- each side.
local FRAME_DEEP, FREE = 82, 14
-- Whether a bot picks the last thing it can instead of the first.
local picksLast = false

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
						NextInteger = function(_, least, most)
							return if picksLast then most else least
						end,
					}
				end,
			},
			task = { spawn = function() end },
		},
	})()
end

-- The real counting, for who is on the weekly leaderboard.
local Fights = load("src/server/Fights.luau", {}, {
	ReplicatedStorage = {
		Shared = {
			Achievements = require("../src/shared/Achievements"),
			BestStat = require("../src/shared/BestStat"),
			Rewards = require("../src/shared/Rewards"),
		},
	},
})

local function newMech(at: any, speed: number, long: number): any
	local root = {
		Position = at,
		CFrame = CFrame.new(at),
		Anchored = true,
		AssemblyLinearVelocity = Vector3.zero,
	}
	function root.SetNetworkOwner() end
	local attributes: { [string]: any } = { Speed = speed, Size = long, PushAhead = 0 }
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
	-- The mechs that were forgotten in the scores and lost their pilot.
	forgotten: { any },
	unseated: { any },
	-- The module itself, how many docks it asked for, and how many mechs were seen fading away.
	squads: any,
	lent: number,
	faded: number,
}

-- A hangar with one bot of this speed that waits at the second airlock.
local function open(speed: number, start: any, dockX: number?, isEasy: boolean?): World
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
		ReplicatedStorage = {
			Shared = {
				MechDrive = MechDrive,
				MechSize = MechSize,
				Pace = require("../src/shared/Pace"),
				Parts = Parts,
				ReadyBuilds = ReadyBuilds,
			},
		},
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
		Dome = { ceiling = nothing },
		ArenaLaunch = {
			isInYard = function()
				return HAS_YARD
			end,
			isAboard = function(airlock, mech)
				local at = mech.PrimaryPart.Position - airlock.Position
				return at.Y >= 0 and math.abs(at.X) <= SIZE.X / 2 and math.abs(at.Z) <= SIZE.Z / 2
			end,
		},
		BotBrain = {},
		BotBuilds = BotBuilds,
		BotPilots = {
			seat = nothing,
			die = nothing,
			remove = function(mech)
				table.insert(world.unseated, mech)
			end,
		},
		BotPlan = BotPlan,
		BotWalk = load("src/server/BotWalk.luau", {
			BotBrain = require("../src/server/BotBrain"),
			Detour = { needed = nothing, isClear = nothing, start = nothing },
		}, services),
		Bots = {},
		Collisions = { add = nothing },
		Docks = {
			lend = function()
				world.lent += 1
				return { ground = CFrame.new(world.dockX, 0, DOCK) }
			end,
			takeBack = nothing,
		},
		Dome = {
			ceiling = function()
				return 1820
			end,
		},
		Fights = {
			unrank = Fights.unrank,
			forget = function(mech)
				table.insert(world.forgotten, mech)
			end,
		},
		Leaving = {
			remove = function(mech)
				world.faded += 1
				mech:Destroy()
			end,
		},
		MechAssembly = {
			create = function(build, ground)
				local mech = newMech(ground.Position, speed, 80)
				mech.build = build
				table.insert(bots, mech)
				return mech
			end,
		},
		MechHealth = { add = nothing },
	}, services)

	local player = newMech(start, 150, LONG)
	local now = 0
	world.bots, world.closest = bots, math.huge
	world.hangar = {
		airlocks = airlocks,
		claims = {},
		piloted = { player },
		homes = {},
		size = 1,
		spacing = 0,
		isEasy = isEasy == true,
	}
	-- The free dock that the next bot comes out of.
	world.dockX = dockX or 1000
	world.aside = 0
	world.squads, world.lent, world.faded = BotSquads, 0, 0
	world.forgotten, world.unseated = {}, {}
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
	if HAS_YARD then
		return world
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
	for _, speed in { 113, 150 } do
		local world = open(speed, Vector3.new(1000, 0, DOCK + 200))
		world.run(0.5, Vector3.new(0, 0, 0))
		world.hangar.piloted[1].PrimaryPart.Position = Vector3.new(1000, 0, DOCK)
		world.run(DOCK / 150, Vector3.new(0, 0, -150))
		assert(world.bots[1].gone, "The bot stays in the way")
		assert(world.closest > TOUCHING, `They came within {world.closest} studs`)
		world.hangar.claims = { [airlocks[2]] = 1 }
		world.run(30)
		assert(#world.bots >= 2 and not world.bots[#world.bots].gone, "No other bot came")
		assert(math.abs(at(world, #world.bots)) > 400, "The new bot went to the player's airlock")
	end

	-- From farther away, it makes room and goes to another airlock.
	local far = (DOCK + 530) * 2.5
	local world = open(150, Vector3.new(1000, 0, far))
	world.run(far / 150, Vector3.new(0, 0, -150))
	assert(not world.bots[1].gone and world.closest > TOUCHING, `They came within {world.closest} studs`)
	world.hangar.claims = { [airlocks[2]] = 1 }
	world.run(30)
	assert(#world.bots == 1 and math.abs(at(world, 1)) > 400 and world.bots[1].PrimaryPart.Anchored)
end
makesRoom()

-- Driving past doesn't chase it away, straight or at a slant.
local world = open(150, Vector3.new(400, 0, 218))
world.run(8, Vector3.new(150, 0, 0))
assert(not world.bots[1].gone and math.abs(at(world, 1)) < 6)
world = open(150, Vector3.new(875, 0, 210))
world.run(1.6, Vector3.new(143, 0, -47))
assert(not world.bots[1].gone and math.abs(at(world, 1)) < 6, "A slanted pass chased the bot away")

-- Bots leave the airlock in front of a player's dock to them.
world = open(150, Vector3.new(0, 0, 2000))
world.hangar.homes, world.dockX = { Vector3.new(1000, 0, DOCK) }, 1000
world.hangar.claims = { [airlocks[2]] = 1 }
world.run(1)
world.hangar.claims = {}
world.run(40)
local last = world.bots[#world.bots]
assert(not last.gone and math.abs(at(world, #world.bots)) > 400, "The new bot took the airlock at a player's dock")
-- The docks beside a practice arena stand 210 studs to the side of their airlock. A bot from there still goes straight
-- through the door, or it gets stuck on the frame.
for _, speed in { 113, 150 } do
	world = open(speed, Vector3.new(0, 0, 2000), 790)
	assert(world.aside < FREE, `A bot went through the door {world.aside} studs off the middle`)
end
-- While a player is new, no bot drives a mech with more than twice the Power of a first one. Later the melee mechs with
-- about 1,500 come too, and one that is there when a new player joins makes way for another bot. They are the last ones
-- that a bot can pick. The archive's Buzzsaw, with over 2,000, is never one of them.
do
	local function power(mech: any): number
		return BuildRules.power(mech.build)
	end
	picksLast = true
	local start = Vector3.new(0, 0, 2000)
	local first = power(open(60, start, nil, true).bots[1])
	assert(first <= 2 * BuildRules.power(StarterKit.build), `A new player meets a mech with {first} Power`)
	world = open(60, start)
	assert(power(world.bots[1]) == 1500, "No bot drives the archive's Gorilla")
	world.hangar.isEasy = true
	world.run(30)
	assert(
		world.bots[1].gone and #world.bots == 2 and power(world.bots[2]) == first,
		"It stayed when a new player joined"
	)
	picksLast = false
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

-- The hangar with a yard. Justin decided on 2026-12-24: "No bots in yard". So nobody sees one before the match, and nobody reads
-- that one is ready. The biggest mech is 330 studs high, and the yard's floor is on the ground.
HAS_YARD = true
world = open(150, Vector3.new(0, 0, 2300))
world.hangar.size, world.hangar.spacing = 2, 180
local built = 0
for second = 1, 60 do
	world.squads.gather(3, world.hangar, second)
	-- They get built one squad at a time, so the server doesn't stop for all of them at the launch.
	assert(#world.bots - built <= 2, "Two squads were built at once")
	built = #world.bots
	for _, bot in world.bots do
		assert(bot.Parent == nil, "A bot is in the world before the match")
	end
	assert(world.squads.arrived() == 0, "A bot that nobody sees counts as ready")
end
assert(built == 6, `{built} bots for 3 squads of 2`)
assert(world.squads.ready() == 3, "The built squads are counted wrong")
assert(world.lent == 0, "A bot took a dock")
-- One squad fewer. It never was there, so it can't fade away in the yard.
world.squads.gather(2, world.hangar, 61)
assert(world.bots[5].gone and world.bots[6].gone and world.faded == 0)
-- The match gets as many as it needs, also when they aren't built yet. They stay out of the world: the launch brings them in on
-- their lifts, one after the other, behind the loading screen.
-- These bots were built while the last fight still ran, and the break that followed forgot everything counted in it.
Fights.clear()
local boarded = world.squads.board(4, world.hangar)
assert(#boarded == 4)
-- docs/DESIGN.md: score from damaging or destroying bots stays out of a player's weekly score.
do
	local player = newMech(Vector3.zero, 1, 80)
	player:SetAttribute("Power", 1000)
	Fights.begin(player)
	Fights.record(player, boarded[1].mechs[1], 500, "Gun", 1000)
	assert(Fights.score(player) > 0, "The hit didn't count at all")
	assert(Fights.rankedScore(player) == 0, "Damage to a bot counted for the weekly leaderboard")
end
for _, squad in boarded do
	assert(#squad.mechs == 2)
	for _, bot in squad.mechs do
		assert(bot.Parent == nil, "A bot came into the world before the loading screen covers it")
		assert(not bot.gone and bot:GetAttribute("InMatch") == true)
		assert(bot:GetAttribute("Ceiling") == 1820, "A bot doesn't know how high it can fly")
	end
end
print(
	"ok: bots go straight through the door from any dock, get out of a player's way in time or leave, and stay when someone only passes by. In a hangar with a yard nobody sees them before the match"
)

-- A server that builds bots behind the loading screen asks for them faster than one every 1 to 4 seconds.
world = open(150, Vector3.new(0, 0, 2300))
for moment = 0, 8 do
	world.squads.gather(4, world.hangar, moment * 0.25, 0.25)
end
assert(world.squads.ready() == 4, `{world.squads.ready()} squads after 2 seconds`)

-- Players who come late take the place of the squad that has dealt the least damage.
world = open(150, Vector3.new(0, 0, 2300))
world.hangar.size, world.hangar.spacing = 2, 180
local boardedLate = world.squads.board(3, world.hangar)
local dealt: { [any]: number } = {}
for index, squad in boardedLate do
	for lane, bot in squad.mechs do
		bot.Parent = "Mechs"
		-- The first squad dealt the least, but has nobody left. The second dealt the most with its destroyed mech.
		dealt[bot] = ({ { 0, 0 }, { 900, 10 }, { 200, 200 } })[index][lane]
	end
end
for _, bot in boardedLate[1].mechs do
	bot.Parent = nil
end
boardedLate[2].mechs[1].Parent = nil
local function damageOf(bot: any): number
	return dealt[bot]
end
local function listed(squad: any): number
	local count = 0
	for _, bot in squad.mechs do
		if world.squads.list()[bot] then
			count += 1
		end
	end
	return count
end
world.faded = 0
assert(world.squads.sendOff(damageOf), "No squad left")
assert(listed(boardedLate[3]) == 0 and listed(boardedLate[2]) == 2 and listed(boardedLate[1]) == 2)
assert(world.faded == 2, "Its mechs didn't fade away")
for _, bot in boardedLate[3].mechs do
	assert(table.find(world.unseated, bot), "A pilot stayed")
	assert(table.find(world.forgotten, bot), "Its numbers stayed")
end
-- A squad with one working mech goes too, with its destroyed one.
assert(world.squads.sendOff(damageOf))
assert(listed(boardedLate[2]) == 0 and world.faded == 3, "The destroyed mech stayed listed, or faded again")
assert(table.find(world.forgotten, boardedLate[2].mechs[1]) and table.find(world.unseated, boardedLate[2].mechs[1]))
-- Squads with nobody left stay, for the results.
assert(not world.squads.sendOff(damageOf), "A squad without a working mech left")
assert(listed(boardedLate[1]) == 2)
print("ok: bots make room for late players, and are built as fast as asked")
