--!strict
-- Bots whose mech is made for melee close in and stay on their enemy, with the real code for the bots. Mechs are points.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BotBrain = require("../src/server/BotBrain")
local Parts = require("../src/shared/Parts")
local Steering = require("../src/shared/Steering")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local THINK = 0.1

local function range(ids: { string }): (number, boolean)
	local parts = {}
	for index, id in ids do
		parts[index] = Parts.list[id]
	end
	return BotBrain.range(parts)
end
-- A mech is melee while its blades and punching arms are at least as many as its other guns.
local function isMelee(ids: { string }): boolean
	local _, melee = range(ids)
	return melee
end
assert(isMelee({ "JunkBlade" }) and isMelee({ "JunkFist", "JunkFist" }))
assert(isMelee({ "JunkCannon", "JunkMachineGun", "JunkFist", "JunkFist" }), "Two guns and two fists is melee")
assert(isMelee({ "JunkBlade", "JunkRamPlate", "JunkWheel" }))
assert(not isMelee({ "JunkCannon", "JunkMachineGun", "JunkFist" }), "More guns than melee weapons isn't melee")
assert(not isMelee({ "JunkCannon" }) and not isMelee({}) and not isMelee({ "JunkRamPlate", "JunkWheel" }))
assert(isMelee({ "JunkBlade", "JunkRepairBeam", "JunkRepairBeam" }), "A repair beam isn't a gun that fights")
-- It gets as close as the shortest melee weapon needs: a blade has to touch, a fist reaches 70 studs.
assert(range({ "JunkFist" }) == 70)
assert(range({ "JunkFist", "JunkBlade" }) <= 10, "A blade has to touch")
-- When the last melee weapon broke off, the normal rule is back: the shortest gun.
assert(range({ "JunkCannon", "JunkMachineGun" }) == 1200)
-- A mech with no weapon left still drives up close.
assert(range({ "JunkWheel" }) == 10)
-- A melee bot goes straight ahead at any distance, instead of circling or backing off.
for distance = 0, 1500, 50 do
	for _, side in { -1, 1 } do
		local ahead, aside = BotBrain.walk(distance, 70, side, true)
		assert(ahead == 1 and aside == 0, `A melee bot didn't go straight ahead at {distance}`)
	end
end

local clock = 0
local think: (number) -> ()
local driving, way, against = false, true, false
local detours, aimed = 0, nil :: any
-- Something stands in front of this spot.
local hidden: any = nil
local services: { [string]: any } = {
	ReplicatedStorage = {
		Shared = {
			Aim = require("../src/shared/Aim"),
			Boost = require("../src/shared/Boost"),
			Flight = require("../src/shared/Flight"),
			MechDrive = {
				step = function(mech, to, _, boosting, facing, sprinting)
					mech.direction, mech.boosting, mech.facing, mech.sprinting = to, boosting, facing, sprinting
				end,
				tipWait = function() end,
				-- As Buzzsaw brakes, in studs a second each second.
				braking = function()
					return 287
				end,
				forget = function() end,
				isFlying = function(mech)
					return mech.isFlying == true
				end,
			},
			Parts = Parts,
			-- Every punch gets there.
			Pace = require("../src/shared/Pace"),
			PunchReach = {
				find = function(_, _, at)
					return at
				end,
			},
			Saw = require("../src/shared/Saw"),
			Steering = Steering,
			WeaponPick = require("../src/shared/WeaponPick"),
		},
	},
	RunService = {
		PreSimulation = {
			Connect = function(_, run)
				think = run
			end,
		},
	},
}
local siblings: { [string]: any } = {
	-- Nothing stands in the way, so it goes straight for its goal.
	ArenaWays = { toward = function() end },
	-- The circle isn't closing yet.
	ArenaStorm = { way = function() end },
	BotBrain = BotBrain,
	Detour = {
		needed = function()
			return driving
		end,
		isClear = function()
			return way
		end,
		start = function()
			detours += 1
			return {}
		end,
		step = function() end,
	},
	Remotes = { Fire = { show = function() end } },
	MechHealth = {
		hitSince = function()
			return false
		end,
		condition = function()
			return 1
		end,
	},
	Weapons = {
		release = function() end,
		isAirborne = function()
			return false
		end,
		fire = function(_, at)
			aimed = at
			return {}
		end,
	},
}
local Bots = luau.load(fs.readFile("src/server/Bots.luau"), {
	environment = {
		game = {
			GetService = function(_, service)
				return services[service]
			end,
		},
		script = { Parent = siblings },
		require = function(module)
			return module
		end,
		workspace = {
			Raycast = function(_, from, path)
				if hidden and (from + path - hidden).Magnitude < 1e-3 then
					return {
						Instance = {
							IsDescendantOf = function()
								return false
							end,
						},
					}
				end
				return nil
			end,
			GetServerTimeNow = function()
				return clock
			end,
			GetPartBoundsInBox = function()
				return if against then { {} } else {}
			end,
		},
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		OverlapParams = {
			new = function()
				return {}
			end,
		},
		Enum = { RaycastFilterType = { Exclude = 1, Include = 2 } },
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
					NextInteger = function(_, a)
						return a
					end,
				}
			end,
		},
	},
})()

local function newMech(ids: { string }, at): any
	local attributes: { [string]: any } = { Speed = 100 }
	local root = {
		Position = at,
		CFrame = CFrame.new(at),
		AssemblyLinearVelocity = Vector3.zero,
		SetNetworkOwner = function() end,
	}
	local mech: any = { PrimaryPart = root, Destroying = { Once = function() end }, blocks = {} }
	for index, id in ids do
		table.insert(mech.blocks, {
			Name = id,
			Parent = mech,
			Position = at,
			CFrame = CFrame.new(at),
			Size = Vector3.one * 10,
			IsA = function()
				return true
			end,
			GetAttribute = function(_, name)
				return if name == "Index" then index else nil
			end,
		})
	end
	mech.GetChildren = function()
		return mech.blocks
	end
	mech.GetAttribute = function(_, name)
		return attributes[name]
	end
	mech.SetAttribute = function(_, name, value)
		attributes[name] = value
	end
	mech.GetBoundingBox = function()
		return CFrame.new(at), Vector3.one * 100
	end
	return mech
end

-- A bot with these parts and its enemy, which stands `distance` studs ahead of it, toward -z. Neither moves.
local function meet(ids: { string }, distance: number, holds: number?, lag: number?): any
	local mech = newMech(ids, Vector3.zero)
	local enemy = newMech({ "JunkFrame" }, Vector3.new(0, 0, -distance))
	driving, way, against, detours = false, true, false, 0
	Bots.add(mech, { miss = 0, reaction = 0.4, holds = holds or math.huge, lag = lag or 0 }, function()
		return { mech, enemy }
	end)
	return mech, enemy
end

local function leave(mech: any)
	mech.PrimaryPart = nil
end

-- Lets it think for this many seconds. Returns whether it pushed straight toward its enemy all that time.
local function pushes(mech: any, seconds: number, hitting: boolean?): boolean
	local always = true
	for _ = 1, math.round(seconds / THINK) do
		clock += THINK
		if hitting then
			mech:SetAttribute("EnergySpentAt", clock)
		end
		think(THINK)
		always = always and (mech.direction - Vector3.new(0, 0, -1)).Magnitude < 1e-3
	end
	return always
end

local blades = { "JunkBlade", "JunkBlade", "JunkWheel", "JunkWheel" }
local fists = { "JunkFist", "JunkFist", "JunkLeg", "JunkLeg" }
local guns = { "JunkCannon", "JunkMachineGun" }
for _, ids in { blades, fists } do
	for _, wheels in { false, true } do
		-- Big mechs are far apart from middle to middle when they touch, or nearer than a fist reaches.
		for _, distance in { 40, 60, 100, 300, 900 } do
			local mech = meet(ids, distance)
			driving = wheels
			assert(pushes(mech, 1), `A melee bot didn't close in from {distance} studs`)
			leave(mech)
		end
	end
end
-- A mech with guns keeps its distance, as before.
for _, wheels in { false, true } do
	local mech = meet(guns, 300)
	driving = wheels
	assert(not pushes(mech, 1), "A gun bot walked straight into its enemy")
	leave(mech)
end
-- When its blades break off, a bot keeps its distance again.
do
	local mech = meet({ "JunkBlade", "JunkCannon" }, 300)
	assert(pushes(mech, 1))
	table.remove(mech.blocks, 1)
	assert(not pushes(mech, 1), "It still closed in after its blade broke off")
	leave(mech)
end
-- Against its enemy and hitting it, it doesn't move, but that isn't being stuck.
do
	local mech = meet(blades, 80)
	against = true
	assert(pushes(mech, 20, true), "A melee bot backed off the enemy it was cutting")
	assert(detours == 0)
	leave(mech)
end
-- Blades can't miss, so a weaker bot lets go of its enemy sooner, and comes back. In someone's first matches none stays
-- on it for longer than a moment.
do
	local mech = meet(blades, 80, 1)
	against = true
	assert(pushes(mech, 0.9, true) and not pushes(mech, 1, true), "It never let go of its enemy")
	against = false
	pushes(mech, 0.9)
	assert(pushes(mech, 0.3), "It didn't come back")
	leave(mech)
	assert(BotBrain.HARDEST.holds > 2 * BotBrain.easySkill(1).holds and BotBrain.easySkill(1).holds < 1.5)
end
-- Fighting on one spot isn't being wedged between wrecks, so that never sends it back in while it lets go.
do
	local mech = meet(blades, 80, 5.5)
	against = true
	pushes(mech, 5.6, true)
	for _ = 1, 10 do
		assert(not pushes(mech, THINK, true), "It went back in while it let go")
	end
	leave(mech)
end
-- Against it for long without hitting anything, it backs out and comes again.
do
	local mech = meet(blades, 80)
	against = true
	assert(not pushes(mech, 5), "A melee bot pushed on without ever hitting")
	leave(mech)
end
-- The same while it slides along its enemy, too fast to count as stuck anywhere else.
do
	local mech = meet(blades, 80)
	against = true
	local backed = false
	for _ = 1, 50 do
		mech.PrimaryPart.Position += Vector3.new(1, 0, 0)
		think(THINK)
		clock += THINK
		backed = backed or mech.direction.Z > 0
	end
	assert(backed, "A melee bot slid along its enemy without hitting it")
	leave(mech)
end
-- It goes for the closest thing that is left of its enemy, where the middle of the enemy can be empty.
for _, ids in { blades, fists } do
	for _, distance in { 60, 150 } do
		driving, way, against = false, true, false
		local enemy = newMech({ "JunkFrame", "JunkFrame" }, Vector3.new(0, 0, -distance))
		for index, side in { 90, 50 } do
			enemy.blocks[index].CFrame = CFrame.new(side, 0, -distance)
		end
		local mech = newMech(ids, Vector3.zero)
		Bots.add(mech, { miss = 0, reaction = 0.4, holds = math.huge, lag = 0 }, function()
			return { enemy }
		end)
		clock += THINK
		think(THINK)
		-- The near corner of the closer block, which is 10 studs wide.
		local way = Vector3.new(45, 0, 5 - distance).Unit
		assert((mech.direction - way).Magnitude < 1e-3, `{ids[1]} at {distance} studs: it went for {mech.direction}`)
		leave(mech)
	end
end
-- A car or a tank that points away from its enemy slows down until it can turn in as little room as possible, or it would
-- circle around it. Legs turn on the spot anyway.
for steer, share in { car = 0.4, tank = 0, strafe = 1 } do
	for _, side in { 0, 20, 40, 90, 180 } do
		local mech = meet(blades, 200)
		mech:SetAttribute("Steer", steer)
		mech:SetAttribute("TurnRate", 2)
		driving = steer ~= "strafe"
		mech.PrimaryPart.CFrame = CFrame.Angles(0, math.rad(side), 0)
		think(THINK)
		local wanted = if side > 30 then share else 1
		assert(
			math.abs(mech.direction.Magnitude - wanted) < 1e-3,
			`{steer}, {side} degrees: {mech.direction.Magnitude}`
		)
		leave(mech)
	end
end
-- On wheels it can't turn to an enemy that is inside its turning circle, and circled some for more than a minute in a
-- Studio test on 2026-12-24. Buzzsaw is as fast and turns as fast as this one, and reaches 45 to 60 studs ahead with its
-- blades. Wherever the enemy is, it has to get its blades to it within 8 seconds.
do
	local speed, turnRate, tick = 275, 2, 1 / 30
	for _, distance in { 30, 50, 70, 100, 150 } do
		for side = -180, 170, 10 do
			local mech = meet(blades, 0)
			mech:SetAttribute("Steer", "car")
			mech:SetAttribute("Speed", speed)
			mech:SetAttribute("TurnRate", turnRate)
			driving = true
			local root = mech.PrimaryPart
			local heading, going, seconds = math.rad(side), speed, 0
			root.Position = Vector3.new(0, 0, distance)
			while true do
				root.CFrame = CFrame.Angles(0, heading, 0)
				local ahead = root.CFrame.LookVector
				local path = Vector3.zero - root.Position
				local far, aside = path:Dot(ahead), path:Cross(ahead).Magnitude
				if far > 40 and far < 65 and aside < 10 then
					break
				end
				seconds += tick
				assert(seconds < 8, `From {distance} studs and {side} degrees off it never got to its enemy`)
				clock += tick
				think(tick)
				-- It thinks ten times a second, and doesn't turn before the first time.
				local facing = mech.facing or ahead
				local wanted = math.atan2(-facing.X, -facing.Z)
				local off = (wanted - heading + math.pi) % (2 * math.pi) - math.pi
				local turn = turnRate * Steering.turn("car", math.abs(going) / speed) * tick
				heading += math.clamp(off, -turn, turn)
				local push = Steering.drive("car", mech.direction, ahead, facing):Dot(ahead) * speed
				going += math.clamp(push - going, -375 * tick, 375 * tick)
				root.Position += ahead * going * tick
			end
			leave(mech)
		end
	end
end
-- It catches enemies that move, although its body follows its steering 0.4 seconds late and its tires can't turn quickly at
-- full speed. That is how Buzzsaw drove in Studio on 2026-12-25, where it missed by 50 to 80 studs and won 2 of 40 duels. One
-- on legs circles it as bots do, and a car drives away in a wavy line. Without a lag it gets its blades to each within 25
-- seconds. The best bot has one, as a pilot does, so it misses more often, and still gets there within a minute 9 times in 10.
for _, lag in { 0, BotBrain.HARDEST.lag } do
	local speed, turnRate, tick, late = 275, 2, 1 / 30, 0.35
	local most, tries, missed = if lag == 0 then 25 else 60, 0, 0
	for steer, theirs in { strafe = 205, car = 200 } do
		for _, distance in { 350, 700, 1500 } do
			for side = -120, 180, 60 do
				local mech, enemy = meet(blades, 0, nil, lag)
				mech:SetAttribute("Steer", "car")
				mech:SetAttribute("Speed", speed)
				mech:SetAttribute("TurnRate", turnRate)
				tries += 1
				enemy:SetAttribute("Steer", steer)
				driving = true
				local root, body = mech.PrimaryPart, enemy.PrimaryPart
				local heading, steered, seconds = math.rad(side), math.rad(side), 0
				local going = Vector3.zero
				root.Position = Vector3.new(0, 0, distance)
				while true do
					local path = body.Position - root.Position
					local away = path.Unit
					local across = Vector3.new(-away.Z, 0, away.X)
					local sway = 0.7 * math.sin(seconds)
					local run = if steer == "strafe" then across else away * math.cos(sway) + across * math.sin(sway)
					body.AssemblyLinearVelocity = run * theirs
					body.Position += run * theirs * tick
					body.CFrame = CFrame.new(body.Position)
					enemy.blocks[1].Position, enemy.blocks[1].CFrame = body.Position, body.CFrame
					root.CFrame = CFrame.new(root.Position) * CFrame.Angles(0, heading, 0)
					local ahead = root.CFrame.LookVector
					local far, aside = path:Dot(ahead), path:Cross(ahead).Magnitude
					if far > 0 and far < 65 and aside < 25 then
						break
					end
					seconds += tick
					if seconds > most then
						missed += 1
						break
					end
					clock += tick
					think(tick)
					local facing = mech.facing or ahead
					local off = (math.atan2(-facing.X, -facing.Z) - steered + math.pi) % (2 * math.pi) - math.pi
					local turn = turnRate * Steering.turn("car", going.Magnitude / speed) * tick
					steered += math.clamp(off, -turn, turn)
					heading += (steered - heading) * tick / late
					local fast = speed * (if mech.sprinting then 1.4 else 1)
					local wanted = Steering.drive("car", mech.direction, ahead, facing) * fast
					local change = wanted - going
					going += if change.Magnitude > 287 * tick then change.Unit * 287 * tick else change
					root.Position += going * tick
				end
				leave(mech)
			end
		end
	end
	assert(missed <= (if lag == 0 then 0 else tries / 10), `With a lag of {lag} it missed {missed} of {tries}`)
end
-- One on legs also cuts off the way of an enemy that moves, for as long as it takes to get within 60 studs, up to a second.
-- This one walks 100 studs a second and boosts to 140.
for _, case in
	{
		{ steer = "strafe", far = 900, ahead = 1 },
		{ steer = "strafe", far = 130, ahead = 0.5 },
		{ steer = "strafe", far = 60, ahead = 0 },
		{ steer = "strafe", far = 40, ahead = 0 },
	}
do
	local steer, far, ahead = case.steer, case.far, case.ahead
	local mech, enemy = meet(blades, far)
	mech:SetAttribute("Steer", steer)
	mech:SetAttribute("TurnRate", 2)
	driving = steer ~= "strafe"
	enemy.PrimaryPart.AssemblyLinearVelocity = Vector3.new(80, 30, 0)
	clock += THINK
	think(THINK)
	-- Up to 400 studs away it goes for the closest part, 5 studs before the middle.
	local wanted = Vector3.new(80 * ahead, 0, (if far <= 400 then 5 else 0) - far)
	assert((mech.facing - wanted.Unit).Magnitude < 1e-3, `A {steer} {far} studs away goes to {mech.facing}`)
	leave(mech)
end
-- The middle of an enemy without legs is under the ground. It still goes for what it sees of it.
do
	local mech, enemy = meet(fists, 100)
	hidden, aimed = Vector3.new(0, 0, -100), nil
	local shows = Vector3.new(0, 20, -100)
	enemy.blocks[1].Position, enemy.blocks[1].CFrame = shows, CFrame.new(shows)
	assert(pushes(mech, 1, true) and aimed, "It lost sight of an enemy right in front of it")
	hidden = nil
	leave(mech)
end
-- Up close it takes its enemy's weapons first, the closest one, and stays on it until it breaks off. It walks to the
-- closest part of its enemy, and arms punch that one too while no weapon is in their reach of 70 studs. A bot with guns
-- shoots at any part, as before, and here that is always the first one.
do
	local function aim(ids: { string }, distance: number): any
		driving, way, against = false, true, true
		local enemy = newMech({ "JunkFrame", "JunkCannon", "JunkMachineGun" }, Vector3.new(0, 0, -distance))
		for index, x in { 0, 40, -20 } do
			enemy.blocks[index].Position = Vector3.new(x, 0, -distance)
			enemy.blocks[index].CFrame = CFrame.new(x, 0, -distance)
		end
		local mech = newMech(ids, Vector3.zero)
		Bots.add(mech, { miss = 0, reaction = 0, holds = math.huge, lag = 0 }, function()
			return { enemy }
		end)
		pushes(mech, 1, true)
		return mech, enemy
	end
	local mech, enemy = aim(fists, 60)
	assert(aimed.X == -20, `It aims at {aimed}, not at the closest weapon`)
	local ahead = Vector3.new(0, 0, -1)
	assert((mech.facing - ahead).Magnitude < 1e-3 and mech.direction == mech.facing, `It walks to {mech.facing}`)
	-- The other one gets closer, as when they circle each other.
	mech.PrimaryPart.Position = Vector3.new(15, 0, 0)
	pushes(mech, 2, true)
	assert(aimed.X == -20, "It let go of a weapon before that broke off")
	-- Its arms don't get to that one anymore.
	mech.PrimaryPart.Position = Vector3.new(50, 0, 0)
	pushes(mech, 1, true)
	assert(aimed.X == 40, `Its arms don't reach {aimed}`)
	mech.PrimaryPart.Position = Vector3.new(0, 0, 0)
	table.remove(enemy.blocks, 3).Parent = nil
	pushes(mech, 0.2, true)
	assert(aimed.X == 40, "It didn't go on to the next weapon")
	table.remove(enemy.blocks, 2).Parent = nil
	pushes(mech, 0.2, true)
	assert(aimed.X == 0, "Without weapons left it has to aim at the rest")
	leave(mech)
	mech = aim(fists, 100)
	assert(aimed.X == 0, `It aims at {aimed}, and its arms don't get there`)
	leave(mech)
	for _, ids in { fists, guns } do
		local other = aim(ids, if ids == fists then 900 else 100)
		assert(aimed.X == 0, `{ids[1]} aims at {aimed}`)
		leave(other)
	end
end
-- Against a wall that is in the way, it still goes around, also if it shot something just now.
do
	local mech = meet(blades, 300)
	way = false
	pushes(mech, 3, true)
	assert(detours > 0, "A melee bot got stuck pushing a wall")
	leave(mech)
end
-- It leaves an enemy that flies out of its reach for one on the ground, unless that one is much farther away. A bot with guns
-- or one that flies too takes the nearest.
do
	for _, case in
		{
			{ ids = blades, ground = 300, up = false, toGround = true },
			{ ids = fists, ground = 300, up = false, toGround = true },
			{ ids = blades, ground = 1000, up = false, toGround = false },
			{ ids = blades, ground = 300, up = true, toGround = false },
			{ ids = { "JunkCannon" }, ground = 300, up = false, toGround = false },
		}
	do
		local mech = newMech(case.ids, Vector3.zero)
		mech.isFlying = case.up
		local flyer = newMech({ "JunkFrame" }, Vector3.new(0, 120, -160))
		flyer.isFlying = true
		local walker = newMech({ "JunkFrame" }, Vector3.new(0, 0, case.ground))
		driving, way, against = false, true, false
		Bots.add(mech, { miss = 0, reaction = 0.4, holds = math.huge, lag = 0 }, function()
			return { mech, flyer, walker }
		end)
		clock += THINK
		think(THINK)
		assert(mech.facing.Z > 0 == case.toGround, `{case.ids[1]}, {case.ground} studs: it went for the wrong enemy`)
		leave(mech)
	end
end
-- On its way in it holds the boost key, and its thrusters burn on every screen. An empty meter lasts 5 seconds and needs the
-- key let go to fill, 1 second and then 2.5 for half of it.
do
	local mech = meet(fists, 900)
	-- It doesn't move here, and this way it doesn't count as stuck.
	against = true
	pushes(mech, 1, true)
	assert(mech.boosting and mech.sprinting and mech:GetAttribute("Thrusting") == true, "It didn't boost on its way in")
	pushes(mech, 3.5, true)
	assert(mech.boosting and mech.sprinting, "It stopped boosting with some left")
	pushes(mech, 1.5, true)
	assert(not mech.boosting and not mech:GetAttribute("Thrusting"), "It held the key with an empty meter")
	pushes(mech, 2, true)
	assert(not mech.boosting, "It didn't let the meter fill")
	pushes(mech, 2, true)
	assert(mech.boosting and mech.sprinting, "It never boosted again")
	leave(mech)
end
-- Not close to its enemy, where a car lets go sooner than a walker, nor while it backs out, and never with guns only.
do
	for steer, distances in { car = { 370, 380 }, strafe = { 60, 70 } } do
		for index, distance in distances do
			local mech = meet(blades, distance)
			mech:SetAttribute("Steer", steer)
			pushes(mech, 1)
			assert(mech.boosting == (index == 2), `A {steer} at {distance} studs boosts: {mech.boosting}`)
			leave(mech)
		end
	end
	local mech = meet(blades, 300, 1)
	against = true
	pushes(mech, 1.5, true)
	assert(mech.direction.Z > 0 and not mech.boosting, "It boosted while it backed out")
	leave(mech)
	mech = meet(guns, 900)
	pushes(mech, 1)
	assert(not mech.boosting, "A gun bot boosted")
	leave(mech)
end
-- An enemy that runs gets no breather: it boosts on at any distance, also while it cuts. In a test in Studio on 2026-12-24
-- mechs with guns backed away at the same speed and kept firing, and Buzzsaw's blades barely touched them.
do
	for _, case in { { away = 100, boosts = true }, { away = 10, boosts = false }, { away = -100, boosts = false } } do
		for _, steer in { "car", "strafe" } do
			local mech, enemy = meet(blades, 30)
			mech:SetAttribute("Steer", steer)
			against = true
			enemy.PrimaryPart.AssemblyLinearVelocity = Vector3.new(0, 0, -case.away)
			pushes(mech, 1, true)
			assert(mech.boosting == case.boosts, `A {steer} whose enemy leaves at {case.away} boosts: {mech.boosting}`)
			leave(mech)
		end
	end
end
-- Thrusters push for as long as the key is held, so with some it never lets go to fill the meter. Ones that push it back
-- or up don't help.
do
	for _, case in { { push = Vector3.new(0, 0, -40), holds = true }, { push = Vector3.new(0, 40, 40), holds = false } } do
		local mech = meet(blades, 900)
		mech:SetAttribute("Push", case.push)
		against = true
		pushes(mech, 6.5, true)
		assert(mech.boosting == case.holds, `With thrusters that push {case.push}, it holds the key: {mech.boosting}`)
		leave(mech)
	end
end
-- "The arena closes in" (DESIGN): outside the circle it walks back in first, also a melee bot that is right against its enemy
-- and hits it. Inside it fights on.
for _, ids in { blades, fists } do
	for _, wheels in { false, true } do
		local mech = meet(ids, 80)
		driving, against = wheels, true
		assert(pushes(mech, 2, true))
		siblings.ArenaStorm.way = function()
			return Vector3.new(500, 0, 0)
		end
		-- It stands still here, so any longer and it would think that it's stuck.
		for _ = 1, 10 do
			clock += THINK
			think(THINK)
		end
		assert(mech.direction.X > 0.9, "A melee bot outside the circle stayed on its enemy")
		siblings.ArenaStorm.way = function() end
		assert(pushes(mech, 1, true), "It didn't come back to its enemy")
		leave(mech)
	end
end

print("ok: melee bots boost in, stay on the enemy they hit, and go back to keeping their distance")
