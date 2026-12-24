--!strict
-- Giving a mech its health back, without any Roblox objects. In a match only a kill and a squadmate's repair beam do.
local Damage = require("./Damage")
local Parts = require("./Parts")

local Repair = {}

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
	-- A broken-off part can come back once a part it was joined to is on the mech again.
	for index in state.build do
		if not state.attached[index] then
			for _, other in state.links[index] do
				if state.attached[other] then
					return index
				end
			end
		end
	end
	return nil
end

-- Gives back up to `health`, as a kill and a squadmate's repair beam do. Returns the parts that joined the mech again
-- and how much health it gave.
function Repair.mend(state: Damage.State, health: number): ({ number }, number)
	local joined: { number } = {}
	local restored = 0
	if Damage.powerLeft(state) <= Damage.EXPLODES_AT then
		return joined, restored
	end
	while health - restored > TINY do
		local index = Repair.next(state)
		if not index then
			break
		end
		local amount = math.min(health - restored, full(state, index) - state.health[index])
		state.health[index] += amount
		restored += amount
		if state.health[index] >= full(state, index) - TINY then
			state.health[index] = full(state, index)
			if not state.attached[index] then
				state.attached[index] = true
				table.insert(joined, index)
			end
		end
	end
	return joined, restored
end

-- How far the broken-off part that is next in line has been built again, from 0 to 1. Nothing while a part that is
-- still on the mech needs repairs first, and when nothing is missing.
function Repair.rebuilding(state: Damage.State): number?
	local index = Repair.next(state)
	return if index and not state.attached[index] then state.health[index] / full(state, index) else nil
end

return Repair
