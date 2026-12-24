--!strict
-- How many bots join a match, and what they are called. No Roblox objects, so Lune can test it.
local BotPlan = {}

-- The largest share of a Rookie match's squads that can be bots, while the lowest level among its players is under `below`.
-- Starting values from docs/DESIGN.md. From the last level on, bots only fill up a match that is too small to start.
local SHARES = {
	{ below = 5, share = 3 / 4 },
	{ below = 10, share = 1 / 2 },
	{ below = 15, share = 1 / 4 },
}
local EASY_MATCHES = 0
-- Roblox doesn't allow spaces in usernames, so these can never be a real account's.
local FIRST = {
	"Rusty",
	"Greasy",
	"Loud",
	"Lucky",
	"Mad",
	"Quiet",
	"Crooked",
	"Salty",
	"Grumpy",
	"Dusty",
	"Wired",
	"Sleepy",
	"Bent",
	"Hungry",
	"Scrappy",
	"Stubborn",
}
local LAST = {
	"Otter",
	"Kettle",
	"Magpie",
	"Wrench",
	"Badger",
	"Piston",
	"Goose",
	"Toaster",
	"Gasket",
	"Ferret",
	"Bucket",
	"Walrus",
	"Sprocket",
	"Pigeon",
	"Anvil",
	"Moose",
}

-- How many bot squads join `ready` human ones. A match always gets the `needed` squads, so nobody waits for players who
-- aren't there. Rookies get more: `rookieLevel` is the lowest level among them, or nothing outside of that bracket.
-- `everyone` is how many human squads are on the server, so there is always an airlock left for each of them.
function BotPlan.count(ready: number, everyone: number, rookieLevel: number?, airlocks: number, needed: number): number
	if ready <= 0 then
		return 0
	end
	local wanted = math.max(needed - ready, 0)
	for _, step in SHARES do
		if rookieLevel and rookieLevel < step.below then
			wanted = math.max(wanted, math.floor(ready * step.share / (1 - step.share) + 1e-6))
			break
		end
	end
	return math.clamp(airlocks - math.max(everyone, ready), 0, wanted)
end

-- Whether a match gets easy bots: while anyone in it has fought fewer than three matches, so the newest player decides,
-- as with the share of bots. `fought` is how many matches each player in it has dealt damage in.
function BotPlan.isEasy(fought: { number }): boolean
	for _, matches in fought do
		if matches < EASY_MATCHES then
			return true
		end
	end
	return false
end

-- The number of ready squads on the HUD: the players' and the bots that would come along, not the spare ones. While no
-- player is ready it shows the bots that have `arrived`, but never enough for a match, because bots alone can't start one.
function BotPlan.shown(ready: number, bots: number, arrived: number, needed: number): number
	return if ready == 0 then math.min(arrived, needed - 1) else ready + bots
end

-- How far the door of an airlock is from the middle of its platform, in studs, with room for a mech to turn.
BotPlan.DOOR = 168
-- A mech that is this many seconds from the door, and faster than this many studs a second, is on its way in.
local COMING_SECONDS, COMING_SPEED = 8, 10
-- How long a parked mech takes to set off, in seconds. Then how much longer its way out is than a straight line, because
-- it slows down at the door and has to step aside, in studs. A mech that comes in meets it this far in front of the door.
local SET_OFF, STEP_ASIDE, MEETS_AT = 0.3, 120, 60
-- A dock closer to an airlock than this, in studs, has its player right in front of it.
BotPlan.AT_HOME = 450

-- Whether a mech is heading for an airlock. Everything is counted from the middle of its platform: `x` to the side and
-- `z` toward the hangar. `width` and `depth` are the size of the platform.
function BotPlan.isComing(x: number, z: number, speedX: number, speedZ: number, width: number, depth: number): boolean
	if z < 0 or speedZ > -COMING_SPEED then
		return false
	end
	local seconds = math.max((z - BotPlan.DOOR) / -speedZ, 0)
	if seconds > COMING_SECONDS or math.abs(x + speedX * seconds) > width / 2 then
		return false
	end
	-- One that drives past at a slant crosses the door, and is far off to the side by the time it would be inside. Pilots
	-- still steer on the way in, so this leaves half a platform on both sides.
	local inside = math.max((z - depth / 2) / -speedZ, 0)
	return math.abs(x + speedX * inside) <= width
end

-- How fast a mech closes in on a door, in studs a second: the faster of its walking speed and how fast it really drives
-- in. `speedZ` is its speed toward the hangar, so it is negative on the way in. A skating or boosting mech drives faster
-- than it walks.
function BotPlan.closing(walk: number, speedZ: number?): number
	return math.max(walk, -(speedZ or 0))
end

-- Whether a bot at `x` and `z` gets out of the door and aside before a mech that comes in from `otherZ` is there. The
-- speeds are the fastest each of them goes, in studs a second.
function BotPlan.canLeave(
	x: number,
	z: number,
	speed: number,
	isParked: boolean,
	otherZ: number,
	otherSpeed: number
): boolean
	if otherZ < z then
		-- They are past each other.
		return true
	end
	local way = math.max(BotPlan.DOOR - z, 0) + math.max(STEP_ASIDE - math.abs(x), 0)
	local needs = (if isParked then SET_OFF else 0) + way / speed
	return needs <= (otherZ - BotPlan.DOOR - MEETS_AT) / otherSpeed
end

-- A name that isn't in `taken` yet. `roll` goes from 0 up to but not including 1.
function BotPlan.name(taken: { [string]: boolean }, roll: number): string
	local total = #FIRST * #LAST
	local start = math.floor(roll * total)
	local name = ""
	for step = 0, total - 1 do
		local at = (start + step) % total
		name = `{FIRST[at // #LAST + 1]} {LAST[at % #LAST + 1]}`
		if not taken[name] then
			break
		end
	end
	return name
end

return BotPlan
