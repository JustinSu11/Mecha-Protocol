--!strict
-- Justin asked on 2026-12-25 for a card near the top, with a border in the rarity's color, when someone gets a rare
-- part, and for announcements in a banner. Neither has a sound, so both have to be seen, and neither may be in the way.
local NoticeLayout = require("../src/shared/NoticeLayout")
local TextPx = require("../src/shared/TextPx")

-- Name, width, height and Roblox's top bar, in pixels of the screen. A TV draws everything bigger.
local DEVICES = {
	{ "phone", 844, 390, 58, 1 },
	{ "small phone", 667, 375, 58, 1 },
	{ "upright phone", 360, 800, 58, 1 },
	{ "iPad", 1180, 820, 58, 1 },
	{ "PC", 1280, 720, 58, 1 },
	{ "TV", 1920, 1080, 58, 1080 / 624 },
}
local WHO, FACTS = "Dana pulled it from a Doomsday Crate", "0.05% chance · all servers"
local BORDER = 6
local NEWS = "Justin: Servers restart in 5 minutes for the new arena."

local function overlaps(a: NoticeLayout.Rect, b: NoticeLayout.Rect): boolean
	return a.left < b.right and b.left < a.right and a.top < b.bottom and b.top < a.bottom
end
local function rect(slot: { left: number, top: number, width: number, height: number }): NoticeLayout.Rect
	return { left = slot.left, right = slot.left + slot.width, top = slot.top, bottom = slot.top + slot.height }
end

for _, device in DEVICES do
	local name, scale = device[1] :: string, device[5] :: number
	local width = (device[2] :: number) / scale
	local strip = (device[4] :: number) / scale
	local full = (device[3] :: number) / scale
	local height = full - strip
	local start = 2 + BORDER

	local free = NoticeLayout.placeCard(width, height, strip, start, {}, WHO, FACTS)
	assert(free.fits, `{name}: the card shows`)
	assert(free.left >= BORDER and free.left + free.width <= width - BORDER, `{name}: the card is inside the screen`)
	assert(free.top >= BORDER, `{name}: the card is below Roblox's top bar`)
	assert(strip + free.top + free.height <= full / 3, `{name}: the card reaches the middle third`)
	assert(string.find(free.detail, WHO, 1, true) and string.find(free.detail, "all servers", 1, true))

	-- Something at the top in the middle, such as the match text: the card goes below it.
	local text = { left = width / 2 - 120, right = width / 2 + 120, top = 0, bottom = 40 }
	local below = NoticeLayout.placeCard(width, height, strip, start, { text }, WHO, FACTS)
	assert(below.fits and not overlaps(rect(below), text), `{name}: the card covers the match text`)
	assert(strip + below.top + below.height < full / 2, `{name}: the card reaches the middle of the screen`)

	-- With no room above the middle it waits.
	local tall = { left = 0, right = width, top = 0, bottom = height / 2 }
	assert(not NoticeLayout.placeCard(width, height, strip, start, { tall }, WHO, FACTS).fits, name)

	-- The announcement has the top slot, and the card sits below it.
	local banner = NoticeLayout.placeBanner(width, height, strip, 2, {}, NEWS)
	assert(banner.left >= 0 and banner.left + banner.width <= width, `{name}: the banner is inside the screen`)
	assert(strip + banner.top + banner.height <= full / 3, `{name}: the banner reaches the middle third`)
	local after = NoticeLayout.placeCard(width, height, strip, start, { rect(banner) }, WHO, FACTS)
	assert(not after.fits or not overlaps(rect(after), rect(banner)), `{name}: the card and the banner overlap`)
	-- The longest text an admin can send still ends above the middle.
	local long = NoticeLayout.placeBanner(width, height, strip, 2, { text }, "Justin: " .. string.rep("word ", 40))
	assert(strip + long.top + long.height < full / 2, `{name}: a long banner reaches the crosshair`)

	-- Readable: no letters under the smallest a phone's frames have.
	local card, sizes = NoticeLayout.card(width, height), NoticeLayout.banner(width, height)
	for _, letters in { card.big, card.name, card.small, sizes.tag, sizes.text } do
		assert(letters >= TextPx.LEAST_PHONE, `{name}: letters of {letters} pixels`)
	end
	assert(card.big > card.name and card.big > card.small, `{name}: the grade's name is the biggest`)
end

-- An upright phone in a fight has Fire at the right, a little below the weapons. The banner covers neither.
local fire = { left = 272, right = 344, top = 222, bottom = 294 }
local weapons = { left = 60, right = 300, top = 90, bottom = 160 }
local beside =
	NoticeLayout.placeBanner(360, 742, 58, 2, { fire, weapons, { left = 40, right = 320, top = 0, bottom = 90 } }, NEWS)
assert(not overlaps(rect(beside), fire) and not overlaps(rect(beside), weapons), "the banner covers a thumb button")

-- Three steps, and the highest grade is the loudest.
for grade, step in { [7] = 1, [9] = 1, [10] = 2, [11] = 2, [12] = 3 } do
	assert(NoticeLayout.step(grade) == step, `grade {grade}`)
end
assert(NoticeLayout.readFor("Hi") == 6, "an announcement stays at least 6 seconds")
assert(NoticeLayout.readFor(string.rep("a", 200)) > NoticeLayout.readFor(string.rep("a", 60)))
assert(NoticeLayout.readFor(string.rep("a", 60)) > 6, "a longer text stays longer")
assert(NoticeLayout.MOST_WAIT > NoticeLayout.readFor(string.rep("a", 1000)), "a card outlasts an announcement")
print("ok: the rare part card and the announcement banner on phones, tablets, PCs and TVs")
