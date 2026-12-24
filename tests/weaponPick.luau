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

-- What bots pick from, with the ranges in DESIGN: a cannon reaches 2,000 studs, a machine gun 1,200 and flak 2,500.
local function suited(ids: { string }, distance: number, isStill: boolean, isAirborne: boolean): string
	return table.concat(WeaponPick.suited(ids, distance, isStill, isAirborne), " ")
end
assert(suited(build, 500, false, false) == "MachineGun Cannon", "Close up, every gun that reaches, but no flak")
assert(suited(build, 1500, false, false) == "Cannon", "At 1,500 studs, only the cannon of those")
assert(suited(build, 2400, false, false) == "Flak", "At 2,400, only flak reaches")
assert(suited(build, 9000, false, false) == "", "Nothing shoots at what is out of reach")
assert(suited(build, 500, false, true) == "Flak", "Flak answers a mech in the air")
-- A mortar lands 2 seconds late, so it is for a mech that stands still.
local artillery = { "JunkMortar", "JunkMachineGun", "JunkMissile" }
assert(suited(artillery, 800, true, false) == "Mortar MachineGun Missile")
assert(suited(artillery, 800, false, false) == "MachineGun Missile", "A mortar walks behind a mech that moves")
assert(suited(artillery, 2400, false, false) == "Mortar", "unless nothing else reaches")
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
for _, screen in { { room = 684 - 48, wide = 104 }, { room = 685 - 34, wide = WeaponPick.TOP_WIDTH } } do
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

-- At the top, as on a phone. Screens are measured below Roblox's own bar, which is 58 high. The scores are 300 wide in the
-- middle and end 42 down, or 464 wide on a big screen. The match lines at the left end at 130 and 80.
local TouchLayout = require("../src/shared/TouchLayout")
local function atTop(count: number, width: number, height: number, hasScores: boolean, names: { string })
	local wide = if math.min(width, height) < 500 then 300 else 464
	-- Roblox's own place and size for its frame for buttons and for Jump, which is bigger on a big screen.
	local left, top = width * 0.7, height / 2
	local size, fromRight, fromBottom = 70, 95, 90
	if math.min(width, height + 58) > 500 then
		size, fromRight, fromBottom = 120, 170, 210
	end
	local jump = { x = width - fromRight - left, y = height - fromBottom - top, size = size }
	local spots = TouchLayout.spots({ width = width - left, top = -top, bottom = height - top, jump = jump })
	local buttons = {}
	for _, name in names do
		local spot = spots[name]
		local x, y = left + spot.x, top + spot.y
		table.insert(buttons, { left = x, right = x + spot.size, top = y, bottom = y + spot.size })
	end
	local crosshair = (height - 58) / 2
	local scores = if hasScores then { right = width / 2 + wide / 2, bottom = 42 } else { right = 0, bottom = 0 }
	local x, y, each = WeaponPick.atTop(count, {
		width = width,
		crosshair = crosshair,
		lines = { right = 130, bottom = 80 },
		scores = scores,
		buttons = buttons,
	})
	local case = `{count} kinds at the top of {width} by {height}`
	local right, bottom = x + count * each, y + 63
	assert(x >= 24 and right <= width - 10, `{case} run off the side`)
	assert(x >= 130 or y >= 80, `{case} cover the match lines`)
	assert(not hasScores or y >= 42 or x >= scores.right, `{case} cover the scores`)
	for _, box in buttons do
		assert(right <= box.left or bottom <= box.top or box.right <= x or box.bottom <= y, `{case} are under a button`)
	end
	return x, y, each, bottom <= crosshair - 66 or x >= width / 2 + 66
end
local USUAL, WITH_ABILITY = { "Fire", "Boost", "Repair", "Spot" }, { "Fire", "Boost", "Repair", "Spot", "Ability" }
for _, screen in { { 685, 280 }, { 667, 317 }, { 750, 323 }, { 832, 326 }, { 932, 372 }, { 402, 760 }, { 1180, 762 } } do
	for count = 2, most do
		for _, names in { USUAL, WITH_ABILITY } do
			atTop(count, screen[1], screen[2], true, names)
			atTop(count, screen[1], screen[2], false, names)
		end
	end
end
-- In a playtest on a 750 wide phone the row was above the crosshair and hid the names there. The design has it at the
-- top right, above Fire.
for _, screen in { { 667, 317 }, { 750, 323 }, { 832, 326 }, { 932, 372 }, { 1180, 762 } } do
	local x, y, each, isClear = atTop(3, screen[1], screen[2], true, WITH_ABILITY)
	assert(x + 3 * each == screen[1] - 10 and y < 10, `Three kinds aren't at the top right of {screen[1]}`)
	assert(isClear and each >= 50, `Three kinds are too close to the crosshair on {screen[1]}`)
end
-- The smallest phone has no room there, so the row stays beside the crosshair.
local _, _, _, isClear = atTop(3, 685, 280, true, USUAL)
assert(isClear, "Three kinds are in front of the crosshair on a small phone")
-- Twelve kinds on a 684 wide window covered the Scrap (HANDOFF D92). They start below the match lines.
local x, y = atTop(most, 684, 443, true, {})
assert(x < 130 and y == 80, "Twelve kinds start below the match lines")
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
