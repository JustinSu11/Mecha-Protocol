--!strict
-- Decides which crates a player earns from a week of fights, without any Roblox objects. The numbers come from
-- docs/DESIGN.md. Single fights no longer drop crates: the day's crates come from MatchRewards.
local CrateDrops = {}

-- Part of a save. `week` is the week that `weekFights` belongs to. `fights`, `dry` and `day` belonged to the crate
-- that every third fight dropped until 2026-12-21. They stay so the save format doesn't change.
export type Drops = { fights: number, dry: number, day: number, week: number, weekFights: number }

CrateDrops.FIGHTS_FOR_WARDEN = 15
local DAY = 86400

-- Weeks start on Monday at 00:00 UTC. Day 0 was a Thursday.
local function weekOf(now: number): number
	return (now // DAY + 3) // 7
end

-- How many fights of this week count toward the Warden Crate so far.
function CrateDrops.fightsThisWeek(drops: Drops, now: number): number
	return if drops.week == weekOf(now) then drops.weekFights else 0
end

-- Call after every finished fight in which the player dealt damage. Returns the crates it gave.
-- `now` is in seconds, as given by os.time.
function CrateDrops.finishFight(drops: Drops, now: number): { string }
	local given: { string } = {}
	local week = weekOf(now)
	if drops.week ~= week then
		drops.week = week
		drops.weekFights = 0
	end
	drops.weekFights += 1
	if drops.weekFights == CrateDrops.FIGHTS_FOR_WARDEN then
		table.insert(given, "Warden")
	end
	return given
end

return CrateDrops
