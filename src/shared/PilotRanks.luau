--!strict
-- Pilot ranks: titles for the days a player has played, each with a small Scrap gift. A day counts once, when the player
-- deals damage in a match. Days off cost nothing, as in Warframe's Daily Tribute. Robux never buys a day.
local PilotRanks = {}

-- `title` is the ID of the rank's title in Titles.luau.
export type Rank = { title: string, days: number, scrap: number }
export type Progress = { scrap: number, extras: { [string]: number } }

local list: { Rank } = {
	{ title = "FreshClone", days = 3, scrap = 400 },
	{ title = "Deckhand", days = 7, scrap = 800 },
	{ title = "RigPilot", days = 14, scrap = 1200 },
	{ title = "Veteran", days = 30, scrap = 1600 },
	{ title = "OldHand", days = 60, scrap = 2400 },
	{ title = "IronPilot", days = 100, scrap = 3200 },
	{ title = "LivingLegend", days = 200, scrap = 4800 },
}
PilotRanks.list = list

-- What a save's extras call the number of days played, and the last of them in days since 1970 UTC.
PilotRanks.DAYS, PilotRanks.LAST = "DaysPlayed", "LastDayPlayed"

function PilotRanks.of(title: string): Rank?
	for _, rank in list do
		if rank.title == title then
			return rank
		end
	end
	return nil
end

-- Counts `day` if it is new, and returns the rank it reached.
function PilotRanks.count(save: Progress, day: number): Rank?
	local extras = save.extras
	if (extras[PilotRanks.LAST] or 0) >= day then
		return nil
	end
	extras[PilotRanks.LAST] = day
	local days = (extras[PilotRanks.DAYS] or 0) + 1
	extras[PilotRanks.DAYS] = days
	for _, rank in list do
		if rank.days == days then
			extras[`Title{rank.title}`] = 1
			save.scrap += rank.scrap
			return rank
		end
	end
	return nil
end

return PilotRanks
