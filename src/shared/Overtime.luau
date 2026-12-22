--!strict
-- Overtime: a small thing to buy for Robux that pays a player's normal match Scrap a second time, for a few fights.
-- Scrap looted in the arena is never doubled, so it can't buy a win. See "Small items" in docs/DESIGN.md.
local Overtime = {}

-- How many fights one purchase lasts. Buying again adds as many.
Overtime.FIGHTS = 5
-- The extras entry of a save that holds the fights left.
Overtime.KEY = "OvertimeFights"

type Extras = { [string]: number }

function Overtime.left(extras: Extras): number
	return extras[Overtime.KEY] or 0
end

function Overtime.add(extras: Extras, purchases: number)
	extras[Overtime.KEY] = Overtime.left(extras) + purchases * Overtime.FIGHTS
end

-- Uses up one fight and returns the extra Scrap for it. `scrap` is the normal pay, before any server boost, so the two
-- add up and never multiply. A fight that paid nothing uses nothing up.
function Overtime.use(extras: Extras, scrap: number): number
	local left = Overtime.left(extras)
	if left < 1 or scrap <= 0 then
		return 0
	end
	extras[Overtime.KEY] = left - 1
	return scrap
end

return Overtime
