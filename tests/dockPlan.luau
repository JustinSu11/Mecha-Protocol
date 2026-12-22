-- The bridge, the walkways and the lift of a mech dock leave a mech its room, and take players where they lead. The numbers
-- come from docs/maps/dock-design.md: a mech is at most 120 studs wide, its way out is 128, and the walkways are 44 and
-- 80 studs up.
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local Vector3 = roblox.Vector3

local MECH, WAY_OUT = 120, 128
local LOW, HIGH = 44, 80

assert(DockPlan.LOW == LOW and DockPlan.HIGH == HIGH, "The walkways are at hip and shoulder height")
assert(DockPlan.IN * 2 == WAY_OUT, "The walkways leave the way out free")
assert(DockPlan.IN == DockPlan.BRIDGE, "The two halves of the closed bridge meet, with no gap to step over")
assert(math.abs(DockPlan.FRONT) - 18 >= MECH / 2, "The closed bridge stays out of the mech's own space")

-- Where a point of a bridge half ends up on the ground. Closed, a half reaches from the walkway to the middle.
local function turned(side: number, x: number, z: number, open: number): (number, number)
	local angle = DockPlan.bridgeTurn(side, open)
	local hx, hz = side * DockPlan.HINGE_X, DockPlan.HINGE_Z
	local dx, dz = x - hx, z - hz
	-- The same turn as CFrame.Angles(0, angle, 0).
	return hx + dx * math.cos(angle) + dz * math.sin(angle), hz - dx * math.sin(angle) + dz * math.cos(angle)
end
for _, side in { -1, 1 } do
	for _, x in { DockPlan.IN, DockPlan.IN - DockPlan.BRIDGE } do
		for _, z in { DockPlan.FRONT, DockPlan.FRONT + 18 } do
			local sx, sz = turned(side, side * x, z, 0)
			assert(math.abs(sx - side * x) < 1e-6 and math.abs(sz - z) < 1e-6, "A closed bridge stands as it was built")
			local ox, oz = turned(side, side * x, z, 1)
			assert(side * ox >= WAY_OUT / 2 - 1e-6, `An open bridge stands in the way out, at {ox}`)
			assert(oz <= DockPlan.FRONT + 1e-6, "An open bridge points to the airlock")
			-- On its way it never sweeps through a docked mech.
			for step = 0, 20 do
				local mx, mz = turned(side, side * x, z, step / 20)
				assert(math.abs(mx) > MECH / 2 or math.abs(mz) > MECH / 2, "The bridge sweeps through the mech")
			end
		end
	end
end

-- The bridge closes for people up there, and for nobody else.
local function up(x: number, y: number, z: number): boolean
	return DockPlan.isUp(Vector3.new(x, y, z))
end
assert(up(73, HIGH + 3, 0), "Beside the mech on the upper walkway")
assert(up(0, HIGH + 3, 73), "Behind the mech")
assert(up(0, HIGH + 3, -73), "On the bridge")
assert(up(-119, HIGH + 3, 40), "At the top of the stairs")
assert(up(100, HIGH + 3, 34), "Coming out of the lift")
assert(not up(73, LOW + 3, 0), "The lower walkway doesn't need the bridge")
assert(not up(95, 3, -91), "Neither does the pilot at the rig")
assert(not up(73, HIGH + 3, -300), "Nor someone in the air over the walkway of the hangar")

-- The lift stops level with the floors it serves: 1.4 studs is the car's own floor.
local FLOORS = { 1.4, LOW, HIGH }
for stop, floor in FLOORS do
	assert(math.abs(DockPlan.liftHeight(stop, stop, 0) + 1.4 - floor) < 0.05, `The lift misses floor {stop}`)
end
for from = 1, 3 do
	for to = 1, 3 do
		if from ~= to then
			local time = DockPlan.liftTime(from, to)
			assert(time > 1 and time < 6, `From {from} to {to} takes {time} seconds`)
			assert(DockPlan.liftHeight(from, to, 0) == DockPlan.STOPS[from], "It starts at its stop")
			assert(math.abs(DockPlan.liftHeight(from, to, time) - DockPlan.STOPS[to]) < 1e-9, "It arrives in time")
			assert(math.abs(DockPlan.liftHeight(from, to, time * 5) - DockPlan.STOPS[to]) < 1e-9, "And it stays there")
		end
	end
end
print("ok: the bridge clears the way out, and the lift meets both walkways")
