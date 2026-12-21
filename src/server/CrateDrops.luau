--!strict
-- Decides which crates a player earns from a week of fights, without any Roblox objects. The numbers come from
-- docs/DESIGN.md. Single fights no longer drop crates: the day's crates come from MatchRewards.
local CrateDrops = {}

-- Part of a save. `week` is the week that `weekFights` belongs to. `fights`, `dry` and `day` belonged to the crate
-- that every third fight dropped until 2026-12-21. They stay so the save format doesn't change.
export type Drops = { fights: number, dry: number, day: number, week: number, weekFights: number }

local FIGHTS_FOR_WARDEN = 15
local DAY = 86400

-- Call after every finished fight in which the player dealt damage. Returns the crates it gave.
-- `now` is in seconds, as given by os.time.
function CrateDrops.finishFight(drops: Drops, now: number): { string }
	local given: { string } = {}
	local day = now // DAY
	-- Weeks start on Monday at 00:00 UTC. Day 0 was a Thursday.
	local week = (day + 3) // 7
	if drops.week ~= week then
		drops.week = week
		drops.weekFights = 0
	end
	drops.weekFights += 1
	if drops.weekFights == FIGHTS_FOR_WARDEN then
		table.insert(given, "Warden")
	end
	return given
end

return CrateDrops
