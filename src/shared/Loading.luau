--!strict
-- The loading screen between the hangar and the arena, and between their servers: when it shows, its words and who
-- stands on its list. No Roblox objects, so Lune can test it.
local Loading = {}

-- It never stays longer than this, in seconds, whatever goes wrong: for a launch, and for a move to another server
-- from the moment it starts until the screen has gone. Nobody may be stuck behind it.
Loading.MOST = 15
Loading.MOVE_MOST = 90
-- How long after the game has loaded the mark of the first fight may keep a new player, in seconds.
Loading.MARK_MOST = 3
-- The name of the copy of the screen that travels along with a move. src/first/Join looks for it.
Loading.SCREEN = "MoveScreen"
-- The big words on the way back.
Loading.HOME = "Back to the hangar"
-- How long the screen takes to fade out, in seconds, as other screens fade.
Loading.FADE = 0.3

-- Where the screen takes the player.
export type Way = "Match" | "Hangar"

-- What the screen looks at. `lift` is the state of the player's own lift, see `lift`. `moving` and `arriving` are the
-- player's attributes, `isLoaded` whether their save has arrived, and `isReady` whether the hangar can be seen.
export type Facts = {
	isInMatch: boolean,
	lift: unknown,
	moving: unknown,
	arriving: boolean,
	isLoaded: boolean,
	isReady: boolean,
}

-- Kept between calls: when the screen came up, and whether it has used up its time.
export type State = {
	since: number?,
	isSpent: boolean,
	isMove: boolean,
	moving: Way?,
	-- What a player who just moved here waits for, how long that move had taken then, and since when they have waited.
	arrived: Way?,
	age: number,
	waits: number?,
}

-- `arrived` and `age` are for someone who just came from another server, `age` in seconds since the move began.
function Loading.new(arrived: Way?, age: number?): State
	return {
		since = nil,
		isSpent = false,
		isMove = arrived ~= nil,
		moving = nil,
		arrived = arrived,
		age = math.clamp(age or 0, 0, Loading.MOVE_MOST),
		waits = nil,
	}
end

local function way(value: unknown): Way?
	return if value == "Match" then "Match" elseif value == "Hangar" then "Hangar" else nil
end

-- What a player who just joined waits for, from their teleport data and the screen that came with them. The data alone
-- only tells of a match: a ride in the elevator has data too, and nothing of ours comes along with it.
function Loading.arrived(data: unknown, screen: unknown): Way?
	if type(data) == "table" and type((data :: { [unknown]: unknown }).match) == "string" then
		return "Match"
	end
	return way(screen)
end

-- The lift that counts for this player: their own, when they join a running match late, else the yard's.
function Loading.lift(own: unknown, yard: unknown): unknown
	return if type(own) == "string" and own ~= "" then own else yard
end

-- Where the screen takes the player at `now`, in seconds, or nothing while it stays away. It is wanted while they are
-- about to move, while they arrive for a match, and while their lift loads. A screen that ran out of time only comes
-- back after it stopped being wanted, or for a new move.
function Loading.shows(state: State, facts: Facts, now: number): Way?
	local moving = way(facts.moving)
	if moving and not state.moving then
		state.since, state.isSpent, state.isMove = now, false, true
	end
	state.moving = moving
	if state.arrived then
		local waits = state.waits or now
		state.waits = waits
		-- The server marks an arrival from the start, so a save without that mark means they don't go into a match.
		local isOver = if state.arrived == "Match"
			then moving ~= nil or facts.arriving or facts.isLoaded
			else facts.isReady or now - waits >= Loading.MOST
		if isOver then
			state.arrived = nil
		end
	end
	local isLoading = facts.isInMatch and facts.lift == "Loading"
	local wanted: Way? = moving or (if facts.arriving or isLoading then "Match" else state.arrived)
	if not wanted then
		state.since, state.isSpent, state.isMove, state.age = nil, false, false, 0
		return nil
	end
	state.isMove = state.isMove or facts.arriving
	local since = state.since or now - state.age
	state.since = since
	local most = if state.isMove then Loading.MOVE_MOST else Loading.MOST
	state.isSpent = state.isSpent or now - since >= most
	return if state.isSpent then nil else wanted
end

-- The big words, and the step that is under way. `map` is the arena's name, if the server told it.
function Loading.title(map: string?): string
	return map or "Entering the arena"
end

function Loading.steps(map: string?): { string }
	return { "Match found", `Loading {map or "the arena"}`, "Lift goes up" }
end

-- The steps of joining the game.
Loading.JOIN = table.freeze({ "Connected", "Loading the hangar", "Your mech is ready" })

-- Which of those steps is under way, or nothing once the player can see the hangar and the screen goes. `isReady` is
-- whether their save and their pilot are there, `loadedFor` how many seconds ago the game had loaded, if it has, and
-- `took` how long they have been joining. A save or a pilot that never comes keeps nobody behind the screen.
function Loading.joining(loadedFor: number?, isReady: boolean, took: number): number?
	if took >= Loading.MOVE_MOST or (loadedFor and (isReady or loadedFor >= Loading.MOST)) then
		return nil
	end
	return if loadedFor then 3 else 2
end

-- Whether that screen stays a little longer for the mark on the red mech of a new player's first fight, so that it is there
-- when the player first sees the yard. `loadedFor` is the same as above. Pictures that never come keep nobody for long.
function Loading.waitsForMark(isFirstFight: boolean, isThere: boolean, loadedFor: number?): boolean
	return isFirstFight and not isThere and (loadedFor == nil or loadedFor < Loading.MARK_MOST)
end

-- How see-through the bar of step `at` is while step `now` is under way: solid when done, faint when still to come.
function Loading.bar(at: number, now: number): number
	return if at < now then 0 elseif at == now then 0.45 else 0.72
end

-- How many of `count` names fit in `room`, each `tall`.
function Loading.fits(room: number, tall: number, count: number): number
	return math.clamp(math.floor(room / tall), 0, count)
end

local function count(many: number, word: string): string
	return `{many} {word}{if many == 1 then "" else "s"}`
end

-- The last line of the list: the pilots it had no room for, and the bots. Nothing if there are neither.
function Loading.rest(hidden: number, bots: number): string?
	local parts: { string } = {}
	if hidden > 0 then
		table.insert(parts, count(hidden, "more pilot"))
	end
	if bots > 0 then
		table.insert(parts, count(bots, "bot"))
	end
	return if #parts > 0 then `and {table.concat(parts, " and ")}` else nil
end

return Loading
