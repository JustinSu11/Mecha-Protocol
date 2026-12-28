--!strict
-- What the card after a level up says, when it shows, and what the page of borders lists. Justin decided on 2026-12-24
-- that every level gives a crate, and every tenth a border and a title too. See docs/DESIGN.md.
local Borders = require("./Borders")
local Crates = require("./Crates")
local Levels = require("./Levels")
local Parts = require("./Parts")
local Titles = require("./Titles")

local LevelShow = {}

-- Seconds the card stays on screen.
LevelShow.SHOWN_FOR = 12
-- The crates a level gives, worst first.
local CRATES = { "Rustbox", "Lockbox", "Warden", "Doomsday" }

-- One picture with two lines beside it. `picture` is a level for a border, a part's ID or a crate's ID.
export type Row = { kind: "border" | "part" | "crate", picture: string, name: string, detail: string }
-- `crate` is the one the button opens: the best of them.
export type Card = { heading: string, rows: { Row }, crate: string, button: string }

-- The card for going from level `seen` to `level`, one card however many levels that is. Nothing without a new level.
function LevelShow.card(seen: number, level: number): Card?
	if level <= seen then
		return nil
	end
	local rows: { Row } = {}
	-- Only the highest tenth level passed: its border is the one the player wears now.
	local tenth = level // 10 * 10
	if tenth > seen then
		local title = Titles.forLevel(tenth)
		local border = assert(Borders.at(tenth), "A tenth level has a border")
		table.insert(rows, {
			kind = "border" :: "border",
			picture = tostring(tenth),
			name = if title then title.name else "A new star",
			detail = if title
				then "Your new border and title"
				else `Your border now has {border.stars} {if border.stars == 1 then "star" else "stars"}`,
		})
	end
	if seen < 2 and level >= 2 then
		local gun = Levels.FIRST_GUN
		table.insert(rows, {
			kind = "part" :: "part",
			picture = gun,
			name = Parts.list[gun].name,
			detail = "A new gun for level 2",
		})
	end
	local counts: { [string]: number } = {}
	for reached = seen + 1, level do
		local crate = Levels.crate(reached)
		counts[crate] = (counts[crate] or 0) + 1
	end
	local best, list = "", {}
	for _, id in CRATES do
		local count = counts[id]
		if count then
			best = id
			table.insert(list, `{count} {Crates.list[id].name}`)
		end
	end
	local total = level - seen
	table.insert(rows, {
		kind = "crate" :: "crate",
		picture = best,
		name = if total == 1 then Crates.list[best].name else `{total} crates`,
		detail = if total == 1 then "One crate for every level" else table.concat(list, ", "),
	})
	return {
		heading = `Level {level}`,
		rows = rows,
		crate = best,
		button = if total == 1 then "Open the crate" else "Open the crates",
	}
end

-- What is going on around the player.
export type Around = {
	inMatch: boolean,
	isQueued: boolean,
	-- One of the hangar's windows or the Leaderboard is open.
	isWindowOpen: boolean,
	isResults: boolean,
	-- Anything else in the way, such as a crate that is opening, the builder or a guided step.
	isBusy: boolean,
}

-- What the card does now. `up` is how long it has been on screen, or nil while it hasn't shown yet. It waits for the
-- hangar, and once it has shown, queueing, a window or a match puts it away for good. Returns the new `up` too.
function LevelShow.step(up: number?, passed: number, around: Around): ("show" | "wait" | "gone", number?)
	local left = around.inMatch or around.isQueued or around.isWindowOpen
	if up and left then
		return "gone", up
	end
	if left or around.isResults or around.isBusy then
		return "wait", up
	end
	local now = if up then up + passed else 0
	if now >= LevelShow.SHOWN_FOR then
		return "gone", now
	end
	return "show", now
end

-- One of the borders, for the page that shows them all. `isMine` is the one the player wears now.
export type Entry = { level: number, title: string, isOwned: boolean, isMine: boolean, stars: number }

function LevelShow.borders(level: number): { Entry }
	local mine = Borders.at(level)
	local entries: { Entry } = {}
	for at = 10, math.huge, 10 do
		local title = Titles.forLevel(at)
		if not title then
			break
		end
		local border = assert(Borders.at(at), "A tenth level has a border")
		local isMine = mine ~= nil and mine.grade == border.grade
		table.insert(entries, {
			level = at,
			title = title.name,
			isOwned = level >= at,
			isMine = isMine,
			stars = if mine and isMine then mine.stars else 0,
		})
	end
	return entries
end

return LevelShow
