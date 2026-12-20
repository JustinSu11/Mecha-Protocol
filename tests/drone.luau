--!strict
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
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

-- It stays upright on a snap that is turned on its side, and never flips while the pilot looks around.
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local modules: { [string]: any } = {
	["./Aim"] = Aim,
	["./Drift"] = Drift,
	["./Parts"] = Parts,
	["./Styles"] = require("../src/shared/Styles"),
}
local Barrel = luau.load(fs.readFile("src/shared/Barrel.luau"), {
	environment = {
		Vector3 = Vector3,
		CFrame = CFrame,
		require = function(module)
			return modules[module]
		end,
	},
})()
local stands = CFrame.new(44, 80, -15) * CFrame.Angles(0, 0.7, -math.pi / 2)
local hasModel = true
local joint: any = {
	IsA = function()
		return true
	end,
}
local floating: any = {
	Name = "JunkDrone",
	CFrame = stands,
	Size = Vector3.new(12, 12, 12),
	GetAttribute = function(_, name: string): number
		return if name == "Reach" then 180 else 3
	end,
	FindFirstChild = function(): any
		return if hasModel then joint else nil
	end,
}
for _, elevation in { -60, -5, 0, 5, 60 } do
	local last: any = nil
	for step = 0, 3600 do
		local yaw, rise = math.rad(step / 10), math.rad(elevation)
		local ray = Vector3.new(math.sin(yaw) * math.cos(rise), math.sin(rise), -math.cos(yaw) * math.cos(rise))
		local target = stands.Position + ray * 700
		local shown = stands * Barrel.facing(floating, target)
		assert(shown.LookVector:Dot(ray) > 0.9999, "A drone looks past its target")
		assert(shown.RightVector.Y < 1e-3 and shown.RightVector.Y > -1e-3 and shown.UpVector.Y > 0, "A drone tips over")
		assert(last == nil or shown.UpVector:Dot(last) > 0.9999, "A drone flips")
		last = shown.UpVector
		-- Its line starts at the muzzle that the model shows, and only there.
		local clock = step / 7
		local tip = Barrel.tip(floating, target, stands.Position, clock)
		local middle = stands * Barrel.adrift(floating, clock)
		assert((tip - middle - ray * 6).Magnitude < 1e-2, "The line doesn't start at the muzzle")
	end
end
-- The model rides on the mech's body, so on a walk the line starts where the body has carried the muzzle.
local ahead = stands * Vector3.new(0, 0, -700)
local rested = stands:PointToObjectSpace(Barrel.tip(floating, ahead, stands.Position, 1))
local carried = CFrame.new(0, 3, 1) * stands * CFrame.Angles(0.05, 0, 0.1)
joint.Part0 = { CFrame = carried }
local walked = Barrel.tip(floating, ahead, stands.Position, 1)
assert((walked - carried * rested).Magnitude < 1e-2, "The line leaves the muzzle when the mech walks")
joint.Part0 = nil
hasModel = false
assert(Barrel.tip(floating, Vector3.zero, stands.Position, 1) == stands.Position, "A plain block doesn't drift")
floating.Name = "JunkCannon"
hasModel = true
assert(Barrel.tip(floating, Vector3.zero, stands.Position, 1) == stands.Position, "Only a drone drifts")
assert(Barrel.adrift(floating, 1) == Vector3.zero)

-- It holds its fire toward a part that its barrel touches, and fires past it. A mounted gun still fires straight ahead.
local crowded: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkLeg", parent = 1, snap = 2 },
	{ id = "JunkDrone", parent = 1, snap = 4 },
	{ id = "JunkBeam", parent = 1, snap = 5 },
	{ id = "JunkMortar", parent = 4, snap = 4 },
	{ id = "JunkMachineGun", parent = 1, snap = 3 },
}
local blocks: { any } = {}
for index, spot in MechLayout.place(crowded) do
	local id, p, r, u, b = crowded[index].id, spot.position, spot.right, spot.up, spot.back
	local size = Parts.list[id].size
	blocks[index] = {
		Name = id,
		Position = Vector3.new(p.x, p.y, p.z),
		CFrame = CFrame.new(p.x, p.y, p.z, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z),
		Size = Vector3.new(size[1], size[2], size[3]),
		GetAttribute = function()
			return Aim.reach(crowded, index)
		end,
		IsA = function()
			return true
		end,
	}
end
local mech: any = {
	GetChildren = function()
		return blocks
	end,
}
local pilotDrone = blocks[3]
local nose = pilotDrone.Position + Vector3.new(0, 0, -6)
local mortar = blocks[5]
local touched = mortar.CFrame:PointToObjectSpace(nose)
local mortarSize = Parts.list.JunkMortar.size
assert(Aim.inside(touched.X, touched.Y, touched.Z, mortarSize, true), "The mortar isn't at the nose")
assert(Barrel.muzzle(mech, pilotDrone, nose + Vector3.new(0, 0, -250)) == nil, "A drone fires into the mortar")
for _, way in { Vector3.new(250, 0, 0), Vector3.new(0, 250, 0), Vector3.new(0, 0, 250) } do
	assert(Barrel.muzzle(mech, pilotDrone, pilotDrone.Position + way), "A drone should fire past the mortar")
end
local fixed = blocks[6]
assert(Barrel.muzzle(mech, fixed, fixed.Position + fixed.CFrame.LookVector * 250), "A mounted gun is held back")
table.remove(blocks, 5)
assert(Barrel.muzzle(mech, pilotDrone, nose + Vector3.new(0, 0, -250)), "Nothing is in the way anymore")
print("ok: drones float off their snap, aim all the way around and drift")
