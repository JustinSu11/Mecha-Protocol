--!strict
-- Account levels: how much XP each one takes and the parts it gives. Players can see every reward ahead of time.
local Parts = require("./Parts")

local Levels = {}

export type Reward = { id: string, count: number }
-- The part of a save that levels change. `level` is the last level whose reward was given.
export type Progress = { xp: number, level: number, owned: { [string]: number } }

-- Starting values. A decent fight pays about 200 XP. `Levels.matchXp` makes sure the first one is always enough.
local FIRST_COST = 200
-- How much more each level takes than the one before.
local COST_STEP = 50

-- The first reward is for level 2, a gun, so a new player's first match changes how they fight. Only ever add to the
-- end: players at the last level then get the new ones too.
local rewards: { Reward } = {
	{ id = "JunkMachineGun", count = 1 },
	{ id = "JunkWheel", count = 2 },
	{ id = "JunkWheel", count = 2 },
	{ id = "JunkBlade", count = 1 },
	{ id = "JunkMachineGun", count = 1 },
	{ id = "JunkCannon", count = 1 },
	{ id = "JunkThruster", count = 1 },
	{ id = "JunkRamPlate", count = 1 },
	{ id = "JunkSpiderLeg", count = 2 },
	{ id = "JunkRamPlate", count = 2 },
	{ id = "JunkFist", count = 1 },
	{ id = "JunkHoverPad", count = 2 },
	{ id = "JunkMachineGun", count = 1 },
	{ id = "JunkTrack", count = 2 },
	{ id = "JunkHoverStabilizer", count = 1 },
	{ id = "JunkLeg", count = 2 },
	{ id = "JunkFist", count = 1 },
	{ id = "JunkThruster", count = 2 },
	{ id = "JunkCannon", count = 1 },
	{ id = "JunkSpiderLeg", count = 2 },
	{ id = "JunkHoverPad", count = 2 },
	{ id = "JunkMachineGun", count = 1 },
	{ id = "JunkBlade", count = 2 },
	{ id = "JunkCannon", count = 2 },
	{ id = "JunkShield", count = 1 },
	{ id = "JunkReverseLeg", count = 2 },
	{ id = "JunkQuadLeg", count = 4 },
	{ id = "JunkSkateLeg", count = 2 },
	{ id = "JunkScattergun", count = 1 },
	{ id = "JunkRailgun", count = 1 },
	{ id = "JunkLauncher", count = 1 },
	{ id = "JunkMortar", count = 1 },
	{ id = "JunkFlak", count = 1 },
	{ id = "JunkSeeker", count = 1 },
	{ id = "JunkMissile", count = 1 },
	{ id = "JunkRepairBeam", count = 1 },
	{ id = "JunkBlink", count = 1 },
	{ id = "JunkEmp", count = 1 },
	{ id = "JunkDrone", count = 1 },
	{ id = "JunkArchSpiderLeg", count = 2 },
	{ id = "JunkRotor", count = 2 },
	{ id = "JunkWing", count = 2 },
}

Levels.HIGHEST = #rewards + 1

function Levels.reward(level: number): Reward?
	return rewards[level - 1]
end

-- All the XP it takes to reach a level from nothing.
function Levels.xpFor(level: number): number
	local climbed = level - 1
	return FIRST_COST * climbed + COST_STEP * climbed * (climbed - 1) / 2
end

-- The XP a match really gives someone who has `held` so far. A first match always reaches level 2, however it went.
function Levels.matchXp(held: number, earned: number): number
	return math.max(earned, FIRST_COST - held)
end

function Levels.at(xp: number): number
	local level = 1
	while level < Levels.HIGHEST and xp >= Levels.xpFor(level + 1) do
		level += 1
	end
	return level
end

-- Gives every reward the player has reached and not had yet. Safe to run any number of times.
function Levels.claim(progress: Progress)
	while progress.level < Levels.at(progress.xp) do
		progress.level += 1
		local reward = rewards[progress.level - 1]
		progress.owned[reward.id] = (progress.owned[reward.id] or 0) + reward.count
	end
end

-- A level's reward in words, such as "2 x Bald Tire".
function Levels.describe(level: number): string
	local reward = rewards[level - 1]
	if not reward then
		return ""
	end
	local name = Parts.list[reward.id].name
	return if reward.count == 1 then name else `{reward.count} x {name}`
end

return Levels
