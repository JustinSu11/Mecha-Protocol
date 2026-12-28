--!strict
-- What a bot fires, with the real code for the bots and their weapon choice. The mech stands still, and the weapons only
-- note which kind the bot picked.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local THINK = 0.1

local clock = 0
local think: (number) -> ()
local shots: { { kind: string, at: number, target: any } } = {}
local airborne = false
-- An arm punches what is within 70 studs, from DESIGN. The real reach has its own test.
local PunchReach = {
	find = function(mech, _, at)
		return if (at - mech.PrimaryPart.Position).Magnitude <= 70 then at else nil
	end,
}
local services: { [string]: any } = {
	ReplicatedStorage = {
		Shared = {
			Aim = require("../src/shared/Aim"),
			Flight = require("../src/shared/Flight"),
			MechDrive = {
				step = function() end,
				burning = function()
					return Vector3.zero
				end,
				tipWait = function() end,
				forget = function() end,
				isFlying = function()
					return false
				end,
			},
			Pace = require("../src/shared/Pace"),
			Parts = require("../src/shared/Parts"),
			PunchReach = PunchReach,
			Saw = require("../src/shared/Saw"),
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
	BotBrain = require("../src/server/BotBrain"),
	-- Nothing is in the way in this test.
	ArenaWays = {
		toward = function() end,
		forget = function() end,
	},
	Detour = {
		needed = function()
			return false
		end,
		isClear = function()
			return true
		end,
	},
	Remotes = { Fire = { show = function() end } },
	-- No circle closes here.
	ArenaStorm = {
		way = function() end,
		holds = function()
			return true
		end,
	},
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
			return airborne
		end,
		fire = function(mech, target)
			table.insert(shots, { kind = mech:GetAttribute("Weapon"), at = clock, target = target })
			return {}
		end,
	},
}
-- A wreck hides everything of the enemy that is lower than this.
local wreck = -math.huge
local other = {
	Instance = {
		IsDescendantOf = function()
			return false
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
			Raycast = function(_, from, way)
				return if (from + way).Y < wreck then other else nil
			end,
			GetServerTimeNow = function()
				return clock
			end,
			-- Nobody ever touches.
			GetPartBoundsInBox = function()
				return {}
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
					NextInteger = function(_, low, high)
						return math.random(low, high)
					end,
				}
			end,
		},
	},
})()

local function newMech(ids: { string }, at): any
	-- The game gives every mech its speed when it builds it.
	local attributes: { [string]: any } = { Speed = 100, PushAhead = 0 }
	local root = {
		Position = at,
		CFrame = CFrame.new(at),
		AssemblyLinearVelocity = Vector3.zero,
		SetNetworkOwner = function() end,
	}
	local mech: any = { PrimaryPart = root, Destroying = { Once = function() end } }
	local blocks = {}
	for index, id in ids do
		table.insert(blocks, {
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
		return blocks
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

-- Lets a bot with these guns fight an enemy `distance` studs off for a minute. Returns the kinds it fired, and the
-- shortest time it stayed with one before it moved on.
local function fight(ids: { string }, distance: number, speed: number?, inAir: boolean?): (string, number)
	local mech = newMech(ids, Vector3.zero)
	local enemy = newMech({ "JunkFrame" }, Vector3.new(0, 0, -distance))
	enemy.PrimaryPart.AssemblyLinearVelocity = Vector3.new(speed or 0, 0, 0)
	airborne = inAir == true
	shots = {}
	Bots.add(mech, { miss = 0, reaction = 0.4 }, function()
		return { mech, enemy }
	end)
	for _ = 1, 60 / THINK do
		clock += THINK
		think(THINK)
	end
	mech.PrimaryPart = nil
	local used: { string } = {}
	local shortest, since = math.huge, 0
	for index, shot in shots do
		if not table.find(used, shot.kind) then
			table.insert(used, shot.kind)
		end
		if index == 1 or shot.kind ~= shots[index - 1].kind then
			if index > 1 then
				shortest = math.min(shortest, shot.at - since)
			end
			since = shot.at
		end
	end
	table.sort(used)
	return table.concat(used, " "), shortest
end

-- The bot walker with a cannon, a machine gun and two fists. It fired only its cannon, at any distance.
local brawler = { "JunkCannon", "JunkMachineGun", "JunkFist", "JunkFist" }
assert(fight(brawler, 3200) == "", "It fired at a mech that nothing it carries can reach")
assert(fight({ "JunkScattergun", "JunkCannon" }, 1500) == "Cannon", "At 1,500 studs only the cannon reaches")
local used, shortest = fight(brawler, 600)
assert(used == "Cannon MachineGun", `In reach of both guns it fired: {used}`)
-- A slow gun needs time: a missile alone locks for 2.5 seconds.
assert(shortest >= 3, "It switches guns too fast for a slow one to fire")
assert(fight(brawler, 50) == "Fist", "Close enough to punch, it has to punch")

-- The artillery mech fired only its mortar, which lands 2 seconds late.
local artillery = { "JunkMortar", "JunkMachineGun", "JunkMissile" }
assert(fight(artillery, 1000, 40) == "MachineGun Missile", "Against a moving mech it should use the other two")
assert(fight(artillery, 1000, 0) == "MachineGun Missile Mortar", "Against one that stands still, all three")
assert(fight(artillery, 2400, 40) == "Missile", "The machine gun doesn't reach that far")
assert(fight({ "JunkMortar", "JunkMachineGun" }, 2400, 40) == "Mortar", "Only the mortar reaches that far")

-- The walker against flyers fired only flak, which does little to a mech on the ground.
local guard = { "JunkFlak", "JunkCannon" }
assert(fight(guard, 800) == "Cannon", "On the ground the cannon suits")
assert(fight(guard, 800, 40, true) == "Flak", "In the air flak suits")
assert(fight(guard, 2300) == "Flak", "Past the cannon's reach flak is what there is")

assert(fight({ "JunkBlade" }, 100) == "", "A mech without guns has nothing to fire")

-- An enemy behind a wreck, with only its top part above it. A player shoots at what sticks out, so a bot does too, and
-- not at the wreck in front of the rest.
local function ambush(height: number): number
	wreck = height
	local mech = newMech({ "JunkCannon" }, Vector3.zero)
	local enemy = newMech({ "JunkFrame", "JunkFrame", "JunkFrame", "JunkCannon" }, Vector3.new(0, 0, -300))
	enemy:GetChildren()[4].Position = Vector3.new(0, 40, -300)
	airborne = false
	shots = {}
	Bots.add(mech, { miss = 0, reaction = 0.4 }, function()
		return { mech, enemy }
	end)
	for _ = 1, 20 / THINK do
		clock += THINK
		think(THINK)
	end
	mech.PrimaryPart = nil
	for _, shot in shots do
		assert(shot.target.Y >= height, "It shot at the wreck instead of the part above it")
	end
	wreck = -math.huge
	return #shots
end
-- It thinks ten times a second and reacts within half a second, so it shoots for most of the 20 seconds.
assert(ambush(30) > 100, "It doesn't see a mech that sticks out from behind a wreck")
assert(ambush(50) == 0, "It shoots at a mech that is hidden completely")

-- It shoots at a mech in the open, and then that one ducks behind a wreck until only its top shows. It doesn't go on
-- shooting at a part that is hidden now.
do
	wreck = -math.huge
	local mech = newMech({ "JunkCannon" }, Vector3.zero)
	local enemy = newMech({ "JunkFrame", "JunkFrame", "JunkFrame", "JunkCannon" }, Vector3.new(0, 0, -300))
	enemy:GetChildren()[4].Position = Vector3.new(0, 40, -300)
	Bots.add(mech, { miss = 0, reaction = 0.4 }, function()
		return { mech, enemy }
	end)
	local function wait(seconds: number)
		for _ = 1, seconds / THINK do
			clock += THINK
			think(THINK)
		end
	end
	for _ = 1, 20 do
		wreck = -math.huge
		wait(2)
		wreck = 30
		shots = {}
		wait(2)
		for _, shot in shots do
			assert(shot.target.Y >= 30, "It shoots at a part that ducked behind the wreck")
		end
	end
	mech.PrimaryPart = nil
	wreck = -math.huge
end

print(
	"ok: bots use the gun that suits, all kinds they carry, punch up close, shoot what sticks out and hold fire out of reach"
)
