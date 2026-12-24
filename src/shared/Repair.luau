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
-- Seconds the line saying why a repair stopped stays on the screen.
local SAYS_FOR = 2.5

export type Stop = "Moving" | "Hit" | "NoScrap" | "Whole"

local STOPS: { [string]: string } = {
	Moving = "Stand still to repair",
	Hit = "Hit! Repair stopped",
	NoScrap = "Out of Scrap",
	Whole = "Fully repaired",
}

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

-- Repairs for `seconds` with at most `scrap`. Returns the Scrap spent, the parts that joined the mech again and the
-- health given back.
function Repair.step(state: Damage.State, seconds: number, scrap: number): (number, { number }, number)
	local joined: { number } = {}
	local spent, restored = 0, 0
	if Damage.powerLeft(state) <= Damage.EXPLODES_AT then
		return spent, joined, restored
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
		restored += amount
		left -= amount
		if state.health[index] >= full(state, index) - TINY then
			state.health[index] = full(state, index)
			if not state.attached[index] then
				state.attached[index] = true
				table.insert(joined, index)
			end
		end
	end
	return math.min(spent, scrap), joined, restored
end

-- Why a repair stopped by itself. `condition` is how much of its health the mech has, from 0 to 1. Being hit comes
-- first, because a hit can also shove a mech that stood still.
function Repair.whyStopped(isMoving: boolean, wasHit: boolean, condition: number): Stop
	if wasHit then
		return "Hit"
	elseif isMoving then
		return "Moving"
	end
	return if condition >= 1 then "Whole" else "NoScrap"
end

-- What a pilot reads about their own repair, and whether it is good news. `stopped` is why the last one stopped by
-- itself and `age` the seconds since then. Nothing when there is nothing to say.
function Repair.says(isRepairing: boolean, stopped: unknown, age: number): (string?, boolean)
	if isRepairing then
		return "Repairing, stay still", true
	end
	local text = if type(stopped) == "string" and age < SAYS_FOR then STOPS[stopped] else nil
	return text, stopped == "Whole"
end

-- Whether a repair can't start for lack of Scrap. Only a match costs looted Scrap: elsewhere repairs are free.
function Repair.isOutOfScrap(isInMatch: boolean, scrap: number): boolean
	return isInMatch and scrap < 1
end

-- Gives back `health` for free, as a squadmate's repair beam does. Returns the parts that joined the mech again,
-- whether there was anything to give, and how much health that was.
function Repair.mend(state: Damage.State, health: number): ({ number }, boolean, number)
	local spent, joined, restored = Repair.step(state, health / HEALTH_PER_SECOND, math.huge)
	return joined, spent > 0, restored
end

-- How far the broken-off part that is next in line has been built again, from 0 to 1. Nothing while a part that is
-- still on the mech needs repairs first, and when nothing is missing.
function Repair.rebuilding(state: Damage.State): number?
	local index = Repair.next(state)
	return if index and not state.attached[index] then state.health[index] / full(state, index) else nil
end

return Repair
