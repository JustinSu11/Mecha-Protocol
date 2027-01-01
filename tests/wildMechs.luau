-- A few hundred wild mechs, see lib/wildMechs, through every shared calculator a real mech goes through, from the
-- builder to a fight and back into the save. It checks only what must hold for any mech.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Brackets = require("../src/shared/Brackets")
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local BuildSummary = require("../src/shared/BuildSummary")
local Climb = require("../src/shared/Climb")
local Damage = require("../src/shared/Damage")
local Flight = require("../src/shared/Flight")
local MechLayout = require("../src/shared/MechLayout")
local MechStats = require("../src/shared/MechStats")
local Pace = require("../src/shared/Pace")
local Parts = require("../src/shared/Parts")
local Repair = require("../src/shared/Repair")
local SaveRecord = require("../src/shared/SaveRecord")
local Steering = require("../src/shared/Steering")
local WeaponPick = require("../src/shared/WeaponPick")
local WildMechs = require("./lib/wildMechs")

local random = WildMechs.random(20261224)
-- What docs/DESIGN.md says: a mech explodes with a quarter of its Power left.
local EXPLODES_AT = 0.25
-- No single calculation on one mech may hang the game, in seconds. Far more than any takes, so a slow machine passes.
local SLOWEST = 1

local label = ""
local function check(holds: boolean, what: string)
	if not holds then
		error(`{label}: {what}`, 2)
	end
end

-- Runs `work` and fails if it takes too long.
local function timed<A, B>(name: string, work: () -> (A, B)): (A, B)
	local from = os.clock()
	local a, b = work()
	check(os.clock() - from < SLOWEST, `{name} took {os.clock() - from} seconds`)
	return a, b
end

-- No number anywhere in a value is NaN or infinite.
local function sound(value: any, where: string)
	if type(value) == "number" then
		check(value == value and math.abs(value) < math.huge, `{where} is {value}`)
	elseif type(value) == "table" then
		for key, inner in value do
			sound(inner, `{where}.{key}`)
		end
	end
end

local function same(a: any, b: any): boolean
	if type(a) ~= "table" or type(b) ~= "table" then
		return a == b
	end
	for key, value in a do
		if not same(value, b[key]) then
			return false
		end
	end
	for key in b do
		if a[key] == nil then
			return false
		end
	end
	return true
end

-- The builds -----------------------------------------------------------------------------------------------------------

local mechs: { BuildRules.Build } = {}
for _, group in { { "tiny", 50 }, { "small", 120 }, { "big", 20 }, { "huge", 3 } } do
	for _ = 1, group[2] :: number do
		table.insert(mechs, WildMechs.wildMech(random, group[1] :: any))
	end
end

for number, build in mechs do
	label = `Mech {number} of {#build} parts`
	local owned = WildMechs.owned(build)
	local read = timed("BuildRules.read", function()
		return BuildRules.read(build), 0
	end)
	check(read ~= nil and same(read, build), "A valid build from a client isn't read as it is")
	check(same(BuildEdit.joined(build), build), "Saving a finished build moves or drops parts")

	local summary = timed("BuildSummary.of", function()
		return BuildSummary.of(build, owned), 0
	end)
	sound(summary, "summary")
	check(summary.ready, `The builder refuses it: {summary.problems[1]}`)
	check(summary.speed > 0, "A valid mech can't move")
	check(summary.health > 0 and summary.firepower >= 0 and summary.weight > 0, "Health, weight or firepower is off")
	for _, side in summary.size do
		check(side <= MechLayout.MAX_SIZE, `It is {side} studs wide`)
	end
	check(Brackets.of(summary.power) == summary.bracket, "The bracket doesn't fit the Power")

	local spots = MechLayout.place(build)
	sound(spots, "spots")
	MechLayout.hanging(build, spots)
	local state = timed("Damage.new", function()
		return Damage.new(build), 0
	end)
	sound(state, "state")

	-- A fight: hits from all sides, with shields refilling and repairs in between, until it explodes.
	local whole = Damage.wholeHealth(state)
	-- DESIGN.md: the strongest shield counts in full and each of the next 4 adds a quarter of its own.
	local shields: { number } = {}
	for _, placed in build do
		table.insert(shields, Parts.list[placed.id].shield or 0)
	end
	table.sort(shields, function(a, b)
		return a > b
	end)
	local most = shields[1] + 1e-6
	for index = 2, math.min(#shields, 5) do
		most += shields[index] / 4
	end
	local function fine()
		local seen: { [number]: boolean } = {}
		local first: number? = nil
		local on = 0
		for index, placed in build do
			local health, most = state.health[index], Parts.list[placed.id].health
			check(health >= 0 and health <= most, `Part {index} has {health} of {most} health`)
			if state.attached[index] then
				on += 1
				first = first or index
				check(health > 0, `Part {index} is on the mech with no health`)
			end
		end
		check(state.shield >= 0 and state.shield <= most, `The shield holds {state.shield} of {most}`)
		check(Repair.condition(state) >= 0 and Repair.condition(state) <= 1, "Its condition isn't from 0 to 1")
		if first then
			local queue = { first }
			seen[first] = true
			local at = 1
			while queue[at] do
				for _, other in state.links[queue[at]] do
					if state.attached[other] and not seen[other] then
						seen[other] = true
						table.insert(queue, other)
					end
				end
				at += 1
			end
			check(#queue == on, `{on - #queue} parts are still on but joined to nothing`)
		end
	end
	local function alive(): boolean
		return Damage.powerLeft(state) > EXPLODES_AT
	end
	local hits, repaired = 0, false
	local slowest = 0
	while alive() do
		hits += 1
		check(hits < 5000, "It never dies")
		local index = random(#build)
		while not state.attached[index] do
			index = index % #build + 1
		end
		local health = state.health[index]
		local shield = state.shield
		local amount = random(2 * Parts.list[build[index].id].health)
		local from = os.clock()
		local result = Damage.hit(state, index, amount)
		slowest = math.max(slowest, os.clock() - from)
		check(result.dealt >= 0 and result.dealt <= amount, `A hit of {amount} dealt {result.dealt}`)
		if #result.lost == 0 then
			check(math.abs(health - state.health[index] + shield - state.shield - result.dealt) < 1e-6, "Lost health")
		end
		check(result.exploded == not alive(), "It exploded at the wrong time")
		if hits % 7 == 0 or not alive() then
			fine()
		end
		local chance = random(20)
		if chance == 1 and alive() then
			-- What a small mech's destruction gives back.
			local given = random(2000)
			local _, restored = Repair.mend(state, given)
			check(restored >= 0 and restored <= given + 1e-6, `A repair of {given} gave {restored} health`)
			fine()
		elseif chance == 2 and alive() then
			Damage.refillShield(state, Damage.SHIELD_WAIT, random() * 3)
			Damage.restoreShield(state)
			fine()
		end
		-- Halfway through, destroying a bigger mech makes it whole again, once.
		if not repaired and alive() and hits > 3 and Damage.powerLeft(state) < 0.7 then
			repaired = true
			timed("Repair.mend", function()
				return Repair.mend(state, math.huge), 0
			end)
			check(Repair.next(state) == nil and Repair.condition(state) > 1 - 1e-9, "A repaired mech isn't whole")
			check(math.abs(Damage.powerLeft(state) - 1) < 1e-9, "A repaired mech is missing Power")
			check(Damage.wholeHealth(state) == whole, "A repair changed how much health it has")
			for at in build do
				check(state.attached[at], `Part {at} never came back`)
			end
			fine()
		end
		if not alive() then
			break
		end
	end
	check(slowest < SLOWEST, `A hit took {slowest} seconds`)
	-- A dead mech is dead for good.
	local healths, on = table.clone(state.health), table.clone(state.attached)
	for index in build do
		local result = Damage.hit(state, index, 1000)
		check(result.dealt == 0 and #result.lost == 0, "A dead mech still takes hits")
	end
	local mended, gave = Repair.mend(state, math.huge)
	check(#mended == 0 and gave == 0, "A dead mech can be repaired")
	check(not Damage.restoreShield(state), "A dead mech gets its shield back")
	check(same(state.health, healths) and same(state.attached, on), "A dead mech changed")

	-- Stats and weapons of what is left, whatever that is.
	local attached: { boolean } = {}
	-- A mech in a fight always keeps a piece, here at least the first block.
	for index = 1, #build do
		attached[index] = index == 1 or random() < 0.6
	end
	-- And as the fight left it, unless every part is gone.
	for _, left in { nil, attached, if table.find(on, true) then on else nil } do
		local stats = timed("MechStats.of", function()
			return MechStats.of(build, left, spots), 0
		end)
		sound(stats, "stats")
		check(stats.speed >= 0 and stats.turnRate >= 0 and stats.jump >= 0 and stats.fly >= 0, "A stat is below 0")
		-- DESIGN.md: thrusters that push up lift any mech, whatever else it has. Thrusters that push down do nothing.
		local lifts, hasTrack = false, false
		for index, placed in build do
			if not left or left[index] then
				lifts = lifts or (Parts.list[placed.id].thrust ~= nil and spots[index].back.y < -0.5)
				hasTrack = hasTrack or Parts.jobs[placed.id] == "Track"
			end
		end
		check(not lifts or stats.fly > 0, "A thruster that pushes up doesn't lift it")
		-- DESIGN.md: tracks can't jump.
		check(not hasTrack or lifts or stats.jump == 0, "It jumps with a track on it")
	end

	-- DESIGN.md: the weapon keys stay the same from fight to fight, also when a gun is shot off.
	local ids: { string } = {}
	for _, placed in build do
		table.insert(ids, placed.id)
	end
	local kinds = WeaponPick.kinds(ids)
	local blocks = {}
	for index, placed in build do
		if on[index] or random() < 0.5 then
			table.insert(blocks, {
				Name = placed.id,
				IsA = function()
					return true
				end,
				GetAttribute = function()
					return index
				end,
			})
		end
	end
	local mech: any = {
		GetAttribute = function()
			return table.concat(kinds, " ")
		end,
		GetChildren = function()
			return blocks
		end,
	}
	local at = 0
	-- The kinds on the HUD.
	local carried = (WeaponPick :: any).carried
	for _, kind in if carried then carried(mech) else WeaponPick.kinds(WeaponPick.ids(mech)) do
		local place = table.find(kinds, kind) or 0
		check(place > at, "Losing guns changed the order of the weapon keys")
		at = place
	end
end

-- Saving ---------------------------------------------------------------------------------------------------------------

-- What a DataStore hands back: the same data as JSON.
local function stored(record: any): any
	return serde.decode("json", serde.encode("json", record))
end

for number, build in mechs do
	label = `Save of mech {number} of {#build} parts`
	local _, record = SaveRecord.open(nil, "one", 1000)
	assert(record)
	record.save.builds = { build }
	record.save.owned = WildMechs.owned(build)
	record.lock = nil
	local first = record.save
	local again: any = record
	for time = 1, 2 do
		local status, loaded = timed("SaveRecord.open", function()
			return SaveRecord.open(stored(again), "one", 1000 + time)
		end)
		check(status == "ok" and loaded ~= nil, `Load {time} says the save is {status}`)
		assert(loaded)
		check(same(loaded.save.owned, first.owned), `Load {time} changes which parts they own`)
		for slot, mine in first.builds do
			check(
				#loaded.save.builds[slot] == #mine,
				`Load {time} changes mech {slot} to {#loaded.save.builds[slot]} parts`
			)
			check(same(loaded.save.builds[slot], mine), `Load {time} changes mech {slot}`)
		end
		again = loaded
		again.lock = nil
	end
end

-- The mirror -----------------------------------------------------------------------------------------------------------

local function mirroredCells(cells: { BuildRules.Cell }, line: number): { [string]: boolean }
	local keys: { [string]: boolean } = {}
	for _, c in cells do
		keys[MechLayout.cellKey({ x = line - c.x - 1, y = c.y, z = c.z })] = true
	end
	return keys
end

-- Every part, on every side, turned every way, beside mirrors on three lines. Parts that are alike in shape and in how
-- they sit count once.
local ids: { string } = {}
local shapes: { [string]: boolean } = {}
local sorted: { string } = {}
for id, part in Parts.list do
	if part.mount then
		table.insert(sorted, id)
	end
end
table.sort(sorted)
for _, id in sorted do
	local part = Parts.list[id]
	local punches = part.gun ~= nil and part.gun.punch == true
	local shape =
		`{table.concat(part.size, " ")} {part.mount} {part.mountHeight} {part.gap} {part.kind} {part.lifts} {punches}`
	if not shapes[shape] then
		shapes[shape] = true
		table.insert(ids, id)
	end
end
for _, id in ids do
	for face = 1, 6 do
		for turns = 0, 3 do
			local at = { cell = { x = -4, y = 2, z = 1 }, face = face }
			local turned = MechLayout.turned(id, face, turns)
			if not MechLayout.goesOn(id, face) then
				continue
			end
			for line = 0, 2 do
				label = `Mirror of {id} on side {face} turned {turns} times, line {line}`
				local twin = BuildEdit.mirrorSnap(at, line)
				assert(twin)
				local twinTurns, twinAt = BuildEdit.mirrorTurn(id, at, turned, twin, line)
				local _, cells = MechLayout.gridSpot(id, at.cell, face, turned)
				local _, others = MechLayout.gridSpot(id, twinAt.cell, twinAt.face, twinTurns)
				local wanted = mirroredCells(cells, line)
				check(#others == #cells, "The twin takes another number of cells")
				for _, c in others do
					check(wanted[MechLayout.cellKey(c)] == true, "The twin isn't where the mirror image is")
				end
			end
		end
	end
end

-- Driving --------------------------------------------------------------------------------------------------------------

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Tipping = luau.load(fs.readFile("src/shared/Tipping.luau"), {
	environment = {
		Vector3 = Vector3,
		CFrame = CFrame,
		require = function(name: string)
			assert(name == "./Pace", name)
			return Pace
		end,
	},
})()
local modules: { [string]: any } = {
	["./Climb"] = Climb,
	["./Flight"] = Flight,
	["./Pace"] = Pace,
	["./Parts"] = Parts,
	["./Steering"] = Steering,
	["./Tipping"] = Tipping,
}
-- Level ground at 0.
-- What the ground is part of: no mech.
local GROUND = {
	FindFirstAncestorWhichIsA = function() end,
}
local MechDrive = luau.load(fs.readFile("src/shared/MechDrive.luau"), {
	environment = {
		require = function(name: string)
			return assert(modules[name], name)
		end,
		typeof = function(value: any): string
			return if type(value) == "userdata" then "Vector3" else type(value)
		end,
		workspace = {
			Gravity = 196.2,
			Blockcast = function(_, start, _, way)
				return if start.Position.Y + way.Y <= 0
					then { Position = Vector3.zero, Distance = start.Position.Y - 0.5, Instance = GROUND }
					else nil
			end,
			Raycast = function(_, from)
				return { Position = Vector3.new(from.X, 0, from.Z), Instance = GROUND }
			end,
		},
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Enum = { RaycastFilterType = { Exclude = 1 } },
		CFrame = CFrame,
		Vector3 = Vector3,
	},
})()

local function vector(v: MechLayout.Vec): any
	return Vector3.new(v.x, v.y, v.z)
end

local function thing(class: string): any
	return {
		IsA = function(_, asked: string)
			return asked == class
		end,
	}
end

-- A mech with the attributes MechAssembly gives it, standing on the ground.
local function driven(stats: MechStats.Stats): (any, any, any, { [string]: any })
	local attributes: { [string]: any } = {}
	local function set(new: MechStats.Stats)
		for name, value in new :: any do
			attributes[string.upper(string.sub(name, 1, 1)) .. string.sub(name, 2)] = value
		end
		attributes.CanCrouch = new.crouch
		attributes.FeetLow, attributes.FeetHigh = vector(new.feetLow), vector(new.feetHigh)
		attributes.PushAhead, attributes.PushBack = new.push.ahead, new.push.back
		attributes.PushLeft, attributes.PushRight = new.push.left, new.push.right
		attributes.SkateSpeed = if new.skate then new.skate.speed else 0
		attributes.SkateHold = if new.skate then new.skate.hold else 0
		attributes.SkateClimb = if new.skate then new.skate.climb else 0
	end
	set(stats)
	local move, face = thing("LinearVelocity"), thing("AlignOrientation")
	move.VectorVelocity = Vector3.zero
	face.CFrame, face.MaxAngularVelocity = CFrame.new(), 1
	local at = Vector3.new(0, stats.height + 1, 0)
	local root: any = {
		Anchored = false,
		AssemblyMass = math.max(stats.weight, 1),
		AssemblyLinearVelocity = Vector3.zero,
		AssemblyAngularVelocity = Vector3.zero,
		CFrame = CFrame.new(at),
		Position = at,
		FindFirstChild = function(_, name: string)
			return if name == "Move" then move elseif name == "Face" then face else nil
		end,
	}
	local mech = {
		PrimaryPart = root,
		GetAttribute = function(_, name: string)
			return attributes[name]
		end,
		GetChildren = function()
			return {}
		end,
		set = set,
	}
	return mech, move, face, attributes
end

local function steady(value: any, what: string)
	local text = tostring(value)
	check(not string.find(text, "nan") and not string.find(text, "inf"), `{what} is {text}`)
end

for number = 1, #mechs, 3 do
	local build = mechs[number]
	label = `Driving mech {number} of {#build} parts`
	local mech, move, face, attributes = driven(MechStats.of(build))
	local direction = Vector3.new(random() - 0.5, 0, random() - 0.5)
	local function drive(sinking: boolean)
		for step = 1, 10 do
			MechDrive.step(mech, direction, 0.05, Vector3.zAxis, step % 3 == 0, sinking)
			steady(move.VectorVelocity, "Its velocity")
			steady(move.MaxAxesForce, "Its force")
			steady(face.CFrame, "Its facing")
		end
	end
	if random() < 0.5 then
		attributes.Skating = true
	end
	drive(false)
	drive(true)
	-- Legs and wheels are shot off while it crouches.
	local attached: { boolean } = {}
	for index, placed in build do
		attached[index] = Parts.list[placed.id].kind ~= "Movement"
	end
	mech.set(MechStats.of(build, attached))
	drive(true)
	check(MechDrive.crouchDepth(mech) == 0, "It stays crouched with its legs gone")
	-- A hit knocks it over.
	MechDrive.tip(mech, Vector3.xAxis, random(), false)
	drive(false)
	MechDrive.forget(mech)
end

print(`ok, {#mechs} wild mechs`)
