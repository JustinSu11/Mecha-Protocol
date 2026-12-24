--!strict
-- The builder's tips for new players. Justin asked on 2026-12-23: "First time in build menu -> show them how to build",
-- only the first time, and "It cant be super long". Every way of playing gets the same three steps.
local BuildEdit = require("../src/shared/BuildEdit")
local FirstBuild = require("../src/shared/FirstBuild")
local Inventory = require("../src/shared/Inventory")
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

print("ok: three short tips for a first mech, with keys, touch and a controller")
