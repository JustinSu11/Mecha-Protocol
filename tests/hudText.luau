--!strict
local HudText = require("../src/shared/HudText")

local function show(phase: string, timeLeft: number, isReady: boolean, alive: number): string
	return HudText.format({
		phase = phase,
		timeLeft = timeLeft,
		ready = 5,
		needed = 8,
		alive = alive,
		isReady = isReady,
	})
end

assert(show("Break", 155, false, 0) == "Next match in 2:35\n5 ready, 8 needed\nYour squad is not ready")
assert(show("Waiting", 0, true, 0) == "Waiting for more squads\n5 ready, 8 needed\nYour squad is ready")
assert(show("Countdown", 9, true, 0) == "Launching in 0:09\n5 ready, 8 needed\nYour squad is ready")
assert(show("Launch", 15, true, 0) == "Reaching the arena in 0:15")
assert(show("Fight", 360, true, 2) == "Time left 6:00\n2 squads alive")
assert(show("Fight", 60, true, 1) == "Time left 1:00\n1 squad alive")
assert(show("End", 5, true, 1) == "Match over")
print("ok: HUD text for every phase")
