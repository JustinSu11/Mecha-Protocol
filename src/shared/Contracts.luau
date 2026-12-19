--!strict
-- Three small jobs a day that each give a crate. Everyone gets the same ones, and missing a day costs nothing.
local Achievements = require("./Achievements")
local Crates = require("./Crates")

local Contracts = {}

-- `feat` is what is counted, as in Achievements. `crate` is the ID of the crate it gives, once.
export type Contract = { id: string, name: string, feat: string, goal: number, crate: string }
-- How far a player got on `day`, counted in days since 1970 UTC. A contract that reached its goal gave its crate.
export type Daily = { day: number, progress: { [string]: number } }

Contracts.DAY = 24 * 60 * 60

-- The cheapest crate. It can't hold a part of grade 7 or higher, so those stay as rare as the design doc wants.
local GIVES = "Rustbox"

local function contract(name: string, feat: string, goal: number): Contract
	return { id = `{feat}{goal}`, name = name, feat = feat, goal = goal, crate = GIVES }
end

-- Starting values. Each day has one from every tier. A decent fight deals 1,400 damage and destroys two mechs.
-- Saves store the IDs, so never give one to another job.
local tiers: { { Contract } } = {
	{
		contract("Deal damage in 2 matches", "Fights", 2),
		contract("Deal 2,000 damage", "Damage", 2000),
	},
	{
		contract("Destroy 3 mechs", "Kills", 3),
		contract("Deal 5,000 damage", "Damage", 5000),
		contract("Deal damage in 4 matches", "Fights", 4),
	},
	{
		contract("Win a match", "Wins", 1),
		contract("Destroy a mech by ramming", "RamKills", 1),
		contract("Destroy 6 mechs", "Kills", 6),
	},
}

Contracts.tiers = tiers

-- The contracts of a day, easiest first. No two of them count the same thing.
function Contracts.on(day: number): { Contract }
	local picked: { Contract } = {}
	local turn = day
	for _, tier in tiers do
		local free: { Contract } = {}
		for _, item in tier do
			local isNew = true
			for _, other in picked do
				isNew = isNew and other.feat ~= item.feat
			end
			if isNew then
				table.insert(free, item)
			end
		end
		table.insert(picked, free[turn % #free + 1])
		-- The next tier changes more slowly, so the same three don't come back for a long time.
		turn //= #tier
	end
	return picked
end

-- How far the player is with a contract on `day`. Progress from another day is gone.
function Contracts.progress(daily: Daily, day: number, item: Contract): number
	return if daily.day == day then math.min(daily.progress[item.id] or 0, item.goal) else 0
end

-- Adds one match to the contracts of `day`. Returns the contracts it finished, which each give their crate once.
function Contracts.count(daily: Daily, day: number, match: Achievements.Match): { Contract }
	if daily.day ~= day then
		daily.day = day
		daily.progress = {}
	end
	local did: { [string]: number } = {}
	Achievements.count(did, match)
	local finished: { Contract } = {}
	for _, item in Contracts.on(day) do
		local before = Contracts.progress(daily, day, item)
		local now = math.min(before + (did[item.feat] or 0), item.goal)
		daily.progress[item.id] = now
		if before < item.goal and now == item.goal then
			table.insert(finished, item)
		end
	end
	return finished
end

-- What a contract gives, in words.
function Contracts.describe(item: Contract): string
	return Crates.list[item.crate].name
end

-- Finds a contract by ID.
function Contracts.get(id: string): Contract?
	for _, tier in tiers do
		for _, item in tier do
			if item.id == id then
				return item
			end
		end
	end
	return nil
end

return Contracts
