--!strict
-- The loading screen between the hangar and the arena: when it shows, its words and who stands on its list. No Roblox
-- objects, so Lune can test it.
local Loading = {}

-- It never stays longer than this, in seconds, whatever goes wrong.
Loading.MOST = 15

-- Kept between calls: when the screen came up, and whether it has used up its time.
export type State = { since: number?, isSpent: boolean }

function Loading.new(): State
	return { since = nil, isSpent = false }
end

-- Whether the screen shows at `now`, in seconds. It is wanted while this player's mech is in the match and the lifts
-- are loading. A screen that ran out of time only comes back after it stopped being wanted.
function Loading.shows(state: State, isInMatch: boolean, liftState: unknown, now: number): boolean
	if not isInMatch or liftState ~= "Loading" then
		state.since, state.isSpent = nil, false
		return false
	end
	local since = state.since or now
	state.since = since
	state.isSpent = state.isSpent or now - since >= Loading.MOST
	return not state.isSpent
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
