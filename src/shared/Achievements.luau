--!strict
-- Feats that players work toward over many matches, and the one thing each gives. Nothing about them is random.
local Crates = require("./Crates")
local Parts = require("./Parts")

local Achievements = {}

-- How a mech dealt the last hit. Blades count apart from other rams.
export type Means = "Shot" | "Ram" | "Blade" | "Punch"
export type Kill = { targetPower: number, means: Means }
-- `isCounted` is whether the match counted before, when the player's mech was destroyed. Then only the win is new.
export type Match = { power: number, damage: number, kills: { Kill }, won: boolean, isCounted: boolean? }
-- `feat` is what is counted. `part` and `crate` hold IDs, and each achievement has one of them.
export type Achievement = { id: string, name: string, feat: string, goal: number, part: string?, crate: string? }
-- The part of a save that achievements change. `feats` counts everything so far, and `achieved` has what was given.
export type Progress = {
	feats: { [string]: number },
	achieved: { [string]: number },
	owned: { [string]: number },
	crates: { [string]: number },
}

-- A mech with this many times your Power is a giant.
local GIANT = 2

-- What each feat counts, in words.
local feats: { [string]: string } = {
	Kills = "mechs destroyed",
	ShotKills = "mechs destroyed with guns",
	RamKills = "mechs destroyed by ramming",
	BladeKills = "mechs destroyed with blades",
	PunchKills = "mechs destroyed with fists",
	GiantKills = `mechs with {GIANT} times your Power destroyed`,
	Wins = "matches won",
	Fights = "matches with damage dealt",
	Damage = "damage dealt",
}

Achievements.FEATS = feats

-- Starting values. Saves store the IDs, so never change one. New ones also count what players did before.
local list: { Achievement } = {
	{ id = "FirstKill", name = "First Blood", feat = "Kills", goal = 1, part = "SalvageBlade" },
	{ id = "Kills100", name = "Yard Boss", feat = "Kills", goal = 100, part = "MilitaryMachineGun" },
	{ id = "Kills1000", name = "Reaper of the Yard", feat = "Kills", goal = 1000, crate = "Doomsday" },
	{ id = "ShotKills100", name = "Sharpshooter", feat = "ShotKills", goal = 100, part = "MilitaryCannon" },
	{ id = "RamKills10", name = "Fender Bender", feat = "RamKills", goal = 10, part = "StreetRamPlate" },
	{ id = "RamKills100", name = "Battering Ram", feat = "RamKills", goal = 100, part = "MilitaryRamPlate" },
	{ id = "BladeKills100", name = "Chop Shop", feat = "BladeKills", goal = 100, part = "MilitaryBlade" },
	{ id = "PunchKills10", name = "Knuckle Sandwich", feat = "PunchKills", goal = 10, part = "StreetFist" },
	{ id = "GiantKills10", name = "Giant Slayer", feat = "GiantKills", goal = 10, part = "MilitaryThruster" },
	{ id = "Wins1", name = "Last One Standing", feat = "Wins", goal = 1, part = "StreetShield" },
	{ id = "Wins10", name = "Cell Block Champion", feat = "Wins", goal = 10, part = "MilitaryShield" },
	{ id = "Wins100", name = "King of the Junkyard", feat = "Wins", goal = 100, crate = "Doomsday" },
	{ id = "Fights100", name = "Lifer", feat = "Fights", goal = 100, part = "RiotCannon" },
	{ id = "Damage100000", name = "Wrecking Crew", feat = "Damage", goal = 100000, part = "RiotMachineGun" },
}

Achievements.list = list

local function isGiant(kill: Kill, power: number): boolean
	return kill.targetPower >= power * GIANT
end

-- Adds one match to the counts. A match without damage counts for nothing.
function Achievements.count(counts: { [string]: number }, match: Match)
	if match.damage <= 0 then
		return
	end
	local function add(feat: string, amount: number)
		counts[feat] = (counts[feat] or 0) + amount
	end
	if match.won then
		add("Wins", 1)
	end
	if match.isCounted then
		return
	end
	add("Fights", 1)
	add("Damage", math.floor(match.damage))
	for _, kill in match.kills do
		add("Kills", 1)
		add(`{kill.means}Kills`, 1)
		if isGiant(kill, match.power) then
			add("GiantKills", 1)
		end
	end
end

-- Gives every reward the player has reached and not had yet, and returns their IDs. Safe to run any number of times.
function Achievements.claim(progress: Progress): { string }
	local new: { string } = {}
	for _, item in list do
		if progress.achieved[item.id] or (progress.feats[item.feat] or 0) < item.goal then
			continue
		end
		progress.achieved[item.id] = 1
		if item.part then
			progress.owned[item.part] = (progress.owned[item.part] or 0) + 1
		elseif item.crate then
			progress.crates[item.crate] = (progress.crates[item.crate] or 0) + 1
		end
		table.insert(new, item.id)
	end
	return new
end

-- What an achievement gives, in words.
function Achievements.describe(item: Achievement): string
	if item.part then
		return Parts.list[item.part].name
	end
	return if item.crate then Crates.list[item.crate].name else ""
end

-- Finds an achievement by ID.
function Achievements.get(id: string): Achievement?
	for _, item in list do
		if item.id == id then
			return item
		end
	end
	return nil
end

return Achievements
