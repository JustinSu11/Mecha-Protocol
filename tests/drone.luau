--!strict
local Aim = require("../src/shared/Aim")
local BuildRules = require("../src/shared/BuildRules")
local Drift = require("../src/shared/Drift")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")

local drone, rivet = Parts.list.JunkDrone, Parts.list.JunkMachineGun
assert(drone.gun and rivet.gun and drone.gap)
-- A drone has no blind spot. It pays with two thirds of a machine gun's damage, less range and little health.
local share = (drone.gun.damage / drone.gun.cooldown) / (rivet.gun.damage / rivet.gun.cooldown)
assert(math.abs(share - 2 / 3) < 1e-9, `A drone deals {share} of a machine gun's damage`)
assert(drone.gun.range < rivet.gun.range and drone.health < rivet.health)
-- Only drones float, in every grade and by the same distance, so one fits where another was.
for id, part in Parts.list do
	assert(part.gap == (if Parts.jobs[id] == "Drone" then drone.gap else nil), id)
end

-- It floats that far off its snap, straight out, and still counts as joined on.
local build: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkLeg", parent = 1, snap = 2 },
	{ id = "JunkDrone", parent = 1, snap = 4 },
	{ id = "JunkMachineGun", parent = 1, snap = 3 },
}
local owned = { JunkCpu = 1, JunkLeg = 1, JunkDrone = 1, JunkMachineGun = 1 }
assert(#BuildRules.problems(build, owned) == 0 and #MechLayout.problems(build) == 0)
local spots = MechLayout.place(build)
local cpu = Parts.list.JunkCpu
assert(spots[3].position.x == cpu.size[1] / 2 + drone.gap + drone.size[2] / 2, "The drone isn't 14 studs off the CPU")
assert(spots[3].position.y == 0 and spots[3].position.z == 0 and spots[3].back.z == 1, "The drone doesn't face ahead")
-- It aims all the way around without a joint. A fixed gun next to it doesn't.
assert(Aim.reach(build, 3) == 180 and Aim.reach(build, 4) == Aim.FIXED)
-- A drone alone is a way to deal damage.
table.remove(build, 4)
assert(#BuildRules.problems(build, owned) == 0)

-- It drifts around its spot without ever reaching its mech, and two drones don't move in step.
assert(Drift.MOST < drone.gap)
local apart = 0
for step = 0, 2000 do
	local x, y, z = Drift.offset(step / 20, 3)
	assert(math.sqrt(x * x + y * y + z * z) <= Drift.MOST + 1e-9, "A drone drifted too far")
	local otherX, otherY, otherZ = Drift.offset(step / 20, 4)
	apart = math.max(apart, math.abs(x - otherX) + math.abs(y - otherY) + math.abs(z - otherZ))
end
assert(apart > 1, "Two drones move in step")
print("ok: drones float off their snap, aim all the way around and drift")
