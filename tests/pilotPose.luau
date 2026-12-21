--!strict
local PilotPose = require("../src/shared/PilotPose")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

local farthest = 0
for distance = 0, 200 do
	local right, rightKnee = PilotPose.leg(distance, 60, 1)
	local left, leftKnee = PilotPose.leg(distance, 60, 2)
	assert(near(right, -left), "The legs should swing opposite ways")
	assert(rightKnee <= 0 and leftKnee <= 0, "A knee bent forward")
	farthest = math.max(farthest, right)
end
assert(farthest > 0.3, "The legs barely move")
local still = PilotPose.leg(50, 0, 1)
assert(near(still, 0), "A pilot walked while the mech stood still")

-- Forward is -Z, up is +Y and left is -X.
local rise, turn = PilotPose.aim(0, 0, -1)
assert(near(rise, math.pi / 2) and near(turn, 0), "Straight ahead")
rise, turn = PilotPose.aim(0, 5, 0)
assert(near(rise, math.pi), "Straight up")
rise, turn = PilotPose.aim(-1, 0, -1)
assert(near(turn, math.pi / 4), "Ahead to the left")
rise, turn = PilotPose.aim(1, 0, 1)
assert(near(turn, -math.rad(60)), "An arm can't turn behind the pilot")
rise, turn = PilotPose.aim(0, 0, 0)
assert(near(rise, math.pi / 2) and near(turn, 0), "No direction")

assert(near(PilotPose.punch(0), 0) and near(PilotPose.punch(0.2), 1) and near(PilotPose.punch(0.4), 0))
assert(PilotPose.punch(-1) == 0 and PilotPose.punch(5) == 0, "An old punch kept the arm out")
-- A hit throws the pilot back fast, then they come back by half a second.
assert(PilotPose.flinch(-0.1) == 0 and PilotPose.flinch(0) == 0, "A pilot flinched before the hit")
assert(near(PilotPose.flinch(0.08), 1), "A flinch should be at its furthest right after the hit")
assert(PilotPose.flinch(0.3) > 0 and PilotPose.flinch(0.3) < 1)
assert(PilotPose.flinch(0.5) < 1e-6 and PilotPose.flinch(2) == 0, "A pilot stayed thrown back")
-- A pilot who plugs in braces into the rig over 0.8 seconds.
assert(PilotPose.braced(0) == 0 and near(PilotPose.braced(0.4), 0.5) and PilotPose.braced(0.8) == 1)
assert(PilotPose.braced(30) == 1, "A pilot who plugged in long ago should be braced")
print("ok: opposite legs, knees, aiming, the widest turn, punches, flinches and bracing")
