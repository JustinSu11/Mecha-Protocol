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
print("ok: fixed weapons, joints through arms, best joint and unrelated joints")
