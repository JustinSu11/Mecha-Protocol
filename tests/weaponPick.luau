--!strict
-- Weapon switching, from "Weapon switching" in docs/DESIGN.md.
local Parts = require("../src/shared/Parts")
local WeaponPick = require("../src/shared/WeaponPick")

local build = { "JunkFrame", "JunkFrame", "JunkMachineGun", "JunkLeg", "JunkCannon", "JunkMachineGun", "JunkFlak" }
local kinds = WeaponPick.kinds(build)
assert(#kinds == 3, "Three kinds of weapon: machine guns, cannons and flak")
assert(kinds[1] == "MachineGun" and kinds[2] == "Cannon" and kinds[3] == "Flak", "In the order they were built")

assert(WeaponPick.firing(kinds, nil) == "MachineGun", "A mech that hasn't picked fires its first kind")
assert(WeaponPick.firing(kinds, "Cannon") == "Cannon", "The picked kind fires")
assert(WeaponPick.firing(kinds, "Railgun") == "MachineGun", "A kind the mech lost falls back to the first")
assert(WeaponPick.firing({}, "Cannon") == nil, "No weapon left, nothing fires")

assert(WeaponPick.step(kinds, "Flak", 1) == "MachineGun", "The D-pad goes round to the first")
assert(WeaponPick.step(kinds, "MachineGun", -1) == "Flak", "and back to the last")
assert(WeaponPick.step(kinds, "MachineGun", 1) == "Cannon", "one step at a time")

-- What bots pick from, with the ranges in DESIGN: a cannon and a machine gun reach 2,260 studs, a scattergun 750, a mortar 2,850 and flak
-- 3,000.
local function suited(ids: { string }, distance: number, isStill: boolean, isAirborne: boolean): string
	return table.concat(WeaponPick.suited(ids, distance, isStill, isAirborne), " ")
end
assert(suited(build, 500, false, false) == "MachineGun Cannon", "Close up, every gun that reaches, but no flak")
assert(
	suited({ "JunkScattergun", "JunkCannon" }, 1500, false, false) == "Cannon",
	"A scattergun doesn't reach 1,500 studs"
)
assert(suited(build, 2400, false, false) == "Flak", "At 2,400, only flak reaches")
assert(suited(build, 9000, false, false) == "", "Nothing shoots at what is out of reach")
assert(suited(build, 500, false, true) == "Flak", "Flak answers a mech in the air")
-- A mortar lands 2 seconds late, so it is for a mech that stands still.
local artillery = { "JunkMortar", "JunkMachineGun", "JunkMissile" }
assert(suited(artillery, 800, true, false) == "Mortar MachineGun Missile")
assert(suited(artillery, 800, false, false) == "MachineGun Missile", "A mortar walks behind a mech that moves")
assert(suited(artillery, 2400, false, false) == "Missile", "At 2,400 studs the machine gun is out")
assert(suited({ "JunkMortar", "JunkMachineGun" }, 2400, false, false) == "Mortar", "unless nothing else reaches")
-- An arm only punches what it can reach, which `PunchReach` decides.
assert(suited({ "JunkFist", "JunkCannon" }, 40, false, false) == "Cannon")

assert(WeaponPick.label("MachineGun") == "Machine gun", "Names read as words")
assert(WeaponPick.label("Cannon") == "Cannon")
assert(WeaponPick.kindOf("JunkFrame") == nil, "A frame is no weapon")

-- Danny's agent saw six kinds run off a 684 pixel wide window. A mech can carry every kind there is, so all of them
-- have to fit on a small window and on a phone, and each stay at least 44 pixels wide, so a thumb can hit it.
local all: { string } = {}
for id in Parts.list do
	table.insert(all, id)
end
local most = #WeaponPick.kinds(all)
assert(most >= 9, "Guns come in at least nine kinds")
for _, screen in { { room = 684 - 48, wide = 104 }, { room = 685 - 34, wide = 78 } } do
	for count = 2, most do
		local each = WeaponPick.width(count, screen.wide, screen.room)
		assert(each * count <= screen.room, `{count} kinds run off the screen`)
		assert(each >= 44, `{count} kinds are too narrow to tap`)
	end
	assert(WeaponPick.width(3, screen.wide, screen.room) == screen.wide, "Three kinds keep the size of the design")
end

-- On a PC the row is at the bottom, between the Power, 20 to 320 from the left, and the round dials, whose left edge is
-- 174 from the right, or 258 with an ability. Danny's agent saw it on both at 684 wide (HANDOFF D92).
for width = 600, 2560, 4 do
	for _, dials in { 174, 258 } do
		for count = 2, most do
			local left, each = WeaponPick.between(count, 104, 64, 328, width - dials - 8, width)
			local case = `{count} kinds at the bottom of a screen {width} wide`
			if left then
				assert(left > 320, `{case} cover the Power`)
				assert(left + count * each < width - dials, `{case} cover the dials`)
				assert(each >= 64, `{case} are smaller than the design`)
			end
		end
	end
end
assert(WeaponPick.between(most, 104, 64, 328, 684 - 182, 684) == nil, "No room at 684 wide, so the row goes up")
local start, each = WeaponPick.between(3, 104, 64, 328, 1920 - 182, 1920)
assert(start == 960 - 156 and each == 104, "Three kinds stay in the middle of a big screen, as in the design")
start = WeaponPick.between(5, 104, 64, 328, 1280 - 266, 1280)
assert(start == 640 - 260, "and five on a common one")

-- At the top, twelve kinds on a 684 wide window start 24 from the left, under the match lines, which end 72 down. The
-- first picture covered the Scrap there (HANDOFF D92). Three kinds stay at the right, at the height of the design.
assert(WeaponPick.below(62, 24, 130, 72) == 72, "The row starts below the lines it reaches under")
assert(WeaponPick.below(62, 440, 130, 72) == 62, "and keeps its height where it doesn't reach them")
assert(WeaponPick.below(62, 24, 130, 50) == 62, "or where they end above it")
print("ok: weapon switching")

-- A kind keeps its place and its key from fight to fight, also when guns are shot off and repaired: "Kinds come in
-- build order" in docs/DESIGN.md. The server's real code builds the mech and fires it. Only Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3
local function nothing() end

roblox.implementMethod("Model", "PivotTo", nothing)
roblox.implementMethod("Model", "GetBoundingBox", function(model)
	return model.PrimaryPart.CFrame, Vector3.new(60, 100, 40)
end)
roblox.implementProperty("Instance", "Destroying", function()
	return { Once = nothing }
end, nothing)

local function folder(path: string)
	return setmetatable({ FindFirstChild = nothing }, {
		__index = function(_, name: string)
			return { path = `{path}/{name}` }
		end,
	})
end
local services: { [string]: any } = {
	ReplicatedStorage = { Shared = folder("src/shared"), FindFirstChild = nothing },
	PhysicsService = { RegisterCollisionGroup = nothing, CollisionGroupSetCollidable = nothing },
	RunService = {},
}
-- Shots fly into empty air, and the ground is right under every mech.
local world = {
	Raycast = function(_, _, ray)
		return if ray.Unit.Y < -0.99 then {} else nil
	end,
	GetServerTimeNow = function()
		return 0
	end,
}
local now = 100
local loaded: { [string]: any } = {
	["src/server/MechHealth"] = {
		hasPassive = function()
			return false
		end,
		enemiesOf = function()
			return {}
		end,
	},
	["src/server/Practice"] = {
		limit = function(_, _, path)
			return path
		end,
	},
}
local function load(path: string): any
	if loaded[path] == nil then
		local environment: { [string]: any } = {
			game = {
				GetService = function(_, name: string)
					return services[name]
				end,
			},
			script = { Parent = folder("src/server") },
			workspace = world,
			os = {
				clock = function()
					return now
				end,
			},
			task = { spawn = nothing, delay = nothing },
			RaycastParams = {
				new = function()
					return {}
				end,
			},
			Random = {
				new = function()
					return {
						NextNumber = function()
							return 0.5
						end,
					}
				end,
			},
			require = function(module: any)
				return load(if type(module) == "string" then `src/shared/{string.sub(module, 3)}` else module.path)
			end,
		}
		for _, name in { "CFrame", "Vector3", "Vector2", "Color3", "Enum", "Instance", "PhysicalProperties" } do
			environment[name] = roblox[name]
		end
		environment.Instance = {
			new = function(class: string)
				return Instance.new(class)
			end,
		}
		loaded[path] = luau.load(fs.readFile(`{path}.luau`), {
			debugName = path,
			environment = setmetatable(environment, { __index = getfenv() }),
		})()
	end
	return loaded[path]
end

local MechAssembly, Weapons = load("src/server/MechAssembly"), load("src/server/Weapons")
local Pick = load("src/shared/WeaponPick")

-- A cannon, a machine gun and a second cannon, built in this order.
local built = table.clone(load("src/shared/StarterKit").build)
table.insert(built, { id = "JunkMachineGun", parent = 4, cell = { x = -3, y = 2, z = 0 }, face = 3 })
table.insert(built, { id = "JunkCannon", parent = 4, cell = { x = -1, y = 3, z = 0 }, face = 1 })
local mech = MechAssembly.create(built, CFrame.identity)
mech:SetAttribute("Armed", true)
-- Lune doesn't work the position out from the frame, as Roblox does.
for _, block in mech:GetChildren() do
	if block:IsA("BasePart") then
		block.Position = block.CFrame.Position
	end
end

local function gunsOf(id: string): { any }
	local found = {}
	for _, block in mech:GetChildren() do
		if block.Name == id then
			table.insert(found, block)
		end
	end
	table.sort(found, function(a, b)
		return a:GetAttribute("Index") < b:GetAttribute("Index")
	end)
	return found
end
-- Holds the trigger after every gun has reloaded, and returns the kinds of gun that fired.
local press = 0
local function fire(): string
	now += 10
	press += 1
	mech:SetAttribute("EnergyLeft", nil)
	mech:SetAttribute("EnergySpentAt", nil)
	local fired: { string } = {}
	for _, shot in Weapons.fire(mech, Vector3.new(0, 50, -1000), press) do
		local kind = Pick.kindOf(shot.gun.Name)
		if not table.find(fired, kind) then
			table.insert(fired, kind)
		end
	end
	return table.concat(fired, " and ")
end
local function row(): string
	return table.concat(Pick.carried(mech), " ")
end

assert(row() == "Cannon MachineGun", `A fresh mech has its kinds in build order, not {row()}`)
assert(fire() == "Cannon", "A fresh mech fires its first kind")
local first, second = gunsOf("JunkCannon")[1], gunsOf("JunkCannon")[2]
first.Parent = nil
assert(row() == "Cannon MachineGun", `Losing one of two cannons swapped the keys: {row()}`)
local fired = fire()
assert(fired == "Cannon", `One cannon is left, but {fired} fires`)

second.Parent = nil
assert(row() == "MachineGun", "A kind with no gun left drops out")
assert(table.find(Pick.all(mech), "MachineGun") == 2, "The machine gun stays on key 2 when the cannons are gone")
assert(fire() == "MachineGun", "With no cannon left, the next kind fires")

second.Parent = mech
assert(row() == "Cannon MachineGun", `A repaired cannon takes its old place, not {row()}`)
assert(fire() == "MachineGun", "A repair doesn't take the machine gun away from a pilot who is firing it")
print("ok: weapon kinds keep their order and keys")

-- A missile launcher locks on for 2.5 seconds once, and then keeps firing for as long as the trigger is held, as in
-- "Balance from Robocraft" in docs/DESIGN.md.
local missiles = table.clone(load("src/shared/StarterKit").build)
table.insert(missiles, { id = "JunkMissile", parent = 4, cell = { x = -3, y = 2, z = 0 }, face = 3 })
local launcher = MechAssembly.create(missiles, CFrame.identity)
launcher:SetAttribute("Armed", true)
launcher:SetAttribute("Weapon", "Missile")
for _, block in launcher:GetChildren() do
	if block:IsA("BasePart") then
		block.Position = block.CFrame.Position
	end
end
-- Holds the trigger for so many seconds, and returns when it fired, in seconds from the start.
local function hold(seconds: number): { number }
	press += 1
	local from, times = now, {}
	for _ = 0, seconds * 10 do
		launcher:SetAttribute("EnergyLeft", nil)
		launcher:SetAttribute("EnergySpentAt", nil)
		if #Weapons.fire(launcher, Vector3.new(0, 50, -1000), press) > 0 then
			table.insert(times, now - from)
		end
		now += 0.1
	end
	return times
end
now += 10
local volleys = hold(6)
assert(#volleys >= 3, `A held trigger fires {#volleys} times in 6 seconds`)
assert(math.abs(volleys[1] - 2.5) < 0.11, `The first missile leaves after {volleys[1]} seconds, not 2.5`)
for index = 2, #volleys do
	local wait = volleys[index] - volleys[index - 1]
	assert(wait < 2.4, `The launcher locked on again, for {wait} seconds`)
end
now += 10
assert(math.abs(hold(4)[1] - 2.5) < 0.11, "Letting go gives the lock up")
print("ok: a missile launcher locks on once")
