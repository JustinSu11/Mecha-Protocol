--!strict
-- Repairs during a match, without any Roblox objects. Health comes back bit by bit and Scrap goes at the same pace.
local Damage = require("./Damage")
local Parts = require("./Parts")

local Repair = {}

-- Starting values: 40 health a second, and 40 Scrap for every 100 health. Parts that broke off cost double.
local HEALTH_PER_SECOND = 40
local SCRAP_PER_HEALTH = 0.4
local BROKEN_COST = 2
local TINY = 1e-6

local function full(state: Damage.State, index: number): number
	return Parts.list[state.build[index].id].health
end

-- How much of its health a mech has left, from 0 to 1. Parts that broke off count as 0.
function Repair.condition(state: Damage.State): number
	local left, whole = 0, 0
	for index in state.build do
		whole += full(state, index)
		left += if state.attached[index] then state.health[index] else 0
	end
	return left / whole
end

-- Damaged parts first, then broken-off ones that can join the mech again. Nothing if the mech is whole.
function Repair.next(state: Damage.State): number?
	for index in state.build do
		if state.attached[index] and state.health[index] < full(state, index) then
			return index
		end
	end
	for index, placed in state.build do
		local parent = placed.parent
		if state.attached[index] then
			-- The part that held this one may be the one that broke.
			if parent and not state.attached[parent] then
				return parent
			end
		elseif parent and state.attached[parent] then
			return index
		end
	end
	return nil
end

-- Repairs for `seconds` with at most `scrap`. Returns the Scrap spent and the parts that joined the mech again.
function Repair.step(state: Damage.State, seconds: number, scrap: number): (number, { number })
	local joined: { number } = {}
	local spent = 0
	if Damage.powerLeft(state) <= Damage.EXPLODES_AT then
		return spent, joined
	end
	local left = HEALTH_PER_SECOND * seconds
	while left > TINY do
		local index = Repair.next(state)
		if not index then
			break
		end
		local price = SCRAP_PER_HEALTH * (if state.attached[index] then 1 else BROKEN_COST)
		local affordable = (scrap - spent) / price
		if affordable < TINY then
			break
		end
		local amount = math.min(left, affordable, full(state, index) - state.health[index])
		state.health[index] += amount
		spent += amount * price
		left -= amount
		if state.health[index] >= full(state, index) - TINY then
			state.health[index] = full(state, index)
			if not state.attached[index] then
				state.attached[index] = true
				table.insert(joined, index)
			end
		end
	end
	return math.min(spent, scrap), joined
end

-- Gives back `health` for free, as a squadmate's repair beam does. Returns the parts that joined the mech again, and
-- whether there was anything to give.
function Repair.mend(state: Damage.State, health: number): ({ number }, boolean)
	local spent, joined = Repair.step(state, health / HEALTH_PER_SECOND, math.huge)
	return joined, spent > 0
end

-- How far the broken-off part that is next in line has been built again, from 0 to 1. Nothing while a part that is
-- still on the mech needs repairs first, and when nothing is missing.
function Repair.rebuilding(state: Damage.State): number?
	local index = Repair.next(state)
	return if index and not state.attached[index] then state.health[index] / full(state, index) else nil
end

return Repair
