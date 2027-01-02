--!strict
-- What the big screens on the yard's stage show, as docs/maps/yard-look.md says: the mechs of the best
-- pilots, one at a time, and the scores while a fight is on.
local BuildRules = require("./BuildRules")
local PilotStats = require("./PilotStats")
local Scoreboard = require("./Scoreboard")
local Teams = require("./Teams")
local UiText = require("./UiText")

local YardShow = {}

-- The tags of the four screens and of the strip for text below each one.
YardShow.SCREEN, YardShow.STRIP = "StageScreen", "StageStrip"
-- How long each mech stays, in seconds, and how many of the best get a turn.
YardShow.SECONDS, YardShow.MOST = 12, 3
-- One lucky fight doesn't make a top performer: whoever has fewer than this many comes after the others.
YardShow.FIGHTS = 5
-- How many squads the table of scores has room for.
YardShow.ROWS = 5

-- One turn: the pilot's place among the `count` that are shown, and their stats in two lines.
export type Turn = {
	id: number,
	name: string,
	place: number,
	count: number,
	notes: { string },
	build: BuildRules.Build,
}

-- One row of the table of scores. `share` is the squad's score as a part of the best one, for the line below it.
export type Score = { place: number, names: string, score: number, share: number, alive: boolean }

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

-- The best squads of a fight, the highest score first.
function YardShow.scores(rows: { Scoreboard.Row }): { Score }
	local names: { [number]: { string } } = {}
	for _, row in rows do
		names[row.squad] = names[row.squad] or {}
		-- Sixteen names don't fit, so a team goes by its number.
		if table.find(Teams.IDS, row.squad) then
			names[row.squad] = { Teams.name(row.squad) }
		else
			table.insert(names[row.squad], row.name)
		end
	end
	local found: { Score } = {}
	local best = 0
	for place, squad in Scoreboard.squads(rows) do
		if place > YardShow.ROWS then
			break
		end
		best = math.max(best, squad.score)
		table.insert(found, {
			place = place,
			names = table.concat(names[squad.squad], " + "),
			score = squad.score,
			share = if best > 0 then squad.score / best else 0,
			alive = squad.alive,
		})
	end
	return found
end

-- What the strips say while a fight is on, with the seconds until it ends and how many mechs still work.
function YardShow.fightStrip(timeLeft: number, alive: number): { string }
	return { "FIGHT ON", UiText.clock(timeLeft), if alive == 1 then "1 MECH LEFT" else `{alive} MECHS LEFT` }
end

-- What the strips say about the next match, from left to right: one text if nobody waits for it, and three otherwise.
-- `timeLeft` is in seconds, and nothing while another match still runs.
function YardShow.strip(queued: number, timeLeft: number?): { string }
	if queued == 0 then
		return { "PRESS FIGHT TO PLAY" }
	end
	local starts = if not timeLeft then "SOON" elseif timeLeft <= 0 then "NOW" else UiText.clock(timeLeft)
	return { "NEXT FIGHT", starts, if queued == 1 then "1 PILOT IN" else `{queued} PILOTS IN` }
end

return YardShow
