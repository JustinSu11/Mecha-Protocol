--!strict
-- What a shot sounds like where it ends, played through the client's code without Studio.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local ShotFx = require("../src/shared/ShotFx")
local Vector3 = roblox.Vector3

local heard: { string } = {}
local surface: any = nil
local show: ((any) -> ())? = nil
local shown: ((any) -> ())? = nil

local mechs = { Name = "Mechs" }
local function mech(name: string): any
	local new: { [string]: any } = { Name = name, Parent = mechs }
	function new.IsA(_, class)
		return class == "Model"
	end
	function new.GetAttribute()
		return nil
	end
	return new
end
local mine, enemy = mech("1"), mech("2")
local function gun(id: string): any
	return { Name = id, Parent = mine, Position = Vector3.zero }
end
local function block(parent: any, material: string): any
	return {
		Instance = { Name = "Block", Parent = parent, CFrame = roblox.CFrame.new(0, 0, -100) },
		Position = Vector3.new(0, 0, -100),
		Normal = Vector3.yAxis,
		Material = { Name = material },
	}
end

local stubs: { [string]: any } = {
	Barrel = {},
	Bursts = {
		look = function(of)
			return ShotFx.of(of.Name, nil)
		end,
		show = function() end,
		facing = function() end,
		play = function() end,
		floor = function() end,
	},
	GameSounds = {
		play = function(name)
			table.insert(heard, name)
		end,
		hit = function(on, _, _, id)
			table.insert(heard, `{id} on {on.Name}`)
		end,
		voiced = function(name)
			table.insert(heard, name)
		end,
	},
	Missiles = {
		listen = function(run)
			show = run
		end,
	},
	Shells = {},
	-- Without a bubble that this device knows, every shot is on the armor.
	Shields = {
		struck = function()
			return nil, true
		end,
	},
	Walk = { rock = function() end },
}
local event = {
	IsA = function()
		return true
	end,
	OnClientEvent = {
		Connect = function(_, run)
			shown = run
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
		FindFirstChild = function()
			return nil
		end,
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
			spawn = function() end,
			-- A shot is heard once it gets there.
			delay = function(_, run, ...)
				run(...)
			end,
		},
	},
})().start()
assert(show and shown, "It doesn't listen for shots")

-- What is heard of one shot of this gun that ends on `hit`. `soaked` is there when the server says that it hit a mech.
local function shoot(id: string, hit: any, soaked: number?): string
	table.clear(heard)
	surface = hit
	assert(shown)({ { gun = gun(id), from = Vector3.zero, to = Vector3.new(0, 0, -100), soaked = soaked } })
	return table.concat(heard, ", ")
end

local map = { Name = "Map" }
-- Justin on 2026-12-24, on a cannon's shell: "if it hits metal than B if it hits terrain then A".
assert(shoot("JunkCannon", block(map, "Ground")) == "CannonGround")
assert(shoot("JunkCannon", block(map, "Rock")) == "CannonGround", "A slope of rock sounds like metal")
assert(shoot("JunkCannon", block(map, "CorrodedMetal")) == "CannonHit")
assert(shoot("JunkCannon", block(enemy, "Metal"), 0) == "JunkCannon on 2")
assert(shoot("JunkMachineGun", block(map, "Ground")) == "" and shoot("JunkRailgun", block(map, "Metal")) == "")
assert(shoot("JunkCannon", block({ Name = "Dome" }, "ForceField")) == "DomeHit")
assert(shoot("JunkCannon", nil) == "", "A shot into the sky is heard")
-- The server counted damage, but the part has moved on or broken off here. In Studio, 2 of 8 such hits were silent.
assert(shoot("JunkCannon", nil, 0) == "JunkCannon on JunkCannon", "A hit that does damage is silent")
assert(
	shoot("JunkCannon", block(map, "Ground"), 0) == "JunkCannon on JunkCannon",
	"It sounds like what is behind the mech"
)
assert(shoot("JunkMachineGun", nil, 1) == "ShieldHit", "The shield took all of it")
assert(shoot("JunkMachineGun", nil, 0.5) == "ShieldHit, JunkMachineGun on JunkMachineGun")
assert(shoot("JunkRepairBeam", nil, 0) == "", "A repair beam sounds like a hit")
print("ok: every hit on a mech is heard, and a cannon's shell sounds like what it lands on")
