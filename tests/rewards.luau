--!strict
local Rewards = require("../src/shared/Rewards")

-- The table in the design doc.
assert(Rewards.multiplier(4000, 1000) == 0.25)
assert(Rewards.multiplier(4000, 2000) == 0.5)
assert(Rewards.multiplier(2000, 2000) == 1)
assert(Rewards.multiplier(2000, 4000) == 2)
assert(Rewards.multiplier(10000, 500) == 0.25 and Rewards.multiplier(500, 10000) == 2, "The limits have to hold")

local function fight(power: number, targets: { number }, damage: number?, won: boolean?): Rewards.Fight
	return { power = power, damage = damage or 1400, targetPower = targets, won = won == true }
end
local function pays(done: Rewards.Fight, scrap: number, xp: number)
	local payout = Rewards.payout(done)
	assert(payout.scrap == scrap and payout.xp == xp, `Paid {payout.scrap} Scrap and {payout.xp} XP`)
end

-- The examples in the design doc.
pays(fight(2000, {}, 1), 400, 50)
pays(fight(2000, { 2000, 2000 }), 1600, 200)
pays(fight(2000, { 2000, 2000 }, 1400, true), 2300, 300)
-- Who you destroy changes the pay, but not the score.
pays(fight(4000, { 1000 }, 800), 862, 107)
pays(fight(1000, { 4000 }, 800), 1300, 162)
assert(Rewards.score(fight(4000, { 1000 })) == Rewards.score(fight(1000, { 4000 })), "Power changed the score")
-- Standing still never pays, not even for the winner.
pays(fight(2000, {}, 0, true), 0, 0)
print("ok: the Power multiplier, its limits, score and payouts")
