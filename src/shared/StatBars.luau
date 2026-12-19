--!strict
-- A part's main numbers as bars, for the shop. Each bar is measured against the best part in the game for that
-- number, so a longer bar is always a better part.
local Parts = require("./Parts")

local StatBars = {}

-- `share` goes from 0 to 1.
export type Bar = { name: string, value: number, share: number }

local function damage(part: Parts.Part): number?
	local gun = part.gun
	-- A repair beam deals none.
	return if gun and not gun.mend then gun.damage * (gun.pellets or 1) else nil
end
local function range(part: Parts.Part): number?
	return part.gun and part.gun.range
end

-- In the order the shop shows them. A part only gets the bars it has a number for.
local STATS: { { name: string, read: (Parts.Part) -> number? } } = {
	{
		name = "Power",
		read = function(part)
			return part.power
		end,
	},
	{
		name = "Health",
		read = function(part)
			return part.health
		end,
	},
	{ name = "Damage", read = damage },
	{ name = "Range", read = range },
	{
		name = "Speed",
		read = function(part)
			return part.speed
		end,
	},
	{
		name = "Carries",
		read = function(part)
			return part.carry
		end,
	},
	{
		name = "Shield",
		read = function(part)
			return part.shield
		end,
	},
	{
		name = "Thrust",
		read = function(part)
			return part.thrust
		end,
	},
}

local best: { [string]: number } = {}
for _, part in Parts.list do
	for _, stat in STATS do
		best[stat.name] = math.max(best[stat.name] or 0, stat.read(part) or 0)
	end
end

-- The most bars any part can have, so a screen can make them once.
StatBars.MOST = #STATS

function StatBars.of(id: string): { Bar }
	local part = Parts.list[id]
	local bars: { Bar } = {}
	for _, stat in STATS do
		local value = part and stat.read(part)
		if value and value > 0 then
			table.insert(bars, { name = stat.name, value = value, share = value / best[stat.name] })
		end
	end
	return bars
end

return StatBars
