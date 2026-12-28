-- Justin asked on 2026-12-25 for a film without a single visible cut. When the game is late for a frame, the film must not leap.
local FilmClock = require("../src/client/FilmClock")

-- Plays frames that take this long, in seconds, and returns the film's time after each.
local function play(gaps: { number }): { number }
	local clock, now, times = FilmClock.new(100), 100, {}
	for i, gap in gaps do
		now += gap
		times[i] = clock(now)
	end
	return times
end
local function frames(count: number, long: number): { number }
	return table.create(count, long)
end

-- A frame that takes 50 ms instead of 17: no step after it is more than a third longer than usual, and half a second later the film
-- is where it should be.
local SIXTIETH = 1 / 60
local gaps = frames(120, SIXTIETH)
gaps[40] = 0.05
local times = play(gaps)
for i = 2, #times do
	local step = times[i] - times[i - 1]
	assert(step > 0 and step < SIXTIETH * 4 / 3, `the film leaps by {step} s in one frame`)
end
local real = 119 * SIXTIETH + 0.05
assert(math.abs(times[120] - real) < 0.002, "the film never catches up")

-- Slow and fast screens get the same film, at most a twentieth of a second off.
for _, rate in { 30, 45, 144, 240 } do
	local long = 1 / rate
	for i, time in play(frames(rate * 3, long)) do
		assert(math.abs(time - i * long) < 0.05, `the film is {time - i * long} s off at {rate} frames a second`)
	end
end

-- Who comes back after two seconds sees the film where the sound is.
gaps = frames(60, SIXTIETH)
gaps[30] = 2
times = play(gaps)
assert(math.abs(times[60] - (59 * SIXTIETH + 2)) < 0.21, "the film is far behind its sound")
for i = 2, #times do
	assert(times[i] > times[i - 1], "the film runs backward")
end
print("ok: a frame that comes late doesn't make a crate's film leap")
