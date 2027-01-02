--!strict
-- How long Scrap takes to earn, from everything a day of play gives. The design doc says that at 5 fights a day one
-- Warden Crate costs 2 to 3 days of Scrap. By 2027-01-02 new rewards had made it 1.4 days, and no price had moved.
local Contracts = require("../src/shared/Contracts")
local Crates = require("../src/shared/Crates")
local Levels = require("../src/shared/Levels")
local MatchRewards = require("../src/shared/MatchRewards")
local PartPrices = require("../src/shared/PartPrices")
local Parts = require("../src/shared/Parts")
local TimeRewards = require("../src/shared/TimeRewards")

-- A decent fight in the design's pay table, and 7 minutes for each with the time between them.
local FIGHTS, SCRAP, XP, MINUTES = 5, 1600, 200, 7
local DAYS = 30

-- What the spare parts of grade 1 to 4 in a crate sell for on average. Better ones are worth keeping.
local function spares(id: string): number
	local crate, back = Crates.list[id], 0
	for _, choice in Crates.CHOICES do
		local main, extra = Crates.chances(crate, choice)
		for times, chances in { main, extra } do
			for _, chance in chances do
				if Parts.list[chance.id].grade <= 4 then
					local count = if times == 1 then 1 else 3
					back += count * (PartPrices.sell(chance.id) or 0) * chance.percent / 100
				end
			end
		end
	end
	return back / #Crates.CHOICES
end

local function gives(reward: { scrap: number?, crate: string? }): number
	return (reward.scrap or 0) + (if reward.crate then spares(reward.crate) else 0)
end

local day = FIGHTS * SCRAP
for _, reward in MatchRewards.list do
	day += if reward.matches <= FIGHTS then gives(reward) else 0
end
for _, reward in TimeRewards.list do
	day += if reward.minutes <= FIGHTS * MINUTES then gives(reward) else 0
end
for _, contract in Contracts.on(1) do
	day += gives(contract)
end
-- 15 fights in a week give a Warden Crate.
day += spares("Warden") / 7
local levels = 0
for level = 2, Levels.at(FIGHTS * XP * DAYS) do
	levels += spares(Levels.crate(level))
end
day += levels / DAYS

local warden = assert(Crates.list.Warden.price, "Scrap doesn't buy a Warden Crate") / day
assert(warden >= 2 and warden <= 3, `At 5 fights a day a Warden Crate takes {warden} days, with {day} Scrap a day`)
print(`ok: {math.floor(day)} Scrap a day at 5 fights, and {string.format("%.1f", warden)} days for a Warden Crate`)
