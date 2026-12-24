--!strict
-- A gun stands upright on the left and the right of a mech, as Robocraft's guns do, and never aims elsewhere for it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BuildEdit = require("../src/shared/BuildEdit")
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
-- These have a mirror image for the left of a mech ("How guns and hits look" in docs/DESIGN.md): all of tiers 1 to 6, and the ones
-- from tier 7 up that have a top and a bottom.
local MOUNTED = { "Cannon", "MachineGun", "Flak", "Missile", "Seeker", "RepairBeam" }
local mirrored = {
	WarlordCannon = true,
	WarlordMachineGun = true,
	ExtinctionMissile = true,
	GodMissile = true,
	WarlordSeeker = true,
	ColossusSeeker = true,
	CataclysmSeeker = true,
	ExtinctionSeeker = true,
	ColossusRepairBeam = true,
	ForbiddenRepairBeam = true,
}
for _, grade in { "Junk", "Salvage", "Street", "Riot", "Military", "Siege" } do
	for _, job in MOUNTED do
		mirrored[grade .. job] = true
	end
end
local all = { "JunkRailgun", "GodRailgun", "WarlordScattergun", "GodLauncher" }
for id in mirrored do
	table.insert(all, id)
end
for _, id in all do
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
			-- On the roof and underneath, one with a mirror image stays on its foot, which is on its side.
			local staysOnFoot = mirrored[id] and math.abs(p.y) > 1
			assert(not staysOnFoot or roll == 0, `{id} on snap {snap} left its foot`)
			for _, side in { Vector3.zero, LEFT * 0.4, RIGHT * 0.4, TOP * 0.4, TOP * -0.4 } do
				local way = (frame.LookVector + side).Unit
				local shown = frame * Barrel.facing(block, frame.Position + way * 700)
				assert(
					staysOnFoot or shown.UpVector.Y > 0.9,
					`{id} on snap {snap}, turned {turn} times, doesn't stand upright`
				)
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
-- A crate film turns the new cannon on the roof past the side of the mech, right in front of the camera. It keeps the same side up,
-- so it never rolls over from one frame to the next.
local roof: any = {
	Name = "ForbiddenCannon",
	CFrame = CFrame.fromMatrix(Vector3.zero, TOP, LEFT),
	GetAttribute = function() end,
}
local function turnedTo(degrees: number, top: any): any
	local angle = math.rad(degrees)
	local way = Vector3.new(math.sin(angle), 0.1 * math.cos(angle * 3), -math.cos(angle))
	return Barrel.facing(roof, way * 700, top)
end
local ends = turnedTo(75).UpVector
assert(turnedTo(75, ends):ToObjectSpace(turnedTo(75)).UpVector.Y > 0.9999, "It ends with another side up")
for degrees = 76, 120 do
	local before, after = turnedTo(degrees - 1, ends), turnedTo(degrees, ends)
	assert(before:ToObjectSpace(after).UpVector.Y > 0.99, `The cannon rolls over at {degrees} degrees`)
end
-- A gun that points straight up has no upright.
assert(Barrel.roll("JunkRailgun", CFrame.Angles(math.pi / 2, 0, 0)) == 0)
assert(Barrel.roll("JunkCannon", CFrame.Angles(math.pi / 2, 0, 0)) == 0)

local kinds: { [string]: boolean } = {}
for _, job in MOUNTED do
	kinds[job] = true
end
for id, job in Parts.jobs do
	assert(Barrel.isMirrored(id) == (mirrored[id] == true), `Whether {id} has a mirror image`)
	if kinds[job] and not mirrored[id] then
		-- It looks the same upside down, so it hangs as its foot holds it.
		assert(Barrel.roll(id, CFrame.Angles(0, 0, math.pi)) == 0, `{id} left its foot`)
	end
end
for id in mirrored do
	-- Its script has to make the second model, or the game has nothing to show there.
	local script = fs.readFile(`models/parts/{id}.py`)
	assert(script:find("\nLEFT = True", 1, true), `{id} has no model for the left`)
	local scene = ShowpieceScenes[id]
	if not scene then
		assert(Parts.list[id].grade <= 6, `{id} has no effect`)
		continue
	end
	-- Its effect is mirrored too. A side can't be mirrored by turning it, so none of it may fly or shine to one.
	local left = ShowpieceKit.mirror(scene)
	for i, look in scene.air do
		assert(look.to ~= "Left" and look.to ~= "Right", `{id}: {look.name} flies to one side`)
		assert(left.air[i].at[1] == -look.at[1] and left.air[i].at[2] == look.at[2], `{id}: {look.name} on the left`)
	end
	for _, lamp in scene.lamps do
		assert(lamp.to ~= "Left" and lamp.to ~= "Right", `{id} shines to one side`)
	end
end
-- With the mirror on, the gun on one side is the mirror image of the gun on the other, however it is turned: also pointing
-- straight up or down, where neither has an upright. Its barrel and its top point the same way, but for left and right.
for _, id in all do
	for _, face in { 3, 4 } do
		for turn = 0, 3 do
			local at = { cell = { x = 3, y = 0, z = 0 }, face = face }
			local twin = assert(BuildEdit.mirrorSnap(at))
			local twinTurn, twinAt = BuildEdit.mirrorTurn(id, at, turn, twin)
			local function drawn(spot: MechLayout.Spot): CFrame
				local r, u, b = spot.right, spot.up, spot.back
				local frame = CFrame.new(0, 0, 0, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z)
				return frame * CFrame.Angles(0, 0, math.rad(Barrel.roll(id, frame)))
			end
			local one = drawn(MechLayout.gridSpot(id, at.cell, at.face, turn))
			local other = drawn(MechLayout.gridSpot(id, twinAt.cell, twinAt.face, twinTurn))
			for name, ways in { barrel = { one.LookVector, other.LookVector }, top = { one.UpVector, other.UpVector } } do
				local mirror = ways[1] * Vector3.new(-1, 1, 1)
				assert(
					(mirror - ways[2]).Magnitude < 1e-3,
					`{id} on face {face}, turned {turn} times: the twin's {name}`
				)
			end
		end
	end
end
print("ok: guns stand upright on both sides of a mech")
