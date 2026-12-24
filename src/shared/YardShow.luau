--!strict
-- What the big screens on the yard's stage show, as docs/maps/yard-look.md says: the mechs of the best
-- pilots, one at a time.
local BuildRules = require("./BuildRules")
local PilotStats = require("./PilotStats")

local YardShow = {}

-- The tags of the four screens and of the strip for text below each one.
YardShow.SCREEN, YardShow.STRIP = "StageScreen", "StageStrip"
-- How long each mech stays, in seconds, and how many of the best get a turn.
YardShow.SECONDS, YardShow.MOST = 12, 3
-- One lucky fight doesn't make a top performer: whoever has fewer than this many comes after the others.
YardShow.FIGHTS = 5

-- One turn: the pilot's place among the `count` that are shown, and their stats in two lines.
export type Turn = {
	id: number,
	name: string,
	place: number,
	count: number,
	notes: { string },
	build: BuildRules.Build,
}

-- These pilots with the best performer first: by K/D, as the Stats window shows it, and then by mechs destroyed. Without
-- those who never destroyed a mech in a match.
function YardShow.ranked(lines: { PilotStats.Line }): { PilotStats.Line }
	local found: { PilotStats.Line } = {}
	for _, line in lines do
		if line.sheet.kills > 0 then
			table.insert(found, line)
		end
	end
	table.sort(found, function(a: PilotStats.Line, b: PilotStats.Line): boolean
		local one, other = a.sheet, b.sheet
		local isProven, isOther = one.fights >= YardShow.FIGHTS, other.fights >= YardShow.FIGHTS
		if isProven ~= isOther then
			return isProven
		end
		local rate, against = one.kills / math.max(1, one.deaths), other.kills / math.max(1, other.deaths)
		if rate ~= against then
			return rate > against
		elseif one.kills ~= other.kills then
			return one.kills > other.kills
		end
		return a.id < b.id
	end)
	return found
end

-- What a screen says about a pilot's stats.
function YardShow.notes(sheet: PilotStats.Sheet): { string }
	return {
		`K/D {PilotStats.ratio(sheet)}   WINS {PilotStats.short(sheet.wins)}`,
		`MECHS DESTROYED {PilotStats.short(sheet.kills)}`,
	}
end

-- What the strips say about the next match, from left to right: one text if nobody waits for it, and three otherwise.
-- `timeLeft` is in seconds, and nothing while another match still runs.
function YardShow.strip(queued: number, timeLeft: number?): { string }
	if queued == 0 then
		return { "PRESS FIGHT TO PLAY" }
	end
	local starts = if not timeLeft
		then "SOON"
		elseif timeLeft <= 0 then "NOW"
		else string.format("%d:%02d", timeLeft // 60, timeLeft % 60)
	return { "NEXT FIGHT", starts, if queued == 1 then "1 PILOT IN" else `{queued} PILOTS IN` }
end

return YardShow
