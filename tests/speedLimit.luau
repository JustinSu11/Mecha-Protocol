--!strict
local SpeedLimit = require("../src/server/SpeedLimit")

-- Moves at a steady speed, checked 4 times a second. Returns how many seconds passed before it was stopped.
local function run(speed: number, climb: number, seconds: number): number?
	local allowance = SpeedLimit.new()
	for tick = 1, seconds * 4 do
		if not SpeedLimit.allows(allowance, speed / 4, climb / 4, 0.25, 60) then
			return tick / 4
		end
	end
	return nil
end

assert(run(60, 0, 600) == nil, "Top speed is always fine")
assert(run(60, 60, 600) == nil, "Climbing at full speed is fine")
assert(run(60, -500, 600) == nil, "Falling is never limited")
local caught = run(120, 0, 600)
assert(caught and caught <= 1, "Twice the top speed is caught within a second")
caught = run(90, 0, 600)
assert(caught and caught <= 4, "A small speed hack is caught too")
caught = run(0, 200, 600)
assert(caught and caught <= 1, "Flying up is caught")

-- A lag spike: nothing for a second, then the distance all at once.
local allowance = SpeedLimit.new()
assert(SpeedLimit.allows(allowance, 0, 0, 1, 60) and SpeedLimit.allows(allowance, 75, 0, 0.25, 60))
-- Standing still for ten minutes doesn't save up a teleport.
allowance = SpeedLimit.new()
assert(SpeedLimit.allows(allowance, 0, 0, 600, 60))
assert(not SpeedLimit.allows(allowance, 200, 0, 0.25, 60), "A mech saved up a teleport")
-- A refused move costs nothing, so the mech can walk on from where it was put back.
assert(SpeedLimit.allows(allowance, 15, 0, 0.25, 60))
-- A mech with no movement parts can be pushed a little but can't travel.
allowance = SpeedLimit.new()
assert(SpeedLimit.allows(allowance, 10, 0, 0.25, 0) and not SpeedLimit.allows(allowance, 15, 0, 60, 0))
for _, bad in { 0 / 0, math.huge } do
	assert(not SpeedLimit.allows(SpeedLimit.new(), bad, 0, 0.25, 60), "A broken position has to fail")
	assert(not SpeedLimit.allows(SpeedLimit.new(), 0, bad, 0.25, 60), "A broken height has to fail")
end
print("ok: top speed, lag, speed hacks, flying, teleports and broken positions")
