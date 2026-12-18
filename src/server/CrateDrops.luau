--!strict
-- Decides which crates a player earns from fights, without any Roblox objects. The numbers come from docs/DESIGN.md.
local CrateDrops = {}

-- Part of a save. `fights` counts toward the next crate, and `dry` counts crates since the last Doomsday Crate.
-- `day` is the last day a crate dropped, and `week` is the week that `weekFights` belongs to.
export type Drops = { fights: number, dry: number, day: number, week: number, weekFights: number }

local FIGHTS_PER_CRATE = 3
local FIGHTS_FOR_WARDEN = 15
-- At least every 40th crate is a Doomsday Crate.
CrateDrops.GUARANTEE = 40
-- The chance of each crate in percent.
local CHANCES = {
	{ id = "Doomsday", chance = 2 },
	{ id = "Warden", chance = 8 },
	{ id = "Lockbox", chance = 28 },
	{ id = "Rustbox", chance = 62 },
}
local DAY = 86400

local function pick(roll: number): string
	local passed = 0
	for _, entry in CHANCES do
		passed += entry.chance
		if roll * 100 < passed then
			return entry.id
		end
	end
	return "Rustbox"
end

-- Call after every finished fight in which the player dealt damage. Returns the crates it gave.
-- `roll` is a random number from 0 up to but not including 1, and `now` is in seconds, as given by os.time.
function CrateDrops.finishFight(drops: Drops, roll: number, now: number): { string }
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

	drops.fights += 1
	if drops.fights >= FIGHTS_PER_CRATE then
		drops.fights = 0
		local id = if drops.dry + 1 >= CrateDrops.GUARANTEE then "Doomsday" else pick(roll)
		if id == "Rustbox" and drops.day ~= day then
			-- The first crate each day is at least a Lockbox.
			id = "Lockbox"
		end
		drops.day = day
		drops.dry = if id == "Doomsday" then 0 else drops.dry + 1
		table.insert(given, id)
	end
	return given
end

return CrateDrops
