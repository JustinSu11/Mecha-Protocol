--!strict
-- The loading screen between the hangar and the arena, and between their servers: when it shows, its words and who
-- stands on its list. No Roblox objects, so Lune can test it.
local Loading = {}

-- It never stays longer than this, in seconds, whatever goes wrong: for a launch, and for a move to another server
-- from the moment it starts until the screen has gone. Nobody may be stuck behind it.
Loading.MOST = 15
Loading.MOVE_MOST = 90
-- The name of the copy of the screen that travels along with a move. Arrival looks for the same one.
Loading.SCREEN = "MoveScreen"
-- The big words on the way back.
Loading.HOME = "Back to the hangar"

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

-- Each one is true in this game, as docs/DESIGN.md says.
Loading.TIPS = table.freeze({
	"A mech explodes when 25% of its Power is left. Shoot off its strongest parts first.",
	"Shoot off the block that holds a gun or a leg, and that part drops off with it.",
	"Destroy a mech and yours is fully repaired. Lost parts come back too.",
	"You earn Scrap for time survived, damage dealt and squadmates repaired.",
	"Every weapon is good at one range or one job. Close in on long guns.",
	"In the last two minutes the arena closes in. Outside it nothing repairs your mech.",
	"The lifts stay raised, so you can see where other squads came up.",
})

-- `roll` goes from 0 up to but not including 1.
function Loading.tip(roll: number): string
	return Loading.TIPS[math.clamp(math.floor(roll * #Loading.TIPS) + 1, 1, #Loading.TIPS)]
end

-- The big words, and the step that is under way. `map` is the arena's name, if the server told it.
function Loading.title(map: string?): string
	return map or "Entering the arena"
end

function Loading.steps(map: string?): { string }
	return { "Match found", `Loading {map or "the arena"}`, "Lift goes up" }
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
