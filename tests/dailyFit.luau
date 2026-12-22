--!strict
local DailyFit = require("../src/shared/DailyFit")

-- Danny's agent asked on 2026-12-22 for at least 300 pixels of content under the tabs (HANDOFF D79). A Galaxy A06 on its
-- side has 170 there.
assert(DailyFit.height(170) == 300, "A short screen scrolls")
assert(DailyFit.height(520) == 520, "A tall one doesn't")

-- Ten cards fit on their line at every width, each with 8 pixels for its edge. The last one is 1.17 times as wide. At
-- 684 by 501 the line has 644 pixels, and the first and the last card ran off the screen there.
for width = 560, 1300 do
	local card, gap = DailyFit.cards(width, 1000, 10)
	local used = 9 * (card + 8) + math.floor(card * 1.17) + 8 + 9 * gap
	assert(used <= width, `The cards use {used} of {width} pixels`)
	assert(card >= 40, `A card is only {card} wide at {width}`)
end

-- 300 pixels of content leave 132 for the biggest card on a Galaxy A06, where the cards shrank to dots.
local small = DailyFit.cards(586, 132, 10)
assert(small >= 40, `A card is only {small} wide on a Galaxy A06`)
assert(math.floor(small * 1.92 * 1.17) <= 132, "and the last one is no taller than its room")
print("ok: Daily window")
