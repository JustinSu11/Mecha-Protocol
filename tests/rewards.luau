--!strict
local Rewards = require("../src/shared/Rewards")

-- The table in the design doc.
assert(Rewards.multiplier(4000, 1000) == 0.25)
assert(Rewards.multiplier(4000, 2000) == 0.5)
assert(Rewards.multiplier(2000, 2000) == 1)
assert(Rewards.multiplier(2000, 4000) == 2)
assert(Rewards.multiplier(10000, 500) == 0.25 and Rewards.multiplier(500, 10000) == 2, "The limits have to hold")

local function fight(power: number, targets: { number }, damage: number?, won: boolean?): Rewards.Fight
	return { power = power, damage = damage or 800, targetPower = targets, squadsBeaten = 10, won = won == true }
end

local usual = Rewards.payout(fight(2000, { 2000 }))
assert(usual.scrap == 800 and usual.xp == 200, "A usual fight pays 800 Scrap and 200 XP")
local least = Rewards.payout({ power = 2000, damage = 1, targetPower = {}, squadsBeaten = 0, won = false })
assert(least.scrap == 400 and least.xp == 0, "Doing the bare minimum pays 400 Scrap")
local weak, strong = Rewards.payout(fight(4000, { 1000 })), Rewards.payout(fight(1000, { 4000 }))
assert(weak.scrap == 680 and strong.scrap == 960, "Who you destroy changes the pay")
assert(Rewards.payout(fight(2000, {}, 800, true)).scrap == 840)
assert(Rewards.score(fight(4000, { 1000 })) == Rewards.score(fight(1000, { 4000 })), "Power changed the score")
local idle = Rewards.payout(fight(2000, {}, 0, true))
assert(idle.scrap == 0 and idle.xp == 0, "Standing still paid out")
print("ok: the Power multiplier, its limits, score and payouts")
