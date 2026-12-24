--!strict
-- The admins' test of how long a player takes to move to a new server of this game and back. Justin approved its
-- limits on 2026-12-24: 9 of 10 moves into the arena within 20 seconds is fast enough, over 40 is not worth it. This
-- holds the test's state, which the device keeps across servers, and works out the result. See client/MoveTest.
local MoveStats = {}

-- There and back this many times.
MoveStats.ROUNDS = 10
MoveStats.MOST_TRIES = 5
-- The ride up to the arena, which a player takes after they arrive, in seconds.
MoveStats.LIFT = 6
local FAST, SLOWEST = 20, 40
-- A stored test older than this, in seconds, is one the player walked away from. Longer than five tries of a move take.
local STALE = 600

export type Kind = "out" | "back"
-- `asked` is the device's time in milliseconds. The rest are seconds since then, and nil until that happened: the
-- scripts started in the new server, and the save, the mech and the arena were ready.
export type Move = {
	kind: Kind,
	asked: number,
	tries: number,
	script: number?,
	save: number?,
	mech: number?,
	arena: number?,
}
export type State = { moves: { Move }, stop: boolean }
export type Times = { typical: number, nine: number, slowest: number }
export type Summary = {
	out: Times?,
	back: Times?,
	begun: number,
	arrived: number,
	again: number,
	-- Seconds until 9 of 10 are in the arena, lift ride included. Nil without enough moves.
	inArena: number?,
	verdict: string,
}

local function isTime(value: unknown): boolean
	return type(value) == "number" and value >= 0 and value < math.huge
end

local function readMove(raw: unknown, kind: Kind): Move?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local asked, tries = data.asked, data.tries
	if data.kind ~= kind or type(asked) ~= "number" or not isTime(asked) then
		return nil
	end
	if type(tries) ~= "number" or tries % 1 ~= 0 or tries < 1 or tries > MoveStats.MOST_TRIES then
		return nil
	end
	local move: Move = { kind = kind, asked = asked, tries = tries }
	for _, key in { "script", "save", "mech", "arena" } do
		if data[key] ~= nil and not isTime(data[key]) then
			return nil
		end
	end
	move.script = data.script :: number?
	move.save = data.save :: number?
	move.mech = data.mech :: number?
	move.arena = data.arena :: number?
	return move
end

-- Returns the stored state, or nothing if it has the wrong shape.
function MoveStats.read(raw: unknown): State?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local moves, stop = data.moves, data.stop
	if type(moves) ~= "table" or type(stop) ~= "boolean" then
		return nil
	end
	local list = moves :: { unknown }
	if #list > 2 * MoveStats.ROUNDS then
		return nil
	end
	local state: State = { moves = {}, stop = stop }
	for index, entry in list do
		local move = readMove(entry, if index % 2 == 1 then "out" else "back")
		if not move then
			return nil
		end
		table.insert(state.moves, move)
	end
	return state
end

-- The next move to make, or nothing when the test is over. A stop still brings the player back first.
function MoveStats.next(state: State): Kind?
	local made = #state.moves
	if made % 2 == 1 then
		return "back"
	elseif state.stop or made >= 2 * MoveStats.ROUNDS then
		return nil
	end
	return "out"
end

-- Records that the scripts started in a new server at `now`, in milliseconds. False if no move was waiting for that.
function MoveStats.arrive(state: State, now: number): boolean
	local move = state.moves[#state.moves]
	if not move or move.script then
		return false
	end
	local took = (now - move.asked) / 1000
	if took < 0 or took > STALE then
		return false
	end
	move.script = took
	return true
end

-- How long a move took until everything was there, or nothing if it never arrived.
function MoveStats.time(move: Move): number?
	local took = move.script
	if not took then
		return nil
	end
	return math.max(took, move.save or 0, move.mech or 0, move.arena or 0)
end

local function times(list: { number }): Times?
	local count = #list
	if count == 0 then
		return nil
	end
	table.sort(list)
	return {
		typical = (list[(count + 1) // 2] + list[count // 2 + 1]) / 2,
		-- The nearest rank: the time that this many of ten moves stayed within.
		nine = list[math.ceil(count * 9 / 10)],
		slowest = list[count],
	}
end

function MoveStats.summary(state: State): Summary
	local out: { number }, back: { number } = {}, {}
	local arrived, again = 0, 0
	for _, move in state.moves do
		if move.tries > 1 then
			again += 1
		end
		local took = MoveStats.time(move)
		if took then
			arrived += 1
			table.insert(if move.kind == "out" then out else back, took)
		end
	end
	local count = #out
	local there = times(out)
	local inArena = if there and count >= MoveStats.ROUNDS then there.nine + MoveStats.LIFT else nil
	local verdict = if not inArena
		then `Not enough moves for a verdict ({count} of {MoveStats.ROUNDS})`
		elseif inArena <= FAST then "Fast enough"
		elseif inArena <= SLOWEST then "Slower than hoped, still worth it"
		else "Too slow"
	return {
		out = there,
		back = times(back),
		begun = #state.moves,
		arrived = arrived,
		again = again,
		inArena = inArena,
		verdict = verdict,
	}
end

return MoveStats
