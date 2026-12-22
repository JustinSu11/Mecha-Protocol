--!strict
-- What a fight pays. Score decides who wins; Scrap and XP are what players take home.
local Rewards = {}

-- `targetPower` is the full Power of each mech the player destroyed.
export type Fight = { power: number, damage: number, targetPower: { number }, won: boolean }
export type Payout = { scrap: number, xp: number }

local LOWEST, HIGHEST = 0.25, 2
local SCORE_PER_KILL = 500
-- Starting values. Both pay a base for fighting, a share of the score and a bonus for winning. A decent fight, with
-- 1,400 damage and two equal kills, scores 2,400. That pays 1,600 Scrap and 200 XP, or 2,300 and 300 with a win.
local SCRAP = { base = 400, perScore = 1 / 2, win = 700 }
local XP = { base = 50, perScore = 1 / 16, win = 100 }

-- Destroying a stronger mech pays more and a weaker one pays less.
function Rewards.multiplier(attackerPower: number, targetPower: number): number
	return math.clamp(targetPower / attackerPower, LOWEST, HIGHEST)
end

-- Power never changes the score, so it can't decide a match.
function Rewards.score(fight: Fight): number
	return math.floor(fight.damage) + #fight.targetPower * SCORE_PER_KILL
end

-- Normal match rewards. The Scrap a player still holds is added on top by the caller.
-- A player who dealt no damage gets nothing, so standing still never pays.
function Rewards.payout(fight: Fight): Payout
	if fight.damage <= 0 then
		return { scrap = 0, xp = 0 }
	end
	-- The score, but with each kill worth more or less for the target's Power.
	local earned = math.floor(fight.damage)
	for _, target in fight.targetPower do
		earned += SCORE_PER_KILL * Rewards.multiplier(fight.power, target)
	end
	local function pay(rate: typeof(SCRAP)): number
		return math.floor(rate.base + earned * rate.perScore + (if fight.won then rate.win else 0))
	end
	return { scrap = pay(SCRAP), xp = pay(XP) }
end

-- What is left to pay of `total` for someone who got `paid` of it before. Never less than nothing.
function Rewards.rest(total: Payout, paid: Payout): Payout
	return { scrap = math.max(total.scrap - paid.scrap, 0), xp = math.max(total.xp - paid.xp, 0) }
end

return Rewards
