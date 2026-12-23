--!strict
-- A gun with a clear top stands upright on every side of a mech, as Robocraft's guns do, never aims elsewhere for it, and still
-- touches what it is mounted on.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local ShowpieceKit = require("../src/shared/ShowpieceKit")
local ShowpieceScenes = require("../src/shared/ShowpieceScenes")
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
local upright = { "JunkRailgun", "GodRailgun", "WarlordScattergun", "GodLauncher" }
-- Tiers 1 to 6 are plain machines with a top and a bottom.
for id, job in Parts.jobs do
	if (job == "Missile" or job == "Seeker" or job == "RepairBeam") and Parts.list[id].grade <= 6 then
		table.insert(upright, id)
	end
end
assert(#upright == 4 + 3 * 6, "Three kinds of weapons in six tiers")
for _, id in upright do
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
assert(Barrel.roll("JunkMissile", CFrame.Angles(math.pi / 2, 0, 0)) == 0)
assert(Barrel.roll("JunkCannon", CFrame.Angles(0, 0, math.pi)) == 0)

-- A turned gun is not held where it was built to be, so it moves over until it touches the mech again. This one is 16 studs wide
-- and 14 high in its block, and its model leaves 3 studs free on its right, 1 above and 2 below.
local function mounted(id: string, turned: number): (any, any)
	local part = Parts.list[id]
	local block, skin, middle = roblox.Instance.new("Part"), roblox.Instance.new("Model"), roblox.Instance.new("Part")
	block.Name, block.Size, block.CFrame = id, Vector3.new(table.unpack(part.size)), CFrame.new(30, 60, -10)
	local body = roblox.Instance.new("Part")
	body.Size, body.CFrame = Vector3.new(13, 11, 20), CFrame.new(-1.5, 0.5, 0)
	middle.Size, middle.Parent, body.Parent = Vector3.new(1, 1, 1), skin, skin
	skin.PrimaryPart, skin.Parent = middle, block
	for _, item in { middle, body } do
		item.CFrame = block.CFrame * CFrame.Angles(0, 0, math.rad(turned)) * item.CFrame
	end
	return block, skin
end
for turned, gap in { [0] = 0, [90] = 2, [180] = 3, [270] = 3 } do
	local block, skin = mounted("JunkMissile", turned)
	local found = Barrel.gap(block, skin)
	assert(math.abs(found - gap) < 1e-3, `Turned by {turned} degrees it is {found} studs off the mech, not {gap}`)
	-- The model and the start of its shots move over together, and its aim stays.
	block:SetAttribute("Gap", found)
	local facing = CFrame.Angles(0, 0, math.rad(turned))
	assert((Barrel.adrift(block, 0, facing) - Vector3.new(-gap, 0, 0)).Magnitude < 1e-3)
end

-- From tier 7 up, a weapon with a clear top is a mirror image of itself on the left of a mech, so that its best side still faces
-- out. Everywhere else it stays on its foot, and so do the ones that look the same upside down.
local LEFT_OF_MECH, ON_ROOF = CFrame.Angles(0, 0, math.pi), CFrame.Angles(0, 0, math.pi / 2)
for id, job in Parts.jobs do
	if (job == "Missile" or job == "Seeker" or job == "RepairBeam") and Parts.list[id].grade > 6 then
		assert(Barrel.roll(id, LEFT_OF_MECH) == (if Barrel.MIRRORED[id] then 180 else 0), `{id} on the left`)
		assert(Barrel.roll(id, CFrame.new()) == 0 and Barrel.roll(id, ON_ROOF) == 0, `{id} left its foot`)
	end
end
for id in Barrel.MIRRORED do
	-- Its script has to make the second model, or the game has nothing to show there.
	local script = fs.readFile(`models/parts/{id}.py`)
	assert(script:find("\nLEFT = True", 1, true), `{id} has no model for the left`)
	-- Its effect is mirrored too. A side can't be mirrored by turning it, so none of it may fly or shine to one.
	local scene = assert(ShowpieceScenes[id], `{id} has no effect`)
	local left = ShowpieceKit.mirror(scene)
	for i, look in scene.air do
		assert(look.to ~= "Left" and look.to ~= "Right", `{id}: {look.name} flies to one side`)
		assert(left.air[i].at[1] == -look.at[1] and left.air[i].at[2] == look.at[2], `{id}: {look.name} on the left`)
	end
	for _, lamp in scene.lamps do
		assert(lamp.to ~= "Left" and lamp.to ~= "Right", `{id} shines to one side`)
	end
end
print("ok: guns with a clear top stand upright on every side of a mech and touch it")
