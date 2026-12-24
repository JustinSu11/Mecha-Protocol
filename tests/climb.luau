--!strict
local BuildRules = require("../src/shared/BuildRules")
local Climb = require("../src/shared/Climb")
local MechStats = require("../src/shared/MechStats")

local function walk(rise: number, travel: number, studs: number): number
	local slope = 0
	for _ = 1, math.round(studs / travel) do
		slope = Climb.next(slope, rise, travel)
	end
	return slope
end

-- Long slopes count in full, and the result doesn't depend on how often the game looks.
assert(math.abs(walk(1, 1, 750) - 1) < 0.01 and math.abs(walk(0.5, 1, 750) - 0.5) < 0.01)
assert(math.abs(walk(0.5, 0.5, 100) - walk(2, 2, 100)) < 0.01, "Frame rate changed the slope")
assert(walk(0, 1, 300) == 0 and walk(-1, 1, 300) == 0, "Flat ground and downhill cost nothing")
assert(Climb.next(0.5, 0, 0) == 0.5, "Standing still changed the slope")
-- One bump passes quickly.
local bump = Climb.next(0, 14, 1)
for _ = 1, 250 do
	bump = Climb.next(bump, 0, 1)
end
assert(bump < 0.05)

assert(Climb.speed(0, 0.4) == 1 and Climb.speed(1, 0.4) == 0.4 and Climb.speed(1, 1) == 1)

local function keeps(...: string): number
	local build: BuildRules.Build = { { id = "JunkFrame" } }
	for index, id in { ... } do
		table.insert(build, { id = id, parent = 1, snap = index + 1 })
	end
	return MechStats.of(build).climb
end
assert(keeps("JunkWheel") < keeps("JunkLeg") and keeps("JunkLeg") < keeps("JunkTrack"))
assert(keeps("JunkHoverPad") == 1 and keeps("JunkSpiderLeg") == 1)
assert(keeps("JunkLeg", "JunkWheel") == keeps("JunkWheel"), "A mix climbs like its worst type")
assert(keeps("JunkWheel", "JunkSpiderLeg") == 1, "Grip works for the whole mech")
local lost = MechStats.of({
	{ id = "JunkFrame" },
	{ id = "JunkWheel", parent = 1, snap = 6 },
	{ id = "JunkSpiderLeg", parent = 1, snap = 2 },
}, { true, true, false })
assert(lost.climb == keeps("JunkWheel"), "Grip outlived its last spider leg")
print("ok: slopes, bumps, frame rate, movement types and grip")
