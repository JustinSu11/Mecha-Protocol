--!strict
-- Pure rules for which map comes next: every map once in each round, and never the same one twice in a row.
local MapRotation = {}

-- Returns a whole number from 1 to `count`.
export type Roll = (count: number) -> number
export type State = {
	-- The ids still to come in this round, the next one first.
	queue: { string },
	-- The ids there were at the last draw, to tell which ones are new.
	known: { [string]: boolean },
	last: string?,
	roll: Roll,
}

local function setOf(ids: { string }): { [string]: boolean }
	local set: { [string]: boolean } = {}
	for _, id in ids do
		set[id] = true
	end
	return set
end

local function shuffled(ids: { string }, roll: Roll): { string }
	local order: { string } = {}
	for _, id in ids do
		table.insert(order, roll(#order + 1), id)
	end
	return order
end

-- The rest of the round with today's ids, the next map first, and which of them have no random place in it yet. It
-- changes nothing and rolls nothing, so that `peek` and `next` agree.
local function lineUp(state: State, ids: { string }): ({ string }, { string })
	assert(#ids > 0, "MapRotation: there is no map to play")
	local present = setOf(ids)
	local line: { string } = {}
	for _, id in state.queue do
		if present[id] then
			table.insert(line, id)
		end
	end
	local unplaced: { string } = {}
	for _, id in ids do
		if not state.known[id] then
			table.insert(line, id)
			table.insert(unplaced, id)
		end
	end
	-- Every map that was still to come is gone, so a new round starts.
	if #line == 0 then
		line, unplaced = table.clone(ids), table.clone(ids)
	end
	if #ids > 1 and line[1] == state.last then
		if #line == 1 then
			for _, id in ids do
				if id ~= state.last then
					table.insert(line, id)
					table.insert(unplaced, id)
				end
			end
		end
		table.insert(line, table.remove(line, 1) :: string)
	end
	return line, unplaced
end

-- Gives the new maps of `unplaced` a random place in `line`, from `from` on.
local function place(state: State, line: { string }, unplaced: { string }, from: number)
	for _, id in unplaced do
		local at = table.find(line, id)
		if at and at >= from then
			table.remove(line, at)
			table.insert(line, from - 1 + state.roll(#line - from + 2), id)
		end
	end
end

-- `first`, if it is one of `ids`, is the map `next` returns first. Without it, that one is random.
function MapRotation.new(ids: { string }, roll: Roll, first: string?): State
	assert(#ids > 0, "MapRotation: there is no map to play")
	local queue = shuffled(ids, roll)
	local at = if first then table.find(queue, first) else nil
	if at then
		table.insert(queue, 1, table.remove(queue, at) :: string)
	end
	return { queue = queue, known = setOf(ids), last = nil, roll = roll }
end

function MapRotation.peek(state: State, ids: { string }): string
	local line = lineUp(state, ids)
	return line[1]
end

function MapRotation.next(state: State, ids: { string }): string
	local line, unplaced = lineUp(state, ids)
	local map = table.remove(line, 1) :: string
	place(state, line, unplaced, 1)
	-- The next round is drawn as soon as this one ends, so that `peek` knows what comes.
	if #line == 0 then
		line = shuffled(ids, state.roll)
		if #line > 1 and line[1] == map then
			table.insert(line, table.remove(line, 1) :: string)
		end
	end
	state.queue, state.known, state.last = line, setOf(ids), map
	return map
end

-- Like `next`, for when not every map can be played yet. A next map that isn't ready stays next, and the first ready
-- one of the round takes its turn, or else a ready one that had its turn, but never the last one. Nothing when there
-- is no such map, so the last one stays.
function MapRotation.take(state: State, ids: { string }, isReady: (id: string) -> boolean): string?
	local line, unplaced = lineUp(state, ids)
	if isReady(line[1]) then
		return MapRotation.next(state, ids)
	end
	place(state, line, unplaced, 2)
	local pick: string? = nil
	for at = 2, #line do
		if line[at] ~= state.last and isReady(line[at]) then
			pick = table.remove(line, at)
			break
		end
	end
	if not pick then
		local played: { string } = {}
		for _, id in ids do
			if id ~= state.last and not table.find(line, id) and isReady(id) then
				table.insert(played, id)
			end
		end
		if #played > 0 then
			pick = played[state.roll(#played)]
		end
	end
	state.queue, state.known = line, setOf(ids)
	if pick then
		state.last = pick
	end
	return pick
end

return MapRotation
