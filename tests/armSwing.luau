--!strict
-- The joints of a punching arm put its fist right on what it hits, on both sides of a mech.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local MechLayout = require("../src/shared/MechLayout")
local Punch = require("../src/shared/Punch")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local ArmSkin = luau.load(fs.readFile("src/shared/ArmSkin.luau"), {
	environment = {
		Vector3 = Vector3,
		CFrame = CFrame,
		require = function(module)
			return if module == "./Punch" then Punch else {}
		end,
	},
})()

local wrist, elbow = Punch.JOINTS.wrist, Punch.JOINTS.elbow
local forward = (Vector3.new(wrist.x, wrist.y, wrist.z) - Vector3.new(elbow.x, elbow.y, elbow.z)).Unit
-- The front of the fist while the arm rests. The hand hangs 8 degrees further back than the forearm.
local knuckles = Vector3.new(wrist.x, wrist.y, wrist.z)
	+ CFrame.Angles(math.rad(Punch.REST.wrist), 0, 0) * (forward * Punch.HAND)

for _, side in { { cell = { x = 1, y = 5, z = 0 }, face = 4 }, { cell = { x = -2, y = 5, z = 0 }, face = 3 } } do
	local spot = MechLayout.gridSpot("JunkFist", side.cell, side.face)
	local p, r, u, b = spot.position, spot.right, spot.up, spot.back
	local block = CFrame.new(p.x, p.y, p.z, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z)
	local upright = CFrame.Angles(0, 0, if u.y < 0 then math.pi else 0)
	local s = Punch.JOINTS.shoulder
	local shoulder = block * upright * Vector3.new(s.x, s.y, s.z)
	local function fist(pose: Punch.Pose, way: any): any
		local first, second, third = ArmSkin.joints(pose, way, upright)
		return block * first * second * third * knuckles
	end
	for _, target in
		{
			shoulder + Vector3.new(0, 0, -60),
			shoulder + Vector3.new(20, -15, -45),
			shoulder + Vector3.new(-25, 10, -60),
			shoulder + Vector3.new(0, -30, -60),
		}
	do
		local path = target - shoulder
		local way = (block * upright):VectorToObjectSpace(path.Unit)
		local at = fist(Punch.pose(Punch.WIND, 1, path.Magnitude), way)
		assert((at - target).Magnitude < 0.1, `Side {side.face}: the fist is at {at} and not at {target}`)
	end
	-- At rest the model stands as it was built, hanging down, and is upright on both sides.
	local rest = fist(Punch.REST, Vector3.new(0, 0, -1))
	assert((rest - block * upright * knuckles).Magnitude < 1e-3 and rest.Y < shoulder.Y - 55, `{rest}`)
	-- While it winds up, the fist never goes ahead of where it hangs.
	assert(fist(Punch.pose(0.15, 1, 60), Vector3.new(0, 0, -1)).Z > shoulder.Z - 40)
end
-- The rod behind a fist that slid out always reaches from inside the forearm into the hand.
for _, longest in { 7, 37 } do
	for _, out in { 1, longest / 2, longest } do
		local rod, front = ArmSkin.rod(out, longest), Vector3.new(0, 0, -longest / 2)
		local from = Vector3.new(wrist.x, wrist.y, wrist.z)
		assert((rod * front - (from + forward * out)).Magnitude < 1e-3, "The rod ends in the hand")
		assert((rod * -front - from):Dot(forward) < 1e-3, "The rod starts in the forearm")
	end
end
print("ok: the fist of an arm lands on its target on both sides of a mech")
