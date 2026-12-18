--!strict
-- What a fight pays. Score decides who wins; Scrap and XP are what players take home.
local Rewards = {}

-- `targetPower` is the full Power of each mech the player destroyed.
export type Fight = { power: number, damage: number, targetPower: { number }, squadsBeaten: number, won: boolean }
export type Payout = { scrap: number, xp: number }

local LOWEST, HIGHEST = 0.25, 2
local SCORE_PER_KILL = 500
-- Starting values. A usual fight, with 800 damage, one equal kill and 10 squads beaten, pays 800 Scrap and 200 XP.
-- What anyone who dealt damage gets.
local BASE_SCRAP = 400
local SCRAP_PER_DAMAGE = 0.2
local SCRAP_PER_KILL = 160
local SCRAP_PER_SQUAD = 8
local WIN_SCRAP = 200
-- XP only counts what was earned on top of the base.
local XP_PER_SCRAP = 0.5

-- Destroying a stronger mech pays more and a weaker one pays less.
function Rewards.multiplier(attackerPower: number, targetPower: number): number
	return math.clamp(targetPower / attackerPower, LOWEST, HIGHEST)
end

-- Power never changes the score, so it can't decide a match.
function Rewards.score(fight: Fight): number
	return math.floor(fight.damage) + #fight.targetPower * SCORE_PER_KILL
end

-- Normal match rewards. Looted Scrap is added on top by the caller.
-- A player who dealt no damage gets nothing, so standing still never pays.
function Rewards.payout(fight: Fight): Payout
	if fight.damage <= 0 then
		return { scrap = 0, xp = 0 }
	end
	local scrap = fight.damage * SCRAP_PER_DAMAGE + fight.squadsBeaten * SCRAP_PER_SQUAD
	for _, target in fight.targetPower do
		scrap += SCRAP_PER_KILL * Rewards.multiplier(fight.power, target)
	end
	if fight.won then
		scrap += WIN_SCRAP
	end
	local whole = math.floor(scrap + 0.5)
	return { scrap = BASE_SCRAP + whole, xp = math.floor(whole * XP_PER_SCRAP + 0.5) }
end

return Rewards
