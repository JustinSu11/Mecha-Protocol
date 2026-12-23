--!strict
-- Every new player gets one free Rustbox, whichever way they start. Justin approved this on 2026-12-22.
local FreeRustbox = require("../src/server/FreeRustbox")

local function new(): FreeRustbox.Save
	return { firstFightDone = false, crates = {}, extras = {} }
end

-- They win the first fight: now, and never again.
local save = new()
assert(FreeRustbox.finishFight(save, true) and save.crates.Rustbox == 1 and save.firstFightDone)
assert(not FreeRustbox.finishFight(save, true) and not FreeRustbox.finishMatch(save) and save.crates.Rustbox == 1)

-- They skip it: after their first match.
save = new()
assert(not FreeRustbox.finishFight(save, false) and save.firstFightDone and not save.crates.Rustbox)
assert(FreeRustbox.finishMatch(save) and save.crates.Rustbox == 1, "Skipping costs the Rustbox")
assert(not FreeRustbox.finishMatch(save) and save.crates.Rustbox == 1, "A skipped first fight pays twice")

-- They ignore it and go fight. That ends the first fight, so it doesn't start over next time.
save = new()
assert(FreeRustbox.finishMatch(save) and save.crates.Rustbox == 1 and save.firstFightDone)
assert(not FreeRustbox.finishMatch(save) and not FreeRustbox.finishFight(save, true) and save.crates.Rustbox == 1)

-- Players from before, who skipped it when that gave none, or had it already.
save = { firstFightDone = true, crates = { Rustbox = 2 }, extras = {} }
assert(not FreeRustbox.finishMatch(save) and save.crates.Rustbox == 2)
print("ok: one free Rustbox for everyone, however they start")
