--!strict
-- A shotgun, railgun or launcher stands upright on every side of a mech, as Robocraft's guns do, and never aims elsewhere for it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local MechLayout = require("../src/shared/MechLayout")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local modules: { [string]: any } = {
	["./Aim"] = require("../src/shared/Aim"),
	["./Drift"] = require("../src/shared/Drift"),
	["./Parts"] = require("../src/shared/Parts"),
	["./Styles"] = require("../src/shared/Styles"),
}
local Barrel = luau.load(fs.readFile("src/shared/Barrel.luau"), {
	environment = {
		Vector3 = Vector3,
		CFrame = CFrame,
		setmetatable = setmetatable,
		require = function(module)
			return modules[module]
		end,
	},
})()

local LEFT, RIGHT, TOP = Vector3.new(-1, 0, 0), Vector3.new(1, 0, 0), Vector3.new(0, 1, 0)
for _, id in { "JunkRailgun", "GodRailgun", "WarlordScattergun", "GodLauncher" } do
	local sides: { [string]: boolean } = {}
	for snap = 1, 6 do
		for turn = 0, 3 do
			local spot =
				MechLayout.place({ { id = "JunkFrame" }, { id = id, parent = 1, snap = snap, turn = turn } })[2]
			local p, r, u, b = spot.position, spot.right, spot.up, spot.back
			if math.abs(b.y) > 0.5 then
				continue
			end
			local frame = CFrame.new(p.x, p.y, p.z, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z)
			local roll = Barrel.roll(id, frame)
			local block: any = {
				Name = id,
				CFrame = frame,
				GetAttribute = function(_, name: string): number?
					return if name == "Roll" and roll > 0 then roll else nil
				end,
			}
			for _, side in { Vector3.zero, LEFT * 0.4, RIGHT * 0.4, TOP * 0.4, TOP * -0.4 } do
				local way = (frame.LookVector + side).Unit
				local shown = frame * Barrel.facing(block, frame.Position + way * 700)
				assert(shown.UpVector.Y > 0.9, `{id} on snap {snap}, turned {turn} times, doesn't stand upright`)
				assert(shown.LookVector:Dot(way) > 0.9999, `{id} on snap {snap} looks past its target`)
			end
			if math.abs(p.x) > 1 then
				sides[if p.x < 0 then "left" else "right"] = true
			elseif p.y > 1 then
				sides.top = true
			end
		end
	end
	assert(sides.left and sides.right and sides.top, "Not every side of the mech was looked at")
end
-- A gun that points straight up has no upright, and guns that are held on one side stay as they were built.
assert(Barrel.roll("JunkRailgun", CFrame.Angles(math.pi / 2, 0, 0)) == 0)
assert(Barrel.roll("JunkCannon", CFrame.Angles(0, 0, math.pi)) == 0)
print("ok: shotguns, railguns and launchers stand upright on every side of a mech")
