--!strict
local Aim = require("../src/shared/Aim")
local Parts = require("../src/shared/Parts")

-- Justin chose on 2026-12-22 that every gun turns a full circle, 180 degrees to each side. The design doc keeps fists at 45.
local guns, fists = 0, 0
for id, part in Parts.list do
	if part.gun then
		local isFist = Parts.jobs[id] == "Fist"
		guns += if isFist then 0 else 1
		fists += if isFist then 1 else 0
		assert(Aim.reach(id) == (if isFist then 45 else 180), `{id} aims {Aim.reach(id)} degrees to each side`)
	end
end
assert(guns > 0 and fists > 0)
assert(Aim.within(-1, Aim.reach("JunkCannon")), "A cannon can't aim straight behind it")

-- Both sides of each limit. The exact limit counts, even when rounding lands a hair past it.
for _, reach in { 45, 120 } do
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
print("ok: guns that turn a full circle, fists, the exact limits, points inside a block and facing the aim")
