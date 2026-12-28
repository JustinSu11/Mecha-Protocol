--!strict
local Rewards = require("../src/shared/Rewards")

-- The table in the design doc.
assert(Rewards.multiplier(4000, 1000) == 0.25)
assert(Rewards.multiplier(4000, 2000) == 0.5)
assert(Rewards.multiplier(2000, 2000) == 1)
assert(Rewards.multiplier(2000, 4000) == 2)
assert(Rewards.multiplier(10000, 500) == 0.25 and Rewards.multiplier(500, 10000) == 2, "The limits have to hold")

-- `minutes` is how long they lived.
local function fight(
	power: number,
	targets: { number },
	damage: number,
	minutes: number,
	more: { support: number?, won: boolean? }?
): Rewards.Fight
	return {
		power = power,
		damage = damage,
		support = if more then more.support or 0 else 0,
		survived = minutes * 60,
		targetPower = targets,
		won = more ~= nil and more.won == true,
	}
end
local function pays(done: Rewards.Fight, scrap: number, xp: number)
	local payout = Rewards.payout(done)
	assert(payout.scrap == scrap and payout.xp == xp, `Paid {payout.scrap} Scrap and {payout.xp} XP`)
end

-- The examples in the design doc: 200 Scrap a minute, 1 for 5 damage or health given, 250 a kill and 700 for the win.
pays(fight(2000, {}, 5, 0.5), 101, 12)
pays(fight(2000, { 2000, 2000 }, 1500, 4), 1600, 200)
pays(fight(2000, { 2000, 2000 }, 1500, 4, { won = true }), 2300, 287)
pays(fight(2000, {}, 300, 5, { support = 3000 }), 1660, 207)
-- Repairing squadmates pays without any damage, as much as damage does.
pays(fight(2000, {}, 0, 1, { support = 500 }), 300, 37)
pays(fight(2000, {}, 500, 1), 300, 37)
-- Who you destroy changes the pay, but not the score.
pays(fight(4000, { 1000 }, 800, 2), 622, 77)
pays(fight(1000, { 4000 }, 800, 2), 1060, 132)
assert(
	Rewards.score(fight(4000, { 1000 }, 800, 2)) == Rewards.score(fight(1000, { 4000 }, 800, 2)),
	"Power changed the score"
)
-- Neither do repairs and time: only damage and kills decide who wins.
assert(Rewards.score(fight(2000, { 2000 }, 800, 5, { support = 900 })) == 1300)
-- Standing still never pays, not even for the winner.
pays(fight(2000, {}, 0, 6, { won = true }), 0, 0)
-- Living on without fighting counts for 30 seconds.
assert(Rewards.lived(12) == 12 and Rewards.lived(30) == 30 and Rewards.lived(200) == 30)
print("ok: the Power multiplier, its limits, score and payouts")
