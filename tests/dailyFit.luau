--!strict
local DailyFit = require("../src/shared/DailyFit")

-- Danny's agent asked on 2026-12-22 for at least 300 pixels of content under the tabs (HANDOFF D79).
assert(DailyFit.LEAST_HEIGHT == 300)

-- Ten cards fit on their line at every width, each with 8 pixels for its edge. The last one is 1.17 times as wide. At
-- 684 by 501 the line has 644 pixels, and the first and the last card ran off the screen there.
for width = 560, 1300 do
	assert(DailyFit.lines(width, 10) == 1, `The cards should stand on one line at {width}`)
	local card, gap = DailyFit.cards(width, 1000, 10)
	local used = 9 * (card + 8) + math.floor(card * 1.17) + 8 + 9 * gap
	assert(used <= width, `The cards use {used} of {width} pixels`)
	assert(card >= 40, `A card is only {card} wide at {width}`)
end

-- 300 pixels of content leave 132 for the biggest card on a Galaxy A06, where the cards shrank to dots.
local small = DailyFit.cards(586, 132, 10)
assert(small >= 40, `A card is only {small} wide on a Galaxy A06`)
assert(math.floor(small * 1.92 * 1.17) <= 132, "and the last one is no taller than its room")

-- Everything works on an upright phone too (DESIGN.md). Phones are 320 to 480 pixels wide, and 40 of that is the edge of
-- the window and its page. Ten cards on one line were 20 pixels wide there, which broke "Rustbox" over three lines.
for width = 280, 440 do
	assert(DailyFit.lines(width, 10) == 2, `The cards should stand on two lines at {width}`)
	local card, gap = DailyFit.cards(width, 1000, 5)
	local used = 4 * (card + 8) + math.floor(card * 1.17) + 8 + 4 * gap
	assert(used <= width, `The cards use {used} of {width} pixels`)
	assert(card >= 40, `A card is only {card} wide at {width}`)
end

-- The six for time played stand on one line or on two of three.
for width = 280, 1300 do
	local perLine = if DailyFit.lines(width, 10) == 1 then 6 else 3
	local card, gap = DailyFit.cards(width, 1000, perLine)
	local used = (perLine - 1) * (card + 8) + math.floor(card * 1.17) + 8 + (perLine - 1) * gap
	assert(used <= width and card >= 70, `The time cards use {used} of {width} pixels, each {card}`)
end
print("ok: Daily window")
