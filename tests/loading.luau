-- The loading screen between the hangar and the arena (docs/DESIGN.md, "Entering the arena"): it covers the view of a
-- player whose mech goes into the match while the lifts load, for at most 8 seconds by the design, and never stays up.
local Loading = require("../src/shared/Loading")

local state = Loading.new()
-- Nobody sees it before the lifts load, nor a spectator or someone who stays in the hangar.
assert(not Loading.shows(state, true, "Ready", 0))
assert(not Loading.shows(state, false, "Loading", 0))
assert(Loading.shows(state, true, "Loading", 1))
assert(Loading.shows(state, true, "Loading", 9))
assert(not Loading.shows(state, true, "Launching", 10))
-- Every way out: the lifts go up or give up, the state or the mech goes.
for _, after in { "Launching", "Aborted", "Raised", "Ready" } do
	assert(Loading.shows(state, true, "Loading", 20))
	assert(not Loading.shows(state, true, after, 21), after)
end
assert(Loading.shows(state, true, "Loading", 30))
assert(not Loading.shows(state, true, nil, 31))
assert(Loading.shows(state, true, "Loading", 40))
assert(not Loading.shows(state, false, "Loading", 41))
-- Stuck on "Loading", it goes after 15 seconds at the latest, and doesn't come back until something changes.
assert(Loading.shows(state, true, "Loading", 100))
assert(Loading.shows(state, true, "Loading", 114.9))
assert(not Loading.shows(state, true, "Loading", 115))
assert(not Loading.shows(state, true, "Loading", 200))
assert(not Loading.shows(state, true, "Launching", 201))
assert(Loading.shows(state, true, "Loading", 202))

-- A tip for every roll, and each of them short enough to read in the few seconds.
local seen = {}
for at = 0, 99 do
	local tip = Loading.tip(at / 100)
	assert(#tip > 0 and #tip <= 90, tip)
	seen[tip] = true
end
assert(Loading.tip(0.999999) ~= nil)
local count = 0
for _ in seen do
	count += 1
end
assert(count == #Loading.TIPS and count >= 4, "every tip comes up")

assert(Loading.title("Dry Dock") == "Dry Dock" and Loading.title(nil) == "Entering the arena")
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
