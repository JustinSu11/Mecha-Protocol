-- The loading screen between the hangar and the arena (docs/DESIGN.md, "Entering the arena" and "Matches on their own
-- servers"): it covers the view of a player whose mech goes into the match while the lifts load, and lasts as long as a
-- move to another server. It never stays up.
local Loading = require("../src/shared/Loading")

local function facts(change: ((Loading.Facts) -> ())?): Loading.Facts
	local made: Loading.Facts =
		{ isInMatch = false, lift = "Ready", moving = nil, arriving = false, isLoaded = true, isReady = false }
	if change then
		change(made)
	end
	return made
end
local function lifting(lift: unknown, isInMatch: boolean?): Loading.Facts
	return facts(function(now)
		now.isInMatch, now.lift = isInMatch ~= false, lift
	end)
end
local function moving(to: unknown): Loading.Facts
	return facts(function(now)
		now.moving = to
	end)
end
local arriving = facts(function(now)
	now.arriving = true
end)
local nothing = facts()

local state = Loading.new()
local function shows(what: Loading.Facts, now: number): Loading.Way?
	return Loading.shows(state, what, now)
end
-- Nobody sees it before the lifts load, nor a spectator or someone who stays in the hangar.
assert(not shows(lifting("Ready"), 0))
assert(not shows(lifting("Loading", false), 0))
assert(shows(lifting("Loading"), 1) == "Match")
assert(shows(lifting("Loading"), 9) == "Match")
assert(not shows(lifting("Launching"), 10))
-- Every way out: the lifts go up or give up, the state or the mech goes.
for _, after in { "Launching", "Aborted", "Raised", "Ready" } do
	assert(shows(lifting("Loading"), 20))
	assert(not shows(lifting(after), 21), after)
end
assert(shows(lifting("Loading"), 30))
assert(not shows(lifting(nil), 31))
assert(shows(lifting("Loading"), 40))
assert(not shows(lifting("Loading", false), 41))
-- Stuck on "Loading", it goes after 15 seconds at the latest, and doesn't come back until something changes.
assert(shows(lifting("Loading"), 100))
assert(shows(lifting("Loading"), 114.9))
assert(not shows(lifting("Loading"), 115))
assert(not shows(lifting("Loading"), 200))
assert(not shows(lifting("Launching"), 201))
assert(shows(lifting("Loading"), 202))

-- A move to another server covers the view too, and a move that fails uncovers it.
state = Loading.new()
assert(not shows(nothing, 0), "Someone who joins as usual sees no screen")
assert(shows(moving("Match"), 1) == "Match")
assert(shows(moving("Hangar"), 2) == "Hangar")
assert(not shows(nothing, 3), "A move that failed leaves the player behind the screen")
-- A move may take up to 90 seconds, and no longer.
assert(shows(moving("Match"), 10))
assert(shows(moving("Match"), 40), "A move is cut off as soon as a launch")
assert(shows(moving("Match"), 99.9))
assert(not shows(moving("Match"), 100), "Someone is stuck behind the screen")
assert(not shows(moving("Match"), 500))
assert(not shows(nothing, 501))
assert(shows(moving("Hangar"), 502) == "Hangar", "The next move has no screen")

-- On the match's server the 90 seconds count from the start of the move, through the lift.
state = Loading.new("Match", 30)
assert(shows(
	facts(function(now)
		now.isLoaded = false
	end),
	1000
) == "Match", "The arrival shows before its attributes are there")
assert(shows(arriving, 1001) == "Match")
assert(shows(
	facts(function(now)
		now.arriving, now.isInMatch, now.lift = true, true, "Loading"
	end),
	1030
) == "Match")
assert(shows(lifting("Loading"), 1040) == "Match", "The screen restarts between arriving and the lift")
assert(state.since == 970, "The screen restarted on the way")
assert(not shows(lifting("Loading"), 1060), "90 seconds in all")
-- Stuck behind it on a match's server, the way home still shows.
assert(shows(
	facts(function(now)
		now.arriving, now.moving = true, "Hangar"
	end),
	1070
) == "Hangar")

-- A player who is marked as arriving only for a moment, or not at all, isn't held.
state = Loading.new("Match", 5)
assert(not shows(nothing, 0), "Someone who doesn't go into the match stays covered")
state = Loading.new()
assert(shows(arriving, 0) == "Match")
assert(shows(arriving, 60) == "Match")
assert(not shows(nothing, 61))

-- Back in a hangar it stays until the hangar can be seen, and not for ever.
local function hangar(isReady: boolean): Loading.Facts
	return facts(function(now)
		now.isLoaded, now.isReady = isReady, isReady
	end)
end
state = Loading.new("Hangar", 8)
assert(shows(hangar(false), 0) == "Hangar")
assert(shows(hangar(false), 5) == "Hangar")
assert(not shows(hangar(true), 6))
assert(not shows(hangar(false), 7), "It comes back after the hangar was there")
state = Loading.new("Hangar", 8)
assert(shows(hangar(false), 0) == "Hangar")
assert(not shows(hangar(false), 15), "A hangar that never loads keeps the player behind the screen")
state = Loading.new("Hangar", 85)
assert(shows(hangar(false), 0) == "Hangar")
assert(not shows(hangar(false), 5), "90 seconds in all")

-- What someone who just joined waits for: nothing unless they were moved.
assert(Loading.arrived(nil, nil) == nil)
assert(Loading.arrived({ match = "abc" }, nil) == "Match")
assert(Loading.arrived({ match = "abc" }, "Match") == "Match")
assert(Loading.arrived({}, "Hangar") == "Hangar")
assert(Loading.arrived({ party = { 1, 2 } }, nil) == nil, "A ride in the elevator reads Back to the hangar")

-- A late player's own lift counts for them, everyone else's is the yard's.
assert(Loading.lift("Loading", "Raised") == "Loading")
assert(Loading.lift("Launching", "Raised") == "Launching")
assert(Loading.lift(nil, "Raised") == "Raised")
assert(Loading.lift(nil, nil) == nil)

-- Joining the game: the steps go on as the game loads, and the screen goes once the player's save and pilot are there.
assert(Loading.joining(nil, false, 0) == 2, "Still loading the hangar")
assert(Loading.joining(nil, true, 3) == 2, "The hangar isn't there yet, so nobody may see it")
assert(Loading.joining(0, false, 5) == 3, "Loaded, and waiting for the mech")
assert(Loading.joining(0, true, 5) == nil, "It waits longer than it has to")
-- A save that never comes holds nobody for more than 15 seconds after the game has loaded, and nothing for over 90.
assert(Loading.joining(14.9, false, 20) == 3)
assert(Loading.joining(15, false, 20) == nil, "Someone without a save is stuck behind the screen")
assert(Loading.joining(nil, false, 89) == 2 and Loading.joining(nil, false, 90) == nil)
-- A new player's first look at the yard already has the mark on the red mech, unless its pictures take over 3 seconds.
assert(Loading.waitsForMark(true, false, nil) and Loading.waitsForMark(true, false, 2.9), "The mark comes too late")
assert(not Loading.waitsForMark(true, true, 0), "It waits for pictures that are there")
assert(not Loading.waitsForMark(true, false, 3), "Pictures that never come hold a new player up")
assert(not Loading.waitsForMark(false, false, 0), "A player without a first fight waits for its mark")
assert(#Loading.JOIN == 3)
assert(Loading.bar(1, 2) < Loading.bar(2, 2) and Loading.bar(2, 2) < Loading.bar(3, 2), "Done, under way and to come")

assert(Loading.title("Dry Dock") == "Dry Dock" and Loading.title(nil) == "Entering the arena")
assert(Loading.HOME == "Back to the hangar")
local steps = Loading.steps("Dry Dock")
assert(steps[1] == "Match found" and steps[2] == "Loading Dry Dock" and steps[3] == "Lift goes up")
assert(Loading.steps(nil)[2] == "Loading the arena")

-- 31 others on a phone: what fits shows, and the rest is counted with the bots.
assert(Loading.fits(80, 39, 31) == 2 and Loading.fits(500, 39, 3) == 3 and Loading.fits(-5, 39, 3) == 0)
assert(Loading.rest(0, 12) == "and 12 bots")
assert(Loading.rest(29, 1) == "and 29 more pilots and 1 bot")
assert(Loading.rest(1, 0) == "and 1 more pilot")
assert(Loading.rest(0, 0) == nil)

print("The loading screen shows and hides as it should")
