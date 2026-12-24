--!strict
-- What a fight pays. Score decides who wins; Scrap and XP are what players take home.
local Rewards = {}

-- `targetPower` is the full Power of each mech the player destroyed. `support` is the health they gave to squadmates,
-- and `survived` the seconds they lived that count, see `Rewards.lived`.
export type Fight = {
	power: number,
	damage: number,
	support: number,
	survived: number,
	targetPower: { number },
	won: boolean,
}
export type Payout = { scrap: number, xp: number }

local LOWEST, HIGHEST = 0.25, 2
local SCORE_PER_KILL = 500
-- Starting values, from the pay table in the design. Damage and support pay the same. A decent fight of 4 minutes, with
-- 1,500 damage and two equal kills, pays 1,600 Scrap and 200 XP, and 2,300 and 287 with a win.
local PER_MINUTE = 200
local PER_POINT = 1 / 5
local PER_KILL = 250
local FOR_WINNING = 700
local XP_PER_SCRAP = 1 / 8
-- After this many seconds without fighting, living on doesn't count until the next hit, so hiding doesn't pay.
local IDLE_AFTER = 30

-- Destroying a stronger mech pays more and a weaker one pays less.
function Rewards.multiplier(attackerPower: number, targetPower: number): number
	return math.clamp(targetPower / attackerPower, LOWEST, HIGHEST)
end

-- Power never changes the score, so it can't decide a match.
function Rewards.score(fight: Fight): number
	return math.floor(fight.damage) + #fight.targetPower * SCORE_PER_KILL
end

-- How much of `seconds` between two moments of fighting counts as survived.
function Rewards.lived(seconds: number): number
	return math.clamp(seconds, 0, IDLE_AFTER)
end

-- What a match pays, also to someone who drops out: then it is what they earned until then, without a win. Whoever
-- did nothing for the fight gets nothing, so only standing there never pays.
function Rewards.payout(fight: Fight): Payout
	if fight.damage <= 0 and fight.support <= 0 then
		return { scrap = 0, xp = 0 }
	end
	local scrap = fight.survived / 60 * PER_MINUTE + (fight.damage + fight.support) * PER_POINT
	for _, target in fight.targetPower do
		scrap += PER_KILL * Rewards.multiplier(fight.power, target)
	end
	if fight.won then
		scrap += FOR_WINNING
	end
	return { scrap = math.floor(scrap), xp = math.floor(scrap * XP_PER_SCRAP) }
end

-- What is left to pay of `total` for someone who got `paid` of it before. Never less than nothing.
function Rewards.rest(total: Payout, paid: Payout): Payout
	return { scrap = math.max(total.scrap - paid.scrap, 0), xp = math.max(total.xp - paid.xp, 0) }
end

return Rewards
