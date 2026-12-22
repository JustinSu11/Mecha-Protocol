--!strict
local roblox = require("@lune/roblox")

local Aim = require("../src/shared/Aim")
local Parts = require("../src/shared/Parts")

local Vector3 = roblox.Vector3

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

local cube, still = Vector3.new(4, 4, 4), Vector3.zero
assert(Aim.crosses(Vector3.zero, still, cube) and Aim.crosses(Vector3.new(1.5, -1.5, 1.5), still, cube))
assert(not Aim.crosses(Vector3.new(0, 0, 2), still, cube), "Touching the surface isn't inside")
assert(
	Aim.crosses(Vector3.new(0, 0, 2), still, cube, true) and not Aim.crosses(Vector3.new(0, 0, 2.2), still, cube, true)
)
-- A line through a block counts even if both its ends are outside. One that stops short of it or passes it doesn't.
assert(Aim.crosses(Vector3.new(-5, 0, 0), Vector3.new(10, 0, 0), cube), "A line right through")
assert(Aim.crosses(Vector3.new(-3, -1, 0), Vector3.new(4, 4, 0), cube), "A line across a corner")
assert(not Aim.crosses(Vector3.new(-5, 0, 0), Vector3.new(2, 0, 0), cube), "A line that stops short")
assert(not Aim.crosses(Vector3.new(-5, 0, 0), Vector3.new(-10, 0, 0), cube), "A line that goes away")
assert(not Aim.crosses(Vector3.new(-5, 3, 0), Vector3.new(10, 0, 0), cube), "A line over the top")
assert(not Aim.crosses(Vector3.new(-3, 0, 0), Vector3.new(2, 6, 0), cube), "A line past a corner")

-- A mech faces what its pilot aims at, flat and whatever the distance. A target at its own feet doesn't turn it.
local x, z = Aim.toward(300, -400)
assert(x == 0.6 and z == -0.8, "A mech should face the crosshair's target")
local nearX, nearZ = Aim.toward(-10, 20)
assert(nearX == nil and nearZ == nil, "A crosshair at the mech's feet shouldn't turn it")
local edgeX = Aim.toward(0, 30)
assert(edgeX == 0, "A target 30 studs away is far enough")
print("ok: guns that turn a full circle, fists, the exact limits, lines through a block and facing the aim")
