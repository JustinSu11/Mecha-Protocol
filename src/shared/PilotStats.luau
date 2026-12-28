--!strict
-- What the Stats screen says about a pilot: their totals from every match so far, and the numbers worked out from them.
-- The totals are the ones achievements already count, so everyone's history is there from the start.
local BuildRules = require("./BuildRules")
local Parts = require("./Parts")
local SaveRecord = require("./SaveRecord")
local UiText = require("./UiText")

local PilotStats = {}

export type Sheet = {
	level: number,
	fights: number,
	wins: number,
	kills: number,
	guns: number,
	rams: number,
	blades: number,
	fists: number,
	-- Destroyed mechs with at least twice the Power of the pilot's own.
	giants: number,
	deaths: number,
	damage: number,
}

-- One line of the list of players in the server.
export type Line = { id: number, name: string, clan: string?, sheet: Sheet, power: number }

-- Everything anyone may see about a pilot. `clone`, `title` and `clan` are what shows over their head, so only pilots in
-- the same server have a title or a clan here.
export type File = {
	id: number,
	name: string,
	clone: number,
	title: string?,
	clan: string?,
	sheet: Sheet,
	build: BuildRules.Build,
}

-- One line of a mech's part list.
export type PartLine = { name: string, grade: number, count: number }

function PilotStats.of(save: SaveRecord.Save): Sheet
	local feats = save.feats
	return {
		level = save.level,
		fights = feats.Fights or 0,
		wins = feats.Wins or 0,
		kills = feats.Kills or 0,
		guns = feats.ShotKills or 0,
		rams = feats.RamKills or 0,
		blades = feats.BladeKills or 0,
		fists = feats.PunchKills or 0,
		giants = feats.GiantKills or 0,
		deaths = save.deaths,
		damage = feats.Damage or 0,
	}
end

-- The share of fights won, as a whole percentage. A pilot without a fight has none.
function PilotStats.winRate(sheet: Sheet): number
	return if sheet.fights > 0 then math.round(sheet.wins / sheet.fights * 100) else 0
end

-- Under the number of wins, such as "50% of 1,000 fights".
function PilotStats.winText(sheet: Sheet): string
	local fights = if sheet.fights == 1 then "fight" else "fights"
	return `{PilotStats.winRate(sheet)}% of {UiText.number(sheet.fights)} {fights}`
end

-- Mechs destroyed for each death, such as "3.9". A pilot who never died counts as having died once, as most games do.
function PilotStats.ratio(sheet: Sheet): string
	return string.format("%.1f", sheet.kills / math.max(1, sheet.deaths))
end

-- The average of a total over the fights so far.
function PilotStats.perFight(sheet: Sheet, total: number): number
	return total / math.max(1, sheet.fights)
end

-- A big total in few letters: 9,075 stays, 18,400 becomes "18.4K" and 1,842,300 becomes "1.84M".
-- It never rounds up, so nobody reads a million before they have it.
function PilotStats.short(value: number): string
	if value >= 1e6 then
		return string.format("%.2fM", value // 1e4 / 100)
	elseif value >= 1e4 then
		return string.format("%.1fK", value // 100 / 10)
	end
	local digits = string.format("%d", value // 1)
	return (string.gsub(digits, "^(%d)(%d%d%d)$", "%1,%2"))
end

-- The highest level first, then the most mechs destroyed, then by name, so the list doesn't jump around.
function PilotStats.sort(lines: { Line })
	table.sort(lines, function(a: Line, b: Line): boolean
		if a.sheet.level ~= b.sheet.level then
			return a.sheet.level > b.sheet.level
		elseif a.sheet.kills ~= b.sheet.kills then
			return a.sheet.kills > b.sheet.kills
		end
		return a.name < b.name
	end)
end

-- The parts of a mech with how many of each it has: the highest grade first, then by name.
function PilotStats.parts(build: BuildRules.Build): { PartLine }
	local counts: { [string]: number } = {}
	for _, placed in build do
		counts[placed.id] = (counts[placed.id] or 0) + 1
	end
	local found: { PartLine } = {}
	for id, count in counts do
		local part = Parts.list[id]
		if part then
			table.insert(found, { name = part.name, grade = part.grade, count = count })
		end
	end
	table.sort(found, function(a: PartLine, b: PartLine): boolean
		return if a.grade ~= b.grade then a.grade > b.grade else a.name < b.name
	end)
	return found
end

return PilotStats
