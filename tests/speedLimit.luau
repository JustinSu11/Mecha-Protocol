--!strict
local SpeedLimit = require("../src/server/SpeedLimit")

-- Moves at a steady speed, checked 4 times a second. Returns how many seconds passed before it was stopped.
local function run(speed: number, climb: number, seconds: number): number?
	local allowance = SpeedLimit.new()
	for tick = 1, seconds * 4 do
		if not SpeedLimit.allows(allowance, speed / 4, climb / 4, 0.25, 150) then
			return tick / 4
		end
	end
	return nil
end

assert(run(150, 0, 600) == nil, "Top speed is always fine")
assert(run(150, 150, 600) == nil, "Climbing at full speed is fine")
assert(run(150, -500, 600) == nil, "Falling is never limited")
local caught = run(300, 0, 600)
assert(caught and caught <= 1, "Twice the top speed is caught within a second")
caught = run(225, 0, 600)
assert(caught and caught <= 4, "A small speed hack is caught too")
caught = run(0, 500, 600)
assert(caught and caught <= 1, "Flying up is caught")

-- A lag spike: nothing for a second, then the distance all at once.
local allowance = SpeedLimit.new()
assert(SpeedLimit.allows(allowance, 0, 0, 1, 150) and SpeedLimit.allows(allowance, 187, 0, 0.25, 150))
-- Standing still for ten minutes doesn't save up a teleport.
allowance = SpeedLimit.new()
assert(SpeedLimit.allows(allowance, 0, 0, 600, 150))
assert(not SpeedLimit.allows(allowance, 500, 0, 0.25, 150), "A mech saved up a teleport")
-- A refused move costs nothing, so the mech can walk on from where it was put back.
assert(SpeedLimit.allows(allowance, 37, 0, 0.25, 150))
-- A mech with no movement parts can be pushed a little but can't travel.
allowance = SpeedLimit.new()
assert(SpeedLimit.allows(allowance, 25, 0, 0.25, 0) and not SpeedLimit.allows(allowance, 37, 0, 60, 0))
for _, bad in { 0 / 0, math.huge } do
	assert(not SpeedLimit.allows(SpeedLimit.new(), bad, 0, 0.25, 150), "A broken position has to fail")
	assert(not SpeedLimit.allows(SpeedLimit.new(), 0, bad, 0.25, 150), "A broken height has to fail")
end
print("ok: top speed, lag, speed hacks, flying, teleports and broken positions")
