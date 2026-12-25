--!strict
-- Where the card for a rare part and an admin's announcement stand: at the top in the middle, below whatever is there
-- already, and never down at the crosshair. Justin asked for both on 2026-12-25, without a sound.
local AlertLayout = require("./AlertLayout")
local EdgeColumn = require("./EdgeColumn")
local Grades = require("./Grades")
local TextPx = require("./TextPx")

local NoticeLayout = {}

-- In offsets. `tall` of the screen is what is left below Roblox's top bar, and `strip` is the height of that bar.
export type Rect = { left: number, right: number, top: number, bottom: number }
export type Card = { widths: { number }, big: number, name: number, small: number, pad: number }
export type Banner = { widths: { number }, tag: number, text: number }

-- From the edges of the screen, between two things, and how far above the crosshair a slot has to end.
local EDGE, GAP, CROSSHAIR = 8, 8, 20
-- A card that finds no room for this many seconds goes away, because on a phone the goal and the tip make way for it.
-- The longest announcement takes the room for 18.
NoticeLayout.MOST_WAIT = 20

local function isSmall(width: number, height: number): boolean
	return width < AlertLayout.SMALL or height < AlertLayout.SMALL
end

-- The widest first. A narrower one is for where the full one would have to move down.
local function widths(screenWidth: number, list: { number }): { number }
	local made = {}
	for _, wide in list do
		table.insert(made, math.clamp(wide, 0, math.max(screenWidth - 2 * EDGE, 0)))
	end
	return made
end

-- The letters are the design's, so a label's TextSize comes from TextPx.
function NoticeLayout.card(screenWidth: number, screenHeight: number): Card
	local small = isSmall(screenWidth, screenHeight)
	return {
		widths = widths(screenWidth, if small then { 380, 340, 300 } else { 500, 420 }),
		big = if small then 14 else 22,
		name = if small then 12 else 16,
		small = if small then 11 else 13,
		pad = if small then 2 else 6,
	}
end

function NoticeLayout.banner(screenWidth: number, screenHeight: number): Banner
	local small = isSmall(screenWidth, screenHeight)
	return {
		widths = widths(screenWidth, if small then { 520, 420, 320 } else { 760, 620, 460 }),
		tag = if small then 11 else 13,
		text = if small then 12 else 17,
	}
end

-- About how wide a sentence of small letters is, in pixels. A name can be all wide letters.
local function sentence(text: string, letters: number): number
	local wide = select(2, string.gsub(text, "[WMmw@]", ""))
	return ((utf8.len(text) or #text) + 0.7 * wide) * letters * 0.55
end

-- How many lines a text takes in `room` pixels, its own line breaks included.
local function lines(text: string, room: number, letters: number): number
	local count = 0
	for _, line in string.split(text, "\n") do
		count += math.max(1, math.ceil(sentence(line, letters) / math.max(room, 1)))
	end
	return count
end

-- The second line of a card: who got the part and how. Where it doesn't fit in `room` pixels on one line, the facts
-- about the luck go below.
function NoticeLayout.detail(who: string, facts: string, room: number, letters: number): string
	if facts == "" then
		return who
	end
	local one = `{who} · {facts}`
	return if sentence(one, letters) <= room then one else `{who}\n{facts}`
end

-- The lowest a slot may reach, so it ends above the crosshair in the middle of the screen.
function NoticeLayout.lowest(screenHeight: number, strip: number): number
	return (screenHeight + strip) / 2 - CROSSHAIR - strip
end

-- The first free place from `start` down, in the middle of the screen or with its left edge at `at`, as the left edge, the top and the width. Of the widths it takes the one that
-- stands highest. `fits` is false where even that would reach the crosshair.
function NoticeLayout.place(
	screenWidth: number,
	screenHeight: number,
	strip: number,
	list: { number },
	tall: number,
	start: number,
	blockers: { Rect },
	at: number?
): (number, number, number, boolean)
	local bestLeft, bestTop, bestWide = 0, math.huge, 0
	for _, wide in list do
		local left = at or math.floor((screenWidth - wide) / 2)
		local top = start
		local moved = true
		while moved do
			moved = false
			for _, one in blockers do
				local isBeside = one.right <= left or one.left >= left + wide
				if not isBeside and one.top < top + tall + GAP and one.bottom + GAP > top then
					top = one.bottom + GAP
					moved = true
				end
			end
		end
		if top < bestTop then
			bestLeft, bestTop, bestWide = left, top, wide
		end
	end
	return bestLeft, bestTop, bestWide, bestTop + tall <= NoticeLayout.lowest(screenHeight, strip)
end

export type CardSlot = { left: number, top: number, width: number, height: number, detail: string, fits: boolean }

-- The card with its small picture, which is as wide as the card is tall, and the text beside it.
function NoticeLayout.placeCard(
	screenWidth: number,
	screenHeight: number,
	strip: number,
	start: number,
	blockers: { Rect },
	who: string,
	facts: string
): CardSlot
	local card = NoticeLayout.card(screenWidth, screenHeight)
	local best: CardSlot? = nil
	local tries: { { wide: number, at: number? } } = {}
	for _, wide in card.widths do
		table.insert(tries, { wide = wide })
	end
	-- An upright phone has the menu and the settings below the shop, as squares at the left. Below them it is too low for
	-- a card, so it goes beside them.
	if EdgeColumn.rowEnds(screenWidth, screenHeight) > 0 then
		local x, _, square = EdgeColumn.place(EdgeColumn.MENU, screenWidth, screenHeight, false)
		local at = x + square + GAP
		table.insert(tries, { wide = screenWidth - at - EDGE, at = at })
	end
	for _, try in tries do
		local wide = try.wide
		local first = TextPx.size(card.big, false)
		local one = 2 * card.pad + first + TextPx.size(card.small, false)
		local room = wide - one - 2 * card.pad - 8
		local detail = NoticeLayout.detail(who, facts, room, card.small)
		local rows = lines(detail, room, card.small)
		local tall = 2 * card.pad + first + rows * TextPx.size(card.small, false)
		local left, top, _, fits =
			NoticeLayout.place(screenWidth, screenHeight, strip, { wide }, tall, start, blockers, try.at)
		if not best or top < best.top then
			best = { left = left, top = top, width = wide, height = tall, detail = detail, fits = fits }
		end
	end
	return assert(best, "No width to try")
end

export type BannerSlot = { left: number, top: number, width: number, height: number, isStacked: boolean }

-- The strip for an announcement, with its tag before the text, or above it where the strip is narrow. It always shows:
-- with no room left it moves up over what is there, never down to the crosshair.
function NoticeLayout.placeBanner(
	screenWidth: number,
	screenHeight: number,
	strip: number,
	start: number,
	blockers: { Rect },
	text: string
): BannerSlot
	local banner = NoticeLayout.banner(screenWidth, screenHeight)
	local tagWide = TextPx.boldCapitals("ANNOUNCEMENT", banner.tag) + 16
	local lowest = NoticeLayout.lowest(screenHeight, strip)
	-- Highest wins, but one that fits above the crosshair wins over one that doesn't.
	local function find(list: { number }, at: number?): BannerSlot
		local best: BannerSlot? = nil
		for _, wide in list do
			local isStacked = wide < 520
			local room = wide - 24 - if isStacked then 0 else tagWide + 10
			local tall = 12 + lines(text, room, banner.text) * TextPx.size(banner.text, false)
			tall += if isStacked then TextPx.size(banner.tag, false) + 4 else 0
			local left, top = NoticeLayout.place(screenWidth, screenHeight, strip, { wide }, tall, start, blockers, at)
			local made = { left = left, top = top, width = wide, height = tall, isStacked = isStacked }
			local isBetter = not best
				or (top + tall <= lowest and best.top + best.height > lowest)
				or (top < best.top and (top + tall <= lowest or best.top + best.height > lowest))
			if isBetter then
				best = made
			end
		end
		return assert(best, "No width to try")
	end
	local made = find(banner.widths)
	if made.top + made.height > lowest then
		-- An upright phone in a fight has Fire at the right, so there it moves to the left edge, beside the button.
		local aside = find(widths(screenWidth, { 270, 230 }), EDGE)
		if aside.top + aside.height <= lowest then
			return aside
		end
	end
	made.top = math.max(start, math.min(made.top, lowest - made.height))
	return made
end

-- How loud a part's card looks: 1 up to grade 9, 2 for grades 10 and 11, 3 for the highest.
function NoticeLayout.step(grade: number): number
	return if grade >= #Grades.names then 3 elseif grade >= 10 then 2 else 1
end

-- How long an announcement stays, in seconds: at least 6, and longer for a longer text.
function NoticeLayout.readFor(text: string): number
	return math.clamp(3 + (utf8.len(text) or #text) / 14, 6, 18)
end

return NoticeLayout
