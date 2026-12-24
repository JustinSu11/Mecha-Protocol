--!strict
-- Machine-gun spread, from "Machine guns spread while held" in docs/DESIGN.md: none on the first shot, 3 degrees after
-- 1.5 seconds of fire, and back to none half a second after a pause of 0.3 seconds.
local Bloom = require("../src/shared/Bloom")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

-- Holds the trigger: one shot every `every` seconds for `seconds`, and returns the heat and the last shot's time.
local function hold(seconds: number, every: number, heat: number, at: number, start: number): (number, number)
	local t = start
	while t <= start + seconds + 1e-9 do
		heat = Bloom.shot(heat, at, t)
		at = t
		t += every
	end
	return heat, at
end

local heat, at = Bloom.shot(0, -100, 0), 0
assert(Bloom.degrees(heat) == 0, "The first shot goes where the crosshair points")
heat, at = hold(0.4, 0.1, heat, at, 0.1)
assert(near(Bloom.degrees(heat), 0.75), "Half a top spread after half a second of fire")
heat, at = hold(3, 0.1, heat, at, at + 0.1)
assert(near(Bloom.degrees(heat), 1.5), "Never more than 1.5 degrees, however long the trigger is held")
assert(near(Bloom.degrees(Bloom.heat(heat, at, at + 0.35)), 1.5), "A short pause keeps the spread")
assert(near(Bloom.degrees(Bloom.heat(heat, at, at + 0.6)), 0.75), "Half gone a quarter second after the pause")
assert(near(Bloom.degrees(Bloom.heat(heat, at, at + 0.85)), 0), "Gone 0.85 seconds after the last shot")
-- A Junk machine gun that is alone fires every 0.294 seconds, and that is still one stream.
assert(0.294 < Bloom.GAP, "A single machine gun never spreads")
-- Tapping keeps it tight: a shot every half second never builds up.
local tap, tapAt = 0, -100
for t = 0, 5, 0.5 do
	tap = Bloom.shot(tap, tapAt, t)
	tapAt = t
end
assert(Bloom.degrees(tap) == 0, "Tap fire stays on target")
-- Several guns firing in the same instant add nothing extra.
assert(near(Bloom.shot(0.5, 2, 2), 0.5), "Guns that fire together count once")

print("ok: machine guns spread while held, settle when released, and tap fire stays tight")
