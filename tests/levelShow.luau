--!strict
-- The card after a level up and the page of borders. Justin on 2026-12-24: a crate for every level, a border and a
-- title every 10, the Doomsday crate every 50.
local LevelShow = require("../src/shared/LevelShow")
local BorderShapes = require("../src/shared/BorderShapes")

local function words(seen: number, level: number): { string }
	local card = assert(LevelShow.card(seen, level), "a new level has a card")
	local said = { card.heading, card.button }
	for _, row in card.rows do
		table.insert(said, `{row.kind}: {row.name} | {row.detail}`)
	end
	return said
end

local function same(got: { string }, wanted: { string })
	assert(#got == #wanted, `got {table.concat(got, " / ")}`)
	for at, line in wanted do
		assert(got[at] == line, `got {got[at]}, wanted {line}`)
	end
end

assert(LevelShow.card(5, 5) == nil, "no card without a new level")

same(words(1, 2), {
	"Level 2",
	"Open the crate",
	"part: Rivet Gun | A new gun for level 2",
	"crate: Rustbox | One crate for every level",
})
same(words(9, 10), {
	"Level 10",
	"Open the crate",
	"border: Junkyard Dog | Your new border and title",
	"crate: Rustbox | One crate for every level",
})
same(words(10, 11), { "Level 11", "Open the crate", "crate: Lockbox | One crate for every level" })
same(words(49, 50), {
	"Level 50",
	"Open the crate",
	"border: Drill Sergeant | Your new border and title",
	"crate: Doomsday Crate | One crate for every level",
})
same(words(119, 120), {
	"Level 120",
	"Open the crate",
	"border: Walking Calamity | Your new border and title",
	"crate: Warden Crate | One crate for every level",
})
same(words(129, 130), {
	"Level 130",
	"Open the crate",
	"border: A new star | Your border now has 1 star",
	"crate: Warden Crate | One crate for every level",
})

-- Three levels at once are one card, with the border of the tenth level among them and the best crate to open.
same(words(9, 12), {
	"Level 12",
	"Open the crates",
	"border: Junkyard Dog | Your new border and title",
	"crate: 3 crates | 1 Rustbox, 2 Lockbox",
})
assert(assert(LevelShow.card(9, 12)).crate == "Lockbox", "opens the best of them")
assert(assert(LevelShow.card(48, 51)).crate == "Doomsday", "the Doomsday crate is the best one")

-- When it waits and when it goes.
local CLEAR = { inMatch = false, isQueued = false, isWindowOpen = false, isResults = false, isBusy = false }
local function with(name: string): LevelShow.Around
	local around = table.clone(CLEAR)
	if name == "inMatch" then
		around.inMatch = true
	elseif name == "isQueued" then
		around.isQueued = true
	elseif name == "isWindowOpen" then
		around.isWindowOpen = true
	elseif name == "isResults" then
		around.isResults = true
	else
		around.isBusy = true
	end
	return around
end

for _, name in { "inMatch", "isQueued", "isWindowOpen", "isResults", "isBusy" } do
	local what, up = LevelShow.step(nil, 1, with(name))
	assert(what == "wait" and up == nil, `{name}: a card that hasn't shown waits`)
end
-- Once shown, queueing, a window or a match put it away.
for _, name in { "inMatch", "isQueued", "isWindowOpen" } do
	assert(LevelShow.step(3, 1, with(name)) == "gone", `{name} puts it away`)
end
-- Anything else in the way only holds it, and its time stands still.
local held, stood = LevelShow.step(3, 100, with("isBusy"))
assert(held == "wait" and stood == 3, "waits without losing time")

local what, up = LevelShow.step(nil, 1, CLEAR)
assert(what == "show" and up == 0, "shows in the hangar")
assert(LevelShow.step(0, 11.9, CLEAR) == "show", "still there before 12 seconds")
assert(LevelShow.step(0, 12, CLEAR) == "gone", "gone after 12 seconds")

-- The page of borders: twelve, one every 10 levels.
local function page(level: number): (number, number?, number)
	local rows = LevelShow.borders(level)
	assert(#rows == 12, "twelve borders")
	local owned, mine, stars = 0, nil, 0
	for at, row in rows do
		assert(row.level == at * 10, "one every 10 levels")
		owned += if row.isOwned then 1 else 0
		stars += row.stars
		if row.isMine then
			assert(mine == nil, "only one is worn")
			mine = row.level
		end
	end
	return owned, mine, stars
end
local titles = LevelShow.borders(1)
assert(titles[1].title == "Junkyard Dog" and titles[12].title == "Walking Calamity", "each with its title")
local owned, mine, stars = page(1)
assert(owned == 0 and mine == nil and stars == 0, "level 1 has none")
owned, mine, stars = page(25)
assert(owned == 2 and mine == 20 and stars == 0, "level 25 wears the second")
owned, mine, stars = page(135)
assert(owned == 12 and mine == 120 and stars == 1, "level 135 wears the last with one star")

-- Every border has a shape that stays in its square.
assert(#BorderShapes.borders == 12, "twelve shapes")
for _, shape in BorderShapes.borders do
	local strips = BorderShapes.strips(shape)
	assert(#strips > 0, "a shape has strips")
	for _, strip in strips do
		assert(strip.left >= 0 and strip.right <= 120 and strip.top >= 0 and strip.bottom <= 120, "inside the square")
		assert(strip.right > strip.left and strip.bottom > strip.top, "a strip has a size")
	end
end

print("levelShow tests passed")
