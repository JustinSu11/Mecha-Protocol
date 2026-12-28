--!strict
-- What a shot shows where it ends, played through the client's code. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local ShotFx = require("../src/shared/ShotFx")
local Vector3 = roblox.Vector3

-- Every effect that showed, with the place it showed at, the block it stuck to, and whether it shows from any distance.
local shown: { { effect: any, at: any, on: any, always: boolean? } } = {}
-- What the device finds where a shot ends.
local surface: any = nil
local fire: ((any) -> ())? = nil

local mechs = { Name = "Mechs" }
local function mech(name: string): any
	return {
		Name = name,
		Parent = mechs,
		IsA = function(_, class)
			return class == "Model"
		end,
		GetAttribute = function() end,
	}
end
local mine, enemy = mech("1"), mech("2")
local function nothing() end

local stubs: { [string]: any } = {
	Barrel = {},
	Bursts = {
		look = function(gun)
			return ShotFx.of(gun.Name, nil)
		end,
		show = function(effect, at, _, places)
			table.insert(shown, {
				effect = effect,
				at = at,
				on = places and places.on,
				always = places and places.always,
			})
		end,
		facing = function(position, normal)
			return { Position = position, LookVector = normal }
		end,
		isOwn = function(gun)
			return gun.Parent.Name == "1"
		end,
		play = nothing,
		floor = nothing,
	},
	GameSounds = { play = nothing, hit = nothing },
	Missiles = { listen = nothing },
	Shells = {},
	-- Without a bubble that this device knows, every shot is on the armor.
	Shields = {
		struck = function()
			return nil, true
		end,
		light = nothing,
	},
	Walk = { rock = nothing },
}
local event = {
	IsA = function()
		return true
	end,
	OnClientEvent = {
		Connect = function(_, run)
			fire = run
		end,
	},
}
local services: { [string]: any } = {
	Players = { LocalPlayer = { UserId = 1 } },
	ReplicatedStorage = {
		WaitForChild = function(_, name)
			return if name == "Shared"
				then {
					WaitForChild = function(_, module)
						return module
					end,
				}
				else event
		end,
		FindFirstChild = nothing,
	},
}
luau.load(fs.readFile("src/client/Hits.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name)
			return stubs[name] or (require)(`../src/shared/{name}`)
		end,
		workspace = {
			FindFirstChild = function(_, name)
				return if name == "Mechs" then mechs else nil
			end,
			Raycast = function()
				return surface
			end,
		},
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Enum = { RaycastFilterType = { Exclude = 0 } },
		CFrame = roblox.CFrame,
		Vector3 = Vector3,
		task = {
			spawn = nothing,
			delay = function(_, run, ...)
				run(...)
			end,
		},
	},
})().start()
assert(fire, "It doesn't listen for shots")

local FROM, TO = Vector3.zero, Vector3.new(0, 0, -100)
-- The effects of one shot of this gun. `soaked` is there when the server says that it hit a mech, and is the share of the
-- damage that the shield took.
local function shoot(id: string, soaked: number?, by: any): { { effect: any, at: any, on: any, always: boolean? } }
	table.clear(shown)
	assert(fire)({
		{ gun = { Name = id, Parent = by or mine, Position = FROM }, from = FROM, to = TO, soaked = soaked },
	})
	return shown
end

local guns = { JunkCannon = "Slug", JunkMachineGun = "Hit", JunkScattergun = "Hit", JunkRailgun = "Rail" }
for id, name in guns do
	-- On a mech, the hit shows on the block that was hit.
	local block = { Name = "Block", Parent = enemy, CFrame = roblox.CFrame.new(TO) }
	surface = { Instance = block, Position = TO, Normal = Vector3.zAxis }
	local onMech = shoot(id, 0)
	assert(#onMech == 1 and onMech[1].effect == ShotFx.of(id, nil).hits[name], `{id}: no hit shows on a mech`)
	assert(onMech[1].on == block, `{id}: its dent doesn't move with the mech`)
	-- The server counted damage, but here the part has moved on or broken off. In Studio, 2 of 8 such cannon hits showed
	-- nothing (2026-12-24).
	surface = nil
	local moved = shoot(id, 0)
	assert(
		#moved == 1 and moved[1].effect == ShotFx.of(id, nil).hits[name],
		`{id}: a hit that does damage shows nothing`
	)
	assert(
		moved[1].at.Position == TO and moved[1].at.LookVector == Vector3.zAxis,
		`{id}: its sparks fly away from the gun`
	)
	assert(#shoot(id, 1) == 0, `{id}: the shield took all of it, but the armor shows a hit`)
	assert(#shoot(id, nil) == 0, `{id}: a shot into the sky hits something`)
	-- What was behind the part is not what it hit, so the shield still counts.
	surface = {
		Instance = { Name = "Wall", Parent = { Name = "Map" }, CFrame = roblox.CFrame.new(TO) },
		Position = TO,
		Normal = Vector3.zAxis,
		Material = { Name = "Metal" },
	}
	assert(#shoot(id, 1) == 0, `{id}: the shield took all of it, but what is behind the mech shows a hit`)
	assert(#shoot(id, 0) == 1, `{id}: a hit that does damage shows nothing in front of a wall`)
end

-- Guns reach up to 3,000 studs, and other effects end at 1,500. Players see what their own shots do however far away it
-- is, on a mech, on the ground, and where the part has moved on. Those of others stay cut, or 32 mechs cost too much.
local third = mech("3")
for _, id in { "JunkCannon", "JunkMachineGun", "JunkScattergun", "JunkRailgun", "JunkLauncher" } do
	local ground = { Name = "Ground", Parent = { Name = "Map" }, CFrame = roblox.CFrame.new(TO) }
	local block = { Name = "Block", Parent = enemy, CFrame = roblox.CFrame.new(TO) }
	for name, what in { ground = ground, block = block, moved = false } :: { [string]: any } do
		surface = if what
			then { Instance = what, Position = TO, Normal = Vector3.yAxis, Material = { Name = "Sand" } }
			else nil
		for _, by in { mine, third } do
			local soaked = if what == ground then nil else 0
			for _, one in shoot(id, soaked, by) do
				assert((one.always == true) == (by == mine), `{id}, {name}: always is {one.always} for mech {by.Name}`)
			end
			assert(#shown > 0, `{id}, {name}: nothing shows`)
		end
	end
end
print("ok: every hit that does damage shows, a shot into the sky doesn't, and own hits show from any distance")
