--!strict
local Aim = require("../src/shared/Aim")
local BuildRules = require("../src/shared/BuildRules")
local StarterKit = require("../src/shared/StarterKit")

assert(Aim.reach(StarterKit.build, 8) == 45, "A cannon fixed to the body")
local build: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkHinge", parent = 1, snap = 1 },
	{ id = "JunkArm", parent = 2, snap = 1 },
	{ id = "JunkBallJoint", parent = 3, snap = 1 },
	{ id = "JunkCannon", parent = 4, snap = 1 },
	{ id = "JunkMachineGun", parent = 3, snap = 2 },
	{ id = "JunkCannon", parent = 1, snap = 4 },
}
assert(Aim.reach(build, 6) == 90, "The hinge helps through the arm")
assert(Aim.reach(build, 5) == 135, "The best joint counts, and they don't add up")
assert(Aim.reach(build, 7) == 45, "A joint elsewhere on the mech doesn't help")

-- Both sides of each limit. The exact limit counts, even when rounding lands a hair past it.
for _, reach in { 45, 90, 135 } do
	for _, side in { -1, 1 } do
		assert(Aim.within(math.cos(math.rad(side * reach)), reach), `Exactly {reach} degrees`)
		assert(Aim.within(math.cos(math.rad(side * reach)) - 1e-6, reach), `{reach} degrees with rounding`)
		assert(Aim.within(math.cos(math.rad(side * (reach - 1))), reach), `Just inside {reach} degrees`)
		assert(not Aim.within(math.cos(math.rad(side * (reach + 0.1))), reach), `Just outside {reach} degrees`)
	end
end

assert(Aim.inside(0, 0, 0, { 4, 4, 4 }) and Aim.inside(1.5, -1.5, 1.5, { 4, 4, 4 }))
assert(not Aim.inside(0, 0, 2, { 4, 4, 4 }), "Touching the surface isn't inside")
assert(Aim.inside(0, 0, 2, { 4, 4, 4 }, true) and not Aim.inside(0, 0, 2.2, { 4, 4, 4 }, true))
assert(not Aim.inside(0, 3, 0, { 4, 4, 4 }) and not Aim.inside(-3, 0, 0, { 4, 4, 4 }))

-- A mech faces what its pilot aims at, flat and whatever the distance. A target at its own feet doesn't turn it.
local x, z = Aim.toward(300, -400)
assert(x == 0.6 and z == -0.8, "A mech should face the crosshair's target")
local nearX, nearZ = Aim.toward(-10, 20)
assert(nearX == nil and nearZ == nil, "A crosshair at the mech's feet shouldn't turn it")
local edgeX = Aim.toward(0, 30)
assert(edgeX == 0, "A target 30 studs away is far enough")
print("ok: fixed weapons, joints, the exact limits, points inside a block and facing the aim")
