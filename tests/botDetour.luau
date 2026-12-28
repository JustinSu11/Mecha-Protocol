-- Drives bots on wheels, tracks and legs at walls, with the real code for the bots, movement and steering. The physics
-- are simple stand-ins: a mech is a round body on flat ground that a wall stops.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BotBuilds = require("../src/server/BotBuilds")
local MechStats = require("../src/shared/MechStats")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local FRAME = 1 / 60
-- Half as wide as the mechs in this test.
local WIDE = 30

-- Each wall is its middle and size, seen from above.
local walls: { { at: any, size: any } } = {}
local function blocked(at, room: number): boolean
	for _, wall in walls do
		local off = at - wall.at
		if math.abs(off.X) < wall.size.X / 2 + room and math.abs(off.Z) < wall.size.Z / 2 + room then
			return true
		end
	end
	return false
end

local clock = 0
local ground = {
	IsDescendantOf = function()
		return false
	end,
	FindFirstAncestorWhichIsA = function() end,
}
local ticks: { (number) -> () } = {}
local function none() end
local environment: { [string]: any } = {
	typeof = function(value): string
		return if type(value) == "userdata" then "Vector3" else type(value)
	end,
	workspace = {
		Gravity = 196.2,
		Raycast = none,
		Blockcast = function(_, start, size, way)
			if way.Y < 0 then
				-- The ground is at 0. From high up, where the arena gets measured, the walls are ridges.
				local isRidge = start.Position.Y > 500 and blocked(start.Position, size.X / 2)
				local top = Vector3.new(0, if isRidge then 300 else 0, 0)
				return if start.Position.Y + way.Y <= 0 then { Position = top, Instance = ground } else nil
			end
			-- Roblox refuses a longer one and only warns about it.
			assert(way.Magnitude <= 1024, `A shape cast of {way.Magnitude // 1} studs is too long`)
			for ahead = 0, way.Magnitude, 5 do
				for aside = -size.X / 2, size.X / 2, 5 do
					if blocked(start.Position + way.Unit * ahead + start.RightVector * aside, 0) then
						return {}
					end
				end
			end
			return nil
		end,
	},
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	Enum = { RaycastFilterType = { Exclude = 1, Include = 2 } },
	task = {
		spawn = function(run)
			run()
		end,
	},
	CFrame = CFrame,
	Vector3 = Vector3,
	os = {
		clock = function()
			return clock
		end,
	},
	Random = {
		new = function()
			return {
				NextNumber = function()
					return 0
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

local modules: { [string]: any } = {
	["./Climb"] = require("../src/shared/Climb"),
	["./Flight"] = require("../src/shared/Flight"),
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
			Flight = require("../src/shared/Flight"),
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
local siblings: { [string]: any } = {
	WayGrid = require("../src/server/WayGrid"),
	BotBrain = require("../src/server/BotBrain"),
	Remotes = { Fire = {} },
	-- No circle closes here.
	ArenaStorm = {
		way = none,
		holds = function()
			return true
		end,
	},
	MechHealth = {
		hitSince = none,
		condition = function()
			return 1
		end,
	},
	Weapons = { release = none },
}
local function loadServer(name: string): any
	return load(`src/server/{name}.luau`, {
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
end
siblings.Detour = loadServer("Detour")
-- Until an arena gets measured, nobody knows a way and every mech goes straight.
siblings.ArenaWays = loadServer("ArenaWays")
local BotWalk, Bots = loadServer("BotWalk"), loadServer("Bots")

-- A mech with the numbers of one of the bots' own builds, at `at` and pointing along `look`.
local function newMech(steer: string, at, look): any
	local stats
	for _, build in BotBuilds.list do
		local found = MechStats.of(build)
		if found.steer == steer then
			stats = found
			break
		end
	end
	assert(stats, `No bot has a build that steers like a {steer}`)
	local move, face
	local function thing(class: string): any
		return {
			IsA = function(_, asked: string)
				return asked == class
			end,
		}
	end
	move, face = thing("LinearVelocity"), thing("AlignOrientation")
	move.VectorVelocity = Vector3.zero
	face.CFrame = CFrame.lookAlong(Vector3.zero, look)
	face.MaxAngularVelocity = 0
	local position = Vector3.new(at.X, stats.height + 1, at.Z)
	local root: any = {
		Anchored = false,
		AssemblyMass = 1000,
		AssemblyLinearVelocity = Vector3.zero,
		AssemblyAngularVelocity = Vector3.zero,
		Position = position,
		CFrame = CFrame.lookAlong(position, look),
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
		Speed = stats.speed,
		TurnRate = stats.turnRate,
		Steer = stats.steer,
		Balance = 1,
		Climb = 1,
		PushAhead = 0,
		PushBack = 0,
		PushLeft = 0,
		PushRight = 0,
		Hold = stats.hold,
		Heft = stats.heft,
		Fly = 0,
		Float = 0,
		Jump = 0,
		Spin = 0,
		SkateSpeed = 0,
	}
	return {
		PrimaryPart = root,
		Parent = "Mechs",
		Destroying = { Once = none },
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
end

-- One frame of physics. The root speeds up as hard as `Move` may push it and turns as fast as `Face` may turn it.
local function push(mech)
	local root = mech.PrimaryPart
	local move, face = root:FindFirstChild("Move"), root:FindFirstChild("Face")
	local flat = Vector3.new(1, 0, 1)
	local wanted = (move.VectorVelocity - root.AssemblyLinearVelocity) * flat
	local most = move.MaxAxesForce.X / root.AssemblyMass * FRAME
	local velocity = root.AssemblyLinearVelocity * flat
		+ (if wanted.Magnitude > most then wanted.Unit * most else wanted)
	for _, axis in { Vector3.xAxis, Vector3.zAxis } do
		local to = root.Position + velocity * axis * FRAME
		if blocked(to, WIDE) then
			velocity -= velocity * axis
		else
			root.Position = to
		end
	end
	root.AssemblyLinearVelocity = velocity
	local look, goal = root.CFrame.LookVector * flat, face.CFrame.LookVector * flat
	local turn = math.atan2(look:Cross(goal).Y, look:Dot(goal))
	local rate = math.clamp(turn / FRAME, -face.MaxAngularVelocity, face.MaxAngularVelocity)
	root.AssemblyAngularVelocity = Vector3.new(0, rate, 0)
	root.CFrame = CFrame.new(root.Position)
		* CFrame.Angles(0, rate * FRAME, 0)
		* CFrame.lookAlong(Vector3.zero, look.Unit)
end

local function run(mech)
	clock += FRAME
	for _, tick in ticks do
		tick(FRAME)
	end
	push(mech)
end

-- The case Danny's agent measured in D115: a goal 350 studs away and a wall 70 studs wide, 155 studs along the straight
-- way. The wall is also moved to each side, so the first way around is the long one, and the bot comes from both ends.
for _, steer in { "car", "tank", "strafe" } do
	for _, way in { Vector3.new(0, 0, -1), Vector3.new(0, 0, 1) } do
		for _, aside in { 0, -20, 20 } do
			walls = { { at = way * 155 + Vector3.new(aside, 0, 0), size = Vector3.new(70, 0, 10) } }
			local mech = newMech(steer, Vector3.zero, way)
			local goal = CFrame.lookAlong(way * 350, way)
			BotWalk.start(mech, goal)
			local seconds, lost = 0, false
			while not mech.PrimaryPart.Anchored and seconds < 60 do
				run(mech)
				seconds += FRAME
				lost = lost or BotWalk.isLost(mech)
			end
			local case = `{steer} going {way.Z} with the wall {aside} aside`
			assert(mech.PrimaryPart.Anchored, `{case}: it never got around the wall`)
			assert(not lost, `{case}: it counted as lost on the way`)
		end
	end
end

-- The same in a fight: a bot that can't see its enemy behind a wall drives around it.
-- Straight down is the flat ground, any other way is the wall.
environment.workspace.Raycast = function(_, from, way)
	local down = way.X == 0 and way.Z == 0
	return {
		Position = if down then from * Vector3.new(1, 0, 1) else from,
		Instance = ground,
	}
end
local function chase(steer: string, from, enemyAt, what: string)
	local mech = newMech(steer, from, Vector3.new(0, 0, -1))
	local enemy = newMech(steer, enemyAt, Vector3.new(0, 0, 1))
	Bots.add(mech, { miss = 0, reaction = 0 }, function()
		return { mech, enemy }
	end)
	local seconds, nearest = 0, math.huge
	while nearest > 100 and seconds < 60 do
		run(mech)
		seconds += FRAME
		nearest = math.min(nearest, (enemy.PrimaryPart.Position - mech.PrimaryPart.Position).Magnitude)
	end
	assert(nearest <= 100, `A {steer} bot {what}`)
	-- The loop drives every bot there is, so this one stops thinking about it.
	mech.Parent, mech.PrimaryPart = nil, nil
end
-- The arena's wrecks and heaps are a few hundred studs wide, and a match lasts minutes, so nobody may wait a minute for a
-- bot. The bot starts in front of the middle of the wall, which is the longest way around, and a bit beside it.
for _, steer in { "strafe", "car", "tank" } do
	for _, width in { 70, 140, 300, 500 } do
		for _, aside in { 0, 40 } do
			walls = { { at = Vector3.new(aside, 0, -155), size = Vector3.new(width, 0, 10) } }
			local what = `{aside} beside the middle never got around a wall of {width} studs`
			chase(steer, Vector3.zero, Vector3.new(0, 0, -350), what)
		end
	end
end

-- On the real map a bot on legs stepped back and forth for 28 seconds between a wall and a chimney, on 2026-12-24. With
-- something on both sides of it, neither way along the wall leads out. It has to back out first, and then go around.
for _, steer in { "strafe", "car", "tank" } do
	for _, deep in { 60, 120 } do
		-- A wall in front of it, and one on each side that comes toward it. It has 15 studs to each of those.
		walls = {
			{ at = Vector3.new(0, 0, -45), size = Vector3.new(130, 0, 10) },
			{ at = Vector3.new(-50, 0, deep / 2 - 40), size = Vector3.new(10, 0, deep) },
			{ at = Vector3.new(50, 0, deep / 2 - 40), size = Vector3.new(10, 0, deep) },
		}
		chase(steer, Vector3.zero, Vector3.new(0, 0, -350), `never got out of a corner {deep} studs deep`)
	end
end
-- Between two walls that are only a little farther apart than it is wide, it can't back out and has to go along them.
for _, steer in { "strafe", "car", "tank" } do
	walls = {
		{ at = Vector3.new(0, 0, -WIDE - 8), size = Vector3.new(130, 0, 10) },
		{ at = Vector3.new(0, 0, WIDE + 8), size = Vector3.new(130, 0, 10) },
	}
	chase(steer, Vector3.zero, Vector3.new(0, 0, -350), "never got out from between two walls")
end
-- With the ground behind it a bot on legs froze in Studio on the same day, because it only pushed backward. However
-- closed in it is, it keeps trying the other ways.
for _, steer in { "strafe", "car", "tank" } do
	walls = {
		{ at = Vector3.new(0, 0, -45), size = Vector3.new(130, 0, 10) },
		{ at = Vector3.new(0, 0, 45), size = Vector3.new(130, 0, 10) },
		{ at = Vector3.new(-50, 0, 0), size = Vector3.new(10, 0, 100) },
		{ at = Vector3.new(50, 0, 0), size = Vector3.new(10, 0, 100) },
	}
	local mech = newMech(steer, Vector3.zero, Vector3.new(0, 0, -1))
	local enemy = newMech(steer, Vector3.new(0, 0, -350), Vector3.new(0, 0, 1))
	Bots.add(mech, { miss = 0, reaction = 0 }, function()
		return { mech, enemy }
	end)
	local from, still, longest = Vector3.zero, 0, 0
	for _ = 1, 60 / FRAME do
		run(mech)
		still += FRAME
		if (mech.PrimaryPart.Position - from).Magnitude > 8 then
			from, still = mech.PrimaryPart.Position, 0
		end
		longest = math.max(longest, still)
	end
	assert(longest < 10, `A closed in {steer} bot stood still for {longest // 1} seconds`)
	mech.Parent, mech.PrimaryPart = nil, nil
end

-- Out of a very long dead end it doesn't back all the way in one go. In a match on 2026-12-24 a bot backed about 2,000
-- studs along the edge of the arena, away from everyone. After 300 studs it tries something else first.
walls = {
	{ at = Vector3.new(0, 0, -45), size = Vector3.new(130, 0, 10) },
	{ at = Vector3.new(-50, 0, 960), size = Vector3.new(10, 0, 2000) },
	{ at = Vector3.new(50, 0, 960), size = Vector3.new(10, 0, 2000) },
}
local mech = newMech("strafe", Vector3.zero, Vector3.new(0, 0, -1))
local enemy = newMech("strafe", Vector3.new(0, 0, -350), Vector3.new(0, 0, 1))
Bots.add(mech, { miss = 0, reaction = 0 }, function()
	return { mech, enemy }
end)
local backed, farthest = 0, 0
for _ = 1, 40 / FRAME do
	local before = mech.PrimaryPart.Position.Z
	run(mech)
	local gone = mech.PrimaryPart.Position.Z - before
	backed = if gone > 0 then backed + gone else 0
	farthest = math.max(farthest, backed)
end
assert(farthest > 100, "The bot never backed out of the dead end")
assert(farthest < 400, `The bot backed {farthest // 1} studs in one go`)
-- It can still end up far behind the place where it began to back out, for example after a blast or down a slope. On
-- 2026-12-28 its look ahead got longer than Roblox allows then, and all the bots stood still for three seconds.
do
	walls = {}
	local lost = newMech("strafe", Vector3.zero, Vector3.new(0, 0, -1))
	local Detour, toward = siblings.Detour, Vector3.new(0, 0, -1)
	local first = Detour.start(lost, lost.PrimaryPart, toward, 1, 0)
	local second = Detour.start(lost, lost.PrimaryPart, toward, -1, 0, first)
	local third = Detour.start(lost, lost.PrimaryPart, toward, 1, 0, second)
	assert(third.backs, "The bot doesn't back out after both ways around failed")
	for _, gone in { 800, 900, 3000 } do
		lost.PrimaryPart.Position = Vector3.new(0, lost.PrimaryPart.Position.Y, gone)
		local _, _, isClear = Detour.step(third, lost, lost.PrimaryPart, toward, 5000, 1)
		assert(isClear, `The way is open {gone} studs behind the obstacle, and the bot doesn't see that`)
	end
	lost.Parent, lost.PrimaryPart = nil, nil
end

-- The new arena's ridges are up to 2,000 studs long, and no bot sees where one ends. It measures the arena first, and
-- then goes straight to the closer end instead of feeling its way along the rock. The way is about 1,800 studs.
walls = { { at = Vector3.new(300, 0, -300), size = Vector3.new(2000, 0, 250) } }
-- Every map of the rotation stands at a place of its own, so the arena says where its middle is. Without that it is the
-- middle of the yard. The next arena is 16,000 studs across, so its squares are wider.
local function survey(yard, middle, apothem)
	local arena = {
		IsDescendantOf = ground.IsDescendantOf,
		GetAttribute = function(_, name)
			return if name == "Middle" then middle else nil
		end,
	}
	siblings.ArenaWays.survey({
		FindFirstChild = function(_, name)
			return if name == "Arena" then arena else ground
		end,
		GetAttribute = function()
			return apothem
		end,
		GetPivot = function()
			return CFrame.new(yard)
		end,
	})
end
for _, place in
	{
		{ yard = Vector3.zero, apothem = 2000 },
		{ yard = Vector3.new(-16200, 0, 0), middle = Vector3.zero, apothem = 8000 },
	}
do
	survey(place.yard, place.middle, place.apothem)
	for _, steer in { "strafe", "car", "tank" } do
		chase(steer, Vector3.zero, Vector3.new(0, 0, -600), "never got around a ridge of 2,000 studs")
	end
end

mech.Parent, mech.PrimaryPart = nil, nil

-- "Bots walk up to enemies, circle and shoot them" (DESIGN, "Bots"), on wheels and tracks too. A car bot with shotguns and
-- a tank bot with a cannon fight an enemy that stands in plain sight. Until 2026-12-24 they stopped dead in range, backed
-- up and stopped again.
environment.workspace.Raycast = function(_, from, way)
	if way.X == 0 and way.Z == 0 then
		return { Position = from * Vector3.new(1, 0, 1), Instance = ground }
	end
	for ahead = 0, way.Magnitude, 5 do
		if blocked(from + way.Unit * ahead, 0) then
			return {
				Position = from,
				Instance = {
					IsDescendantOf = function()
						return false
					end,
				},
			}
		end
	end
	return nil
end
-- How far a Junk-Grade Bucket of Bolts and Scrapshot reach, from the table of weapon numbers in DESIGN.
local GUNS = {
	car = { id = "JunkScattergun", reach = 750 },
	tank = { id = "JunkCannon", reach = 2260 },
	strafe = { id = "JunkCannon", reach = 2260 },
}
local function duel(steer: string, enemyAt)
	local gunned = newMech(steer, Vector3.zero, Vector3.new(0, 0, -1))
	local blocks = {
		{
			Name = GUNS[steer].id,
			IsA = function()
				return false
			end,
		},
	}
	gunned.GetChildren = function()
		return blocks
	end
	local enemy = newMech(steer, enemyAt, Vector3.new(0, 0, 1))
	-- It never gets to fire, because this is about how it drives.
	Bots.add(gunned, { miss = 0, reaction = math.huge }, function()
		return { gunned, enemy }
	end)
	return gunned, enemy
end
-- The ridge is gone, so the bots measure again. Else they still walk around it, and now and then don't get there in time.
walls = {}
survey(Vector3.zero, nil, 2000)
for _, steer in { "car", "tank" } do
	for _, start in { 200, 700, 1500 } do
		local gunned, enemy = duel(steer, Vector3.new(0, 0, -start))
		local case = `A {steer} bot that started {start} studs off`
		for _ = 1, 20 / FRAME do
			run(gunned)
		end
		local still, frames, bearing, around, last = 0, 0, 0, 0, nil
		for _ = 1, 60 / FRAME do
			run(gunned)
			local root = gunned.PrimaryPart
			local off = (enemy.PrimaryPart.Position - root.Position) * Vector3.new(1, 0, 1)
			frames += 1
			still += if (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude < 3 then 1 else 0
			assert(off.Magnitude < GUNS[steer].reach, `{case} drove out of its own guns' reach`)
			assert(off.Magnitude > 50, `{case} drove into its enemy`)
			-- Past 45 degrees a gun on its side can be blocked by its own mech.
			local way = (root.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit
			bearing += if way:Dot(off.Unit) >= math.cos(math.rad(45)) then 1 else 0
			local angle = math.atan2(off.X, off.Z)
			if last then
				local turned = angle - last
				around += math.atan2(math.sin(turned), math.cos(turned)) * off.Magnitude
			end
			last = angle
		end
		assert(still < frames * 0.05, `{case} stood still for {still * FRAME // 1} of 60 seconds`)
		-- At least 10 studs a second to one side, so a shot aimed where it was misses.
		assert(math.abs(around) > 600, `{case} only got {math.abs(around) // 1} studs around its enemy`)
		assert(bearing > frames * 0.9, `{case} pointed away from its enemy too much to shoot`)
		gunned.Parent, gunned.PrimaryPart = nil, nil
	end
end

-- The longest that a bot doesn't get `studs` away in 40 seconds of a fight, in seconds.
local function longestStay(steer: string, enemyAt, studs: number): number
	local gunned = duel(steer, enemyAt)
	local from, still, longest = Vector3.zero, 0, 0
	for _ = 1, 40 / FRAME do
		run(gunned)
		still += FRAME
		if (gunned.PrimaryPart.Position - from).Magnitude > studs then
			from, still = gunned.PrimaryPart.Position, 0
		end
		longest = math.max(longest, still)
	end
	gunned.Parent, gunned.PrimaryPart = nil, nil
	return longest
end
-- A wall right behind it, with its enemy close in front: it backs into the wall and has to find another way to move.
for _, steer in { "car", "tank" } do
	walls = { { at = Vector3.new(0, 0, WIDE + 10), size = Vector3.new(2000, 0, 10) } }
	local longest = longestStay(steer, Vector3.new(0, 0, -120), 8)
	assert(longest < 4, `A {steer} bot with a wall behind it stood still for {longest // 1} seconds`)
end
-- Wrecks behind it and on both sides, and its enemy far off in front. In a match on 2026-12-24 a bot on legs stepped to the
-- side and back between them for 28 seconds, although the way ahead was free. Once it has room to turn, and once it only
-- just fits.
for _, gap in { 7, 3 } do
	for _, steer in { "strafe", "car", "tank" } do
		walls = {
			{ at = Vector3.new(0, 0, WIDE + 8), size = Vector3.new(130, 0, 10) },
			{ at = Vector3.new(-WIDE - gap - 5, 0, 0), size = Vector3.new(10, 0, 100) },
			{ at = Vector3.new(WIDE + gap + 5, 0, 0), size = Vector3.new(10, 0, 100) },
		}
		local longest = longestStay(steer, Vector3.new(0, 0, -1200), 40)
		assert(longest < 10, `A {steer} bot between three wrecks stood still for {longest // 1} seconds`)
	end
end

-- "The arena closes in" (DESIGN): a bot outside the circle goes back in before it fights on, even with its enemy in plain
-- sight, and finds its way around a wreck on that way too.
for _, steer in { "strafe", "car", "tank" } do
	walls = { { at = Vector3.new(0, 0, 400), size = Vector3.new(300, 0, 60) } }
	local middle, radius = Vector3.new(0, 0, 1200), 500
	local gunned = duel(steer, Vector3.new(0, 0, -200))
	local function off(): number
		return ((gunned.PrimaryPart.Position - middle) * Vector3.new(1, 0, 1)).Magnitude
	end
	siblings.ArenaStorm.way = function()
		return if off() > radius then middle else nil
	end
	local seconds = 0
	while off() > radius do
		run(gunned)
		seconds += FRAME
		assert(seconds < 60, `A {steer} bot outside the circle was still {off() - radius // 1} studs away from it`)
	end
	siblings.ArenaStorm.way = none
	gunned.Parent, gunned.PrimaryPart = nil, nil
end

-- Two bots that hunt each other around a wreck have to find each other and fight ("Bots walk up to enemies, circle and
-- shoot them"). On 2026-12-24 two of them circled a radar dish for 40 seconds, each always on the other side of it, and
-- when a corner let them see each other for a moment, neither was fast enough to shoot.
environment.Random.new = function()
	return {
		NextNumber = function(_, low, high)
			return (low or 0) + ((high or 1) - (low or 0)) * math.random()
		end,
		NextInteger = function(_, low, high)
			return math.random(low, high)
		end,
	}
end
siblings.Weapons.isAirborne = function()
	return false
end
siblings.Remotes.Fire.show = none
local pick = services.ReplicatedStorage.Shared.WeaponPick
pick.ids = function()
	return { "Cannon" }
end
pick.suited, pick.step = pick.ids, function()
	return "Cannon"
end
Bots = loadServer("Bots")
local FIGHT = 40
-- A bot decides ten times a second. With this many frames that is exactly every second one.
FRAME = 1 / 20
-- Both choose their way by chance, so one fight says little, and every change to the bots brings other luck. The limits are
-- halfway between bots that always went the same way around (nobody shot for 30 seconds in 46% of 200 fights on legs and
-- 53% on tracks, and they shot 44% and 40% of the time) and those of 2026-12-24 (4% and 15%, 66% and 60%). When ten fights
-- miss them it plays more, up to 60. By those numbers, bots as good as these fail once in 1,000 runs.
local ROUND, MOST = 10, 60
local SILENT, FIRING = 0.35, 0.49
for _, steer in { "strafe", "tank" } do
	local firing, fights, silent = 0, 0, 0
	local function isFine(): boolean
		return silent <= fights * SILENT and firing / fights / FIGHT >= FIRING
	end
	for seed = 1, MOST / 2 do
		if fights > 0 and fights % ROUND == 0 and isFine() then
			break
		end
		for _, wreck in { Vector3.new(60, 0, 60), Vector3.new(150, 0, 150) } do
			math.randomseed(seed)
			local half = wreck.X // 2
			walls = { { at = Vector3.new(math.random(-half, half), 0, 0), size = wreck } }
			local shots: { [any]: number } = {}
			local first = math.huge
			local started = clock
			siblings.Weapons.fire = function(mech)
				shots[mech] = (shots[mech] or 0) + 1
				first = math.min(first, clock - started)
			end
			local off = half + WIDE + 25
			local rivals = {}
			for _, side in { -1, 1 } do
				local rival = newMech(steer, Vector3.new(side * 10, 0, side * off), Vector3.new(0, 0, -side))
				local gun = {
					Name = GUNS.tank.id,
					Parent = rival,
					IsA = function(_, class)
						return class == "BasePart"
					end,
					GetAttribute = function()
						return 1
					end,
				}
				rival.GetChildren = function()
					gun.Position = rival.PrimaryPart.Position
					return { gun }
				end
				rival.SetAttribute = none
				table.insert(rivals, rival)
			end
			for index, rival in rivals do
				Bots.add(rival, { miss = 0, reaction = 0.5 + 0.5 * index }, function()
					return rivals
				end)
			end
			for _ = 1, FIGHT / FRAME do
				run(rivals[1])
				push(rivals[2])
			end
			fights += 1
			silent += if first > 30 then 1 else 0
			for _, rival in rivals do
				-- A bot decides ten times a second.
				firing += (shots[rival] or 0) / 10 / #rivals
				rival.Parent, rival.PrimaryPart = nil, nil
			end
		end
	end
	local share = `{firing / fights / FIGHT * 100 // 1}% of the time`
	assert(isFine(), `{steer} bots around a wreck: nobody shot in {silent} of {fights} fights, and they shot {share}`)
end

print("ok: bots on wheels, tracks and legs get around a wall, in the hangar and in a fight, and vehicles keep moving")
