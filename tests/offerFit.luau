--!strict
-- The starter pack shows its counts and its price without scrolling on a phone on its side. On a Galaxy A16, 685 by 338, the
-- counts were cut off (Danny's agent, D223).
local OfferFit = require("../src/shared/OfferFit")

-- Measured on Danny's agent's picture of that phone: the list is 202 pixels high, and the card starts 44 below its top.
local width, height = OfferFit.wide({ width = 575, height = 202 })
assert(width == 575, "the card isn't as wide as the list")
assert(10 + height <= 202, `the card ends {10 + height - 202} pixels below the list`)
-- On a PC it keeps the shape of the design, 1010 by 440, up to 900 pixels wide.
local wide, high = OfferFit.wide({ width = 1100, height = 560 })
assert(wide == 900 and math.abs(high / wide - 0.42) < 0.01, `{wide} by {high} on a PC`)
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

-- On a PC they stay upright, 230 pixels wide.
local _, one, tall = OfferFit.cards({ width = 1100, height = 560 }, 3, true)
assert(one == 230 and tall > one * 1.4, `{one} by {tall} on a PC`)
-- On a phone held upright they break into rows and stay inside the list.
local across, narrow = OfferFit.cards({ width = 330, height = 600 }, 3, true)
assert(across == 2 and across * (narrow + OfferFit.GAP) <= 330, `{across} cards of {narrow} on an upright phone`)

-- The train and its single ride. On a phone on its side both prices show without scrolling, and on a PC both fit.
for _, room in { { width = 800, height = 290 }, { width = 575, height = 202 }, { width = 1100, height = 520 } } do
	local fit = OfferFit.pair(room)
	assert(not fit.isStacked, `the train's cards stand below each other at {room.width}`)
	assert(fit.big.height + 2 * OfferFit.GAP <= room.height, `the train is {fit.big.height} high in {room.height}`)
	assert(fit.big.width + fit.small.width + 3 * OfferFit.GAP <= room.width, `the train's cards are too wide`)
end
local upright = OfferFit.pair({ width = 330, height = 600 })
assert(upright.isStacked and upright.big.width <= 330 - 2 * OfferFit.GAP, "the train is too wide on an upright phone")
print("ok: the offers on a phone and a PC")
