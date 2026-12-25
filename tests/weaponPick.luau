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
-- middle and end 42 down, or 464 wide on a big screen. The match lines at the left end at 160 and 80. In the practice
-- arena there are no scores, the line is in the middle, and Leave, the shop and the hamburger button are at the left edge.
local EdgeColumn = require("../src/shared/EdgeColumn")
local TouchLayout = require("../src/shared/TouchLayout")
local function atTop(count: number, width: number, height: number, isMatch: boolean, names: { string })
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
	local pilots = table.clone(buttons)
	local none = { right = 0, top = 0, bottom = 0 }
	local scores = if isMatch then { right = width / 2 + wide / 2, top = 8, bottom = 42 } else none
	local lines = if isMatch
		then { right = 160, top = 6, bottom = 80 }
		else { right = width / 2 + 75, top = 6, bottom = 40 }
	local half = EdgeColumn.HEIGHT / 2
	local _, middle = EdgeColumn.place(EdgeColumn.LEAVE, width, height, true)
	local leave = if isMatch then none else { right = 160, top = middle - half, bottom = middle + half }
	if not isMatch then
		table.insert(buttons, { left = 10, right = 160, top = leave.top, bottom = leave.bottom })
		for _, row in { EdgeColumn.SHOP, EdgeColumn.MENU } do
			local x, y, wide = EdgeColumn.place(row, width, height, true)
			table.insert(buttons, { left = x, right = x + wide, top = y - half, bottom = y + half })
		end
	end
	local x, y, each = WeaponPick.atTop(count, {
		width = width,
		crosshair = crosshair,
		lines = lines,
		scores = scores,
		leave = leave,
		buttons = pilots,
	})
	local case = `{count} kinds at the top of {width} by {height}`
	local right, bottom = x + count * each, y + 63
	assert(x >= 24 and right <= width - 10, `{case} run off the side`)
	local linesLeft = if isMatch then 10 else width / 2 - 75
	assert(x >= lines.right or y >= lines.bottom or right <= linesLeft, `{case} cover the match lines`)
	assert(x >= scores.right or y >= scores.bottom, `{case} cover the scores`)
	for _, box in buttons do
		assert(right <= box.left or bottom <= box.top or box.right <= x or box.bottom <= y, `{case} are under a button`)
	end
	local isClear = bottom <= crosshair - 66 or x >= width / 2 + 66 or right <= width / 2 - 66
	return x, y, each, isClear
end
local USUAL, WITH_ABILITY = { "Fire", "Boost", "Spot" }, { "Fire", "Boost", "Spot", "Ability" }
for _, screen in { { 706, 281 }, { 686, 281 }, { 667, 317 }, { 750, 324 }, { 932, 372 }, { 402, 720 }, { 1180, 762 } } do
	for count = 2, most do
		for _, names in { USUAL, WITH_ABILITY } do
			atTop(count, screen[1], screen[2], true, names)
			atTop(count, screen[1], screen[2], false, names)
		end
	end
end
-- In a playtest on a 750 wide phone the row was above the crosshair and hid the names there. The design has it at the
-- top right, above Fire.
for _, screen in { { 667, 317 }, { 750, 324 }, { 932, 372 }, { 1180, 762 } } do
	local x, y, each, isClear = atTop(3, screen[1], screen[2], true, WITH_ABILITY)
	assert(x + 3 * each == screen[1] - 10 and y < 10, `Three kinds aren't at the top right of {screen[1]}`)
	assert(isClear and each >= 44, `Three kinds are too close to the crosshair on {screen[1]}`)
end
-- The Galaxy A06 and A16 have no room there. With a blink the row lay on the crosshair in the next playtest, so it goes
-- to one of its sides, with up to five kinds. Leave and the hamburger button leave room for four.
for _, screen in { { 706, 281 }, { 686, 281 }, { 667, 317 }, { 750, 324 } } do
	for _, names in { USUAL, WITH_ABILITY } do
		for _, isMatch in { true, false } do
			for count = 2, if isMatch then 5 else 4 do
				local _, _, each, isClear = atTop(count, screen[1], screen[2], isMatch, names)
				local case = `{count} kinds on a phone {screen[1]} wide`
				assert(isClear, `{case} are in front of the crosshair`)
				assert(each >= 44, `{case} are too narrow to tap`)
			end
		end
	end
end
-- In the yard on an upright phone the level row and FIGHT covered the weapons. The row goes below both. A plate that
-- starts further down, as below the bar of a test drive, leaves the row at the top.
local level, fight = { right = 392, top = 10, bottom = 48 }, { right = 346, top = 56, bottom = 113 }
local away = { right = 0, top = 0, bottom = 0 }
local function inYard(pieces: { WeaponPick.Piece }): number
	local scores, first = WeaponPick.together(pieces)
	local _, y = WeaponPick.atTop(3, {
		width = 402,
		crosshair = 379,
		lines = away,
		scores = scores,
		first = first,
		leave = away,
		buttons = {},
	})
	return y
end
assert(inYard({ fight, level, away }) >= 113, "FIGHT covers the weapons on an upright phone")
assert(inYard({ away, level, away }) >= 48, "The level row covers the weapons on an upright phone")
assert(inYard({ away, away, { right = 346, top = 142, bottom = 199 } }) + 63 < 74, "The weapons left the top")
local tablet = inYard({ { right = 392, top = -44, bottom = 7 } })
assert(tablet >= 7 and tablet < 16, "A tablet's level row touches the weapons, or pushes them away")
-- Twelve kinds on a 684 wide window covered the Scrap (HANDOFF D92). They start below the match lines.
local x, y = atTop(most, 684, 443, true, {})
assert(x < 160 and y == 80, "Twelve kinds start below the match lines")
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
-- The prompt of a new player's first fight has SKIP below it, and on phones that lay over the weapons (2026-12-25).
local hidden = { right = 0, top = 0, bottom = 0 }
local prompt, skip = { right = 250, top = 10, bottom = 32 }, { right = 290, top = 37, bottom = 81 }
local both = WeaponPick.both(prompt, skip)
assert(both.right == 290 and both.top == 10 and both.bottom == 81, "SKIP isn't part of what the weapons keep clear of")
assert(WeaponPick.both(prompt, hidden) == prompt and WeaponPick.both(hidden, skip) == skip, "A hidden piece takes room")

print("ok: a missile launcher locks on once")
