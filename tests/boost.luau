--!strict
-- Justin chose on 2026-12-20: every mech boosts while the key is held, until a meter runs out, and the meter fills
-- again. The numbers are the ones under "Boost" in the design doc.
local Boost = require("../src/shared/Boost")
local HudText = require("../src/shared/HudText")

local FRAME = 1 / 60
local function run(meter: Boost.Meter, seconds: number, holding: boolean, moving: boolean): number
	local boosted = 0
	for _ = 1, math.round(seconds / FRAME) do
		if Boost.step(meter, FRAME, holding, moving) then
			boosted += FRAME
		end
	end
	return boosted
end

-- 40% faster, for 5 seconds from a full meter.
assert(math.abs(Boost.SPEED - 1.4) < 1e-9, "A boost isn't 40% faster")
local meter = Boost.new()
local boosted = run(meter, 8, true, true)
assert(math.abs(boosted - 5) < 0.05, `A full meter boosts for {boosted} s instead of 5`)
assert(meter.left == 0, "Holding the key on longer doesn't empty the meter")
-- Holding the key on an empty meter keeps it empty.
run(meter, 3, true, true)
assert(meter.left == 0, "An empty meter fills while the key is still held")
-- Standing still with the key held costs nothing.
local still = Boost.new()
run(still, 3, true, false)
assert(still.left == 1, "Standing still uses up the meter")
-- Let go: it waits 1 second, then fills in 5.
run(meter, 1, false, false)
assert(meter.left < 0.01, "The meter fills before its wait is over")
run(meter, 2.5, false, false)
assert(math.abs(meter.left - 0.5) < 0.02, `Half way through filling the meter is {meter.left}`)
run(meter, 2.6, false, false)
assert(meter.left == 1, "The meter doesn't fill in 5 seconds")
-- A short boost leaves the rest.
run(meter, 2, true, true)
assert(math.abs(meter.left - 0.6) < 0.02, `2 seconds of boost leave {meter.left}`)

-- The server keeps its own meter from how fast the mech goes. An honest pilot is never held back.
local WALK, PUSH, CHECK = 50, 0, 0.25
local server = Boost.new()
for _ = 1, 20 do
	assert(
		Boost.allowed(server, CHECK, WALK * Boost.SPEED, WALK, PUSH) >= WALK * Boost.SPEED,
		"A fair boost is stopped"
	)
end
-- One that boosts on and on gets only its normal speed soon after its meter would be empty.
local cheat, stoppedAt = Boost.new(), nil :: number?
for check = 1, 60 do
	if Boost.allowed(cheat, CHECK, WALK * Boost.SPEED, WALK, PUSH) < WALK * Boost.SPEED and not stoppedAt then
		stoppedAt = check * CHECK
	end
end
assert(stoppedAt and stoppedAt > 5 and stoppedAt < 7, `A pilot who never lets go is stopped after {stoppedAt} s`)
-- Thrusters on top don't count as boosting, and still count on top of a boost.
local thrust = Boost.new()
assert(Boost.allowed(thrust, CHECK, WALK + 30, WALK, 30) == WALK * Boost.SPEED + 30)
assert(thrust.left == 1, "Thrusters use up the boost meter")

-- The HUD shows the meter only while it isn't full.
local function lines(boost: number?): string
	local state: HudText.State = {
		phase = "Fight",
		timeLeft = 120,
		ready = 0,
		needed = 0,
		alive = 4,
		isReady = false,
		powerLimit = 0,
		mates = "",
		winner = "",
		practiceShield = 0,
		bank = 0,
		xp = 0,
		news = "",
		boost = boost,
	}
	local text = {}
	for _, line in HudText.lines(state) do
		table.insert(text, line.text)
	end
	return table.concat(text, "\n")
end
assert(not string.find(lines(1), "Boost") and not string.find(lines(nil), "Boost"), "A full meter shows")
assert(string.find(lines(0.6), "Boost 60%", 1, true), "A used meter doesn't show")
assert(string.find(lines(0), "Boost empty", 1, true), "An empty meter doesn't say so")

print("ok: any mech boosts for 5 s, the meter fills again, the server holds back endless boosts, the HUD shows it")
