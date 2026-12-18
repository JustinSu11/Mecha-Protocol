--!strict
local Aim = require("../src/shared/Aim")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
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
assert(not Aim.inside(0, 3, 0, { 4, 4, 4 }) and not Aim.inside(-3, 0, 0, { 4, 4, 4 }))

-- The starter's cannon can use its whole sideways reach without its barrel ending inside the mech.
local spots = MechLayout.place(StarterKit.build)
local gun = spots[8]
local half = Parts.list[StarterKit.build[8].id].size[3] / 2
for yaw = -45, 45, 5 do
	for pitch = -20, 20, 5 do
		local across = math.sin(math.rad(yaw)) * math.cos(math.rad(pitch)) * half
		local over = math.sin(math.rad(pitch)) * half
		local back = -math.cos(math.rad(yaw)) * math.cos(math.rad(pitch)) * half
		local x = gun.position.x + gun.right.x * across + gun.up.x * over + gun.back.x * back
		local y = gun.position.y + gun.right.y * across + gun.up.y * over + gun.back.y * back
		local z = gun.position.z + gun.right.z * across + gun.up.z * over + gun.back.z * back
		for index, spot in spots do
			if index == 8 then
				continue
			end
			local dx, dy, dz = x - spot.position.x, y - spot.position.y, z - spot.position.z
			local inside = Aim.inside(
				dx * spot.right.x + dy * spot.right.y + dz * spot.right.z,
				dx * spot.up.x + dy * spot.up.y + dz * spot.up.z,
				dx * spot.back.x + dy * spot.back.y + dz * spot.back.z,
				Parts.list[StarterKit.build[index].id].size
			)
			assert(not inside, `The starter's barrel ends inside part {index} at {yaw} across and {pitch} up`)
		end
	end
end
print("ok: fixed weapons, joints, the exact limits, and barrels that would end inside the mech")
