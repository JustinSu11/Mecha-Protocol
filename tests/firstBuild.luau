--!strict
-- The builder's tips for new players. Justin asked on 2026-12-23: "First time in build menu -> show them how to build",
-- only the first time, and "It cant be super long". Every way of playing gets the same three steps.
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local Crates = require("../src/shared/Crates")
local FirstBuild = require("../src/shared/FirstBuild")
local Inventory = require("../src/shared/Inventory")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local pad = { parts = "Triangle", choose = "Cross", place = "R2" }
local function view(input: FirstBuild.Input): FirstBuild.View
	return {
		input = input,
		hasPart = false,
		hasAdded = false,
		isListOpen = false,
		isFlying = input ~= "Touch",
		isWaiting = false,
		isReady = false,
		pad = pad,
	}
end

-- What a new player does, one thing after another, and what they read and see marked each time.
type Look = { step: number, mark: FirstBuild.Mark?, says: string }
local function plays(input: FirstBuild.Input, looks: { Look })
	local now = view(input)
	local at = 0
	local function check()
		at += 1
		local tip, look = FirstBuild.tip(now), looks[at]
		assert(tip.step == look.step, `{input}, look {at}: step {tip.step} instead of {look.step}`)
		assert(tip.mark == look.mark, `{input}, look {at}: marks {tip.mark or "nothing"}`)
		assert(tip.text == look.says, `{input}, look {at}: says "{tip.text}"`)
		-- One short line that fits an upright phone.
		assert(#tip.text <= 44, `Too long: {tip.text}`)
	end
	check()
	now.isListOpen, now.isFlying = true, false
	check()
	now.hasPart = true
	check()
	now.isListOpen, now.isFlying = false, input ~= "Touch"
	check()
	if input == "Touch" then
		now.isWaiting = true
		check()
		now.isWaiting = false
	end
	now.hasAdded = true
	check()
	now.isListOpen, now.isFlying = true, false
	check()
	assert(at == #looks)
	-- Undoing the part brings its tip back.
	now.hasAdded, now.isListOpen, now.isFlying = false, false, input ~= "Touch"
	assert(FirstBuild.tip(now).step == 2, `{input}: undo doesn't go back to placing`)
end

plays("Keys", {
	{ step = 1, mark = "Parts", says = "Press Q to see your parts" },
	{ step = 1, mark = "Card", says = "Click a part to pick it" },
	{ step = 1, mark = "Card", says = "Click it again to build with it" },
	{ step = 2, says = "Point at your mech and click to add it" },
	{ step = 3, mark = "Save", says = "Press Q, then click SAVE to keep it" },
	{ step = 3, mark = "Save", says = "Click SAVE to keep it" },
})
plays("Touch", {
	{ step = 1, mark = "Parts", says = "Tap PARTS" },
	{ step = 1, mark = "Card", says = "Tap a part to pick it" },
	{ step = 1, mark = "Card", says = "Tap it again to build with it" },
	{ step = 2, says = "Tap your mech where it should go" },
	{ step = 2, says = "Tap the same spot again to add it" },
	{ step = 3, mark = "Save", says = "Tap SAVE to keep it" },
	{ step = 3, mark = "Save", says = "Tap SAVE to keep it" },
})
plays("Gamepad", {
	{ step = 1, mark = "Parts", says = "Press Triangle to see your parts" },
	{ step = 1, mark = "Card", says = "Press Cross on a part to pick it" },
	{ step = 1, mark = "Card", says = "Press Cross again to build with it" },
	{ step = 2, says = "Point at your mech and press R2" },
	{ step = 3, mark = "Save", says = "Press Triangle, then pick SAVE to keep it" },
	{ step = 3, mark = "Save", says = "Pick SAVE to keep it" },
})

-- A new player has every part of the starter mech on it, so there must be something else to build with: a free block.
local first = FirstBuild.part(Inventory.entries(StarterKit.owned, StarterKit.build))
assert(first and first.left == math.huge, "A new player has nothing to build with")
-- After the first crate it is the new part, wherever it is in the list.
local owned = table.clone(StarterKit.owned)
owned.JunkShield = 1
local fresh = FirstBuild.part(Inventory.entries(owned, StarterKit.build))
assert(fresh and fresh.id == "JunkShield", `The tips mark {fresh and fresh.id or "nothing"} instead of the new part`)

-- Putting a part on leads to SAVE, also for someone who took another part off first. Taking one off alone doesn't.
local starter = StarterKit.build
local above: BuildEdit.Snap = { cell = { x = -1, y = 3, z = 0 }, face = 1 }
local with = BuildEdit.add(starter, "JunkCube", above)
local without = BuildEdit.remove(starter, 5)
assert(#with == #starter + 1 and #without == #starter - 1, "The test builds are wrong")
assert(not FirstBuild.hasAdded(starter, starter), "Nothing was added")
assert(FirstBuild.hasAdded(starter, with), "The new part doesn't count")
assert(not FirstBuild.hasAdded(starter, without), "Taking a part off counts as adding one")
assert(FirstBuild.hasAdded(starter, BuildEdit.add(without, "JunkCube", above)), "Swapping a part gets stuck on step 2")

-- The gun from the first crate is in hand and glows on the mech, so putting it on is one click, tap or press.
for input, says in
	{
		Keys = "Click to put it on the glowing spot",
		Touch = "Tap to put it on the glowing spot",
		Gamepad = "Press R2 to put it on the glowing spot",
	} :: { [FirstBuild.Input]: string }
do
	local now = view(input)
	now.hasPart, now.isReady = true, true
	local tip = FirstBuild.tip(now)
	assert(tip.step == 2 and tip.mark == nil and tip.text == says, `{input} says "{tip.text}"`)
end

-- Every weapon the free Rustbox can hold has such a spot on the starter mech, looks forward there, and the mech with it
-- is allowed to fight.
local weapons = Crates.chances(Crates.list.Rustbox, "Weapon")
assert(#weapons > 10, "The Rustbox has hardly any weapons")
for _, chance in weapons do
	local id = chance.id
	local has = table.clone(StarterKit.owned)
	has[id] = (has[id] or 0) + 1
	local spot = assert(FirstBuild.spot(starter, id, has), `{id} has no place on the starter mech`)
	local steps = BuildEdit.plan(starter, MechLayout.place(starter), id, spot, 0, false, has)
	local built = BuildEdit.commit(starter, id, steps)
	assert(#built == #starter + 1 and Inventory.count(built, id) == has[id], `{id} doesn't go on with one click`)
	assert(steps[1].spot.back.z > 0.9, `{id} doesn't look forward`)
	local problems = BuildRules.problems(built, has)
	table.move(MechLayout.problems(built), 1, 9, #problems + 1, problems)
	assert(#problems == 0, `With {id}: {table.concat(problems, ". ")}`)
end
-- Only a weapon goes on by itself. Someone who gets legs from a crate before their first save picks the place, and so
-- does someone whose mech couldn't fight with the new gun either.
local legs = table.clone(StarterKit.owned)
legs.JunkLeg = 4
assert(FirstBuild.spot(starter, "JunkLeg", legs) == nil, "A leg glows next to the gun")
local guns = table.clone(StarterKit.owned)
guns.JunkCannon = 2
local standing = {}
for _, placed in starter do
	if Parts.list[placed.id].kind ~= "Movement" then
		table.insert(standing, placed)
	end
end
assert(#standing > 0 and #standing < #starter, "The starter mech has nothing to stand on")
assert(FirstBuild.spot(standing, "JunkCannon", guns) == nil, "A gun glows on a mech that can't fight")
-- A second cannon stands on the other shoulder, level with the first one.
local pair = table.clone(StarterKit.owned)
pair.JunkCannon = 2
local other = assert(FirstBuild.spot(starter, "JunkCannon", pair))
local plan = BuildEdit.plan(starter, MechLayout.place(starter), "JunkCannon", other, 0, false, pair)
local places = MechLayout.place(BuildEdit.commit(starter, "JunkCannon", plan))
local right, left = places[#starter].position, places[#places].position
assert(left.x == -right.x and left.y == right.y and left.z == right.z, "The second cannon doesn't mirror the first")

print("ok: three short tips for a first mech, with keys, touch and a controller")
