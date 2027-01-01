--!strict
-- The starter pack shows its counts and its price without scrolling on a phone on its side. On a Galaxy A16, 685 by 338, the
-- counts were cut off (Danny's agent, D223).
local fs = require("@lune/fs")
local OfferFit = require("../src/shared/OfferFit")

-- Measured on Danny's agent's picture of that phone: the list is 202 pixels high, and the card starts 44 below its top.
local width, height = OfferFit.wide({ width = 575, height = 202 })
assert(width == 575, "the card isn't as wide as the list")
assert(10 + height <= 202, `the card ends {10 + height - 202} pixels below the list`)
-- On a PC it is as wide as the shop, like the cards of the other tabs, and keeps its shape, 1010 by 440. In Studio on
-- 2026-12-24 it left the right 30% of the shop empty.
local wide, high = OfferFit.wide({ width = 1248, height = 622 })
assert(wide == 1248 and math.abs(high / wide - 0.42) < 0.01, `{wide} by {high} on a PC`)
-- Never so flat that the items can't be recognized.
local _, least = OfferFit.wide({ width = 600, height = 60 })
assert(least >= 150, `only {least} pixels high`)

-- The three palettes and the two boosts on the same phone: beside each other, with the price in view. Filmed on it on
-- 2026-12-22, their prices were below the edge of the screen.
for _, count in { 2, 3 } do
	local columns, _, tall = OfferFit.cards({ width = 575, height = 202 }, count, true)
	assert(columns == count, `{columns} of {count} cards beside each other on a phone`)
	assert(44 + tall <= 202, `a card ends {44 + tall - 202} pixels below the list`)
end
-- The five small items and the four packs stand in one row on a phone on its side. On an iPhone 13 the mech slot was in a
-- second row, 157 pixels below the screen (Danny's agent, D12222228). Its list is 718 wide and 235 high.
for _, room in { { width = 575, height = 202 }, { width = 718, height = 235 } } do
	for _, count in { 4, 5 } do
		local columns, card, tall, gap = OfferFit.cards(room, count, false)
		assert(columns == count, `{columns} of {count} cards beside each other in {room.width} pixels`)
		assert(columns * (card + gap) + gap <= room.width, "the row is wider than the list")
		assert(card >= 100 and tall <= room.height, `cards of {card} by {tall}`)
	end
end
-- The starter pack's price was cut off there: without a heading its
-- card starts 10 below the top of the list, and it has an edge of 8 below it.
local _, starter = OfferFit.wide({ width = 718, height = 235 })
assert(18 + starter <= 235, `the card ends {18 + starter - 235} pixels below the list`)
-- On a Galaxy A06 on its side the list is 182 high, and its foot ended 12 pixels too low (Danny's agent, D12222228).
local _, a06 = OfferFit.wide({ width = 620, height = 182 })
assert(18 + a06 <= 182 and OfferFit.isLow(182), `the card ends {18 + a06 - 182} pixels below the list`)
assert(not OfferFit.isLow(560), "a PC has no heading above the starter pack")

-- On a PC they stay upright, 312 pixels wide: with the pictures on sun rays, three of them fill the page.
local _, one, tall = OfferFit.cards({ width = 1100, height = 560 }, 3, true)
assert(one == 312 and tall > one * 1.4, `{one} by {tall} on a PC`)
-- On a phone held upright they break into rows and stay inside the list.
local across, narrow = OfferFit.cards({ width = 330, height = 600 }, 3, true)
assert(across == 2 and across * (narrow + OfferFit.GAP) <= 330, `{across} cards of {narrow} on an upright phone`)
-- The names in the starter pack shrink to fit their boxes. Roblox only does that while a text wraps, and without it
-- "12 WASTELAND COLORS" was cut off at both ends on a phone on its side in Studio on 2026-12-24.
local pack = fs.readFile("src/client/StarterCard.luau")
assert(string.find(pack, "TextScaled = true", 1, true), "the names in the starter pack don't shrink to fit")
assert(
	not string.find(pack, ".TextWrapped = ", 1, true),
	"the starter pack turns off the wrapping its names need to shrink"
)

-- No ribbon covers the name of an offer. On a crate's page three cards share the width, and "-11%" lay on "BETTER" and
-- "10 CRATES" on a Galaxy A06 (Danny's agent, 2026-12-26). In drawings it touched "3 CRATES" on a PC of 1280 by 720 too.
-- A wide card keeps the ribbon in its corner, as in the design. The ribbon is 44 pixels on a phone and 56 on a PC.
for _, case in { { 78, 44 }, { 83, 44 }, { 141, 56 } } do
	assert(OfferFit.isRibbonBelow(case[1], case[2]), `a ribbon beside the name on a card of {case[1]}`)
end
for _, case in { { 167, 44 }, { 230, 56 } } do
	assert(not OfferFit.isRibbonBelow(case[1], case[2]), `the ribbon left the corner of a card of {case[1]}`)
end
print("ok: the offers on a phone and a PC")
