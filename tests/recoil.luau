--!strict
-- How guns kick and how mechs rock and blow apart, as docs/DESIGN.md says under "How guns and hits look".
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Parts = require("../src/shared/Parts")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Recoil = luau.load(fs.readFile("src/shared/Recoil.luau"), {
	environment = {
		CFrame = CFrame,
		Vector3 = Vector3,
		require = function()
			return Parts
		end,
	},
})()

local function gunOf(id: string): Parts.Gun
	return assert(Parts.list[id].gun, id)
end
local function near(value: number, goal: number, within: number): boolean
	return math.abs(value - goal) <= within
end

-- A heavy shot, such as a Junk-Grade Rebar Rifle's, slides a 48-stud gun back 15% of its length and tips it up 5 degrees.
local back, climb = Recoil.kick(gunOf("JunkRailgun"), 48)
assert(near(back, 48 * 0.15, 0.01), `A Rebar Rifle kicked back {back} studs`)
assert(near(math.deg(climb), 5.2, 0.2), `A Rebar Rifle tipped up {math.deg(climb)} degrees`)
-- A light gun still kicks, but much less. No gun kicks further than 15% of its length, however heavy its shot.
local rivet = Recoil.kick(gunOf("JunkMachineGun"), 28)
assert(rivet > 0 and rivet / 28 < 0.15 / 2, `A Rivet Gun kicked back {rivet} studs`)
for id, part in Parts.list do
	if part.gun then
		local kick = Recoil.kick(part.gun, part.size[3])
		assert(kick <= part.size[3] * 0.15 + 1e-6, `{id} kicked back too far`)
	end
end
-- All pellets of a scattergun count as one shot.
local bolts = gunOf("JunkScattergun")
assert(Recoil.shotDamage(bolts) == 51 * 8)
-- Fists punch instead, and a repair beam doesn't kick.
assert(Recoil.kick(gunOf("JunkFist"), 20) == 0)
assert(Recoil.kick(gunOf("JunkRepairBeam"), 20) == 0)

-- A heavy hit, of 360 damage, rocks the starter mech 2.5 degrees, and a heavy shot rocks its own mech back 1.5. Heavier mechs rock less,
-- and nothing rocks further than 4 degrees.
assert(near(math.deg(Recoil.rock(360, Recoil.HIT_ROCK, 1)), 2.5, 1e-6))
assert(near(math.deg(Recoil.rock(360, Recoil.FIRE_ROCK, 1)), 1.5, 1e-6))
assert(Recoil.rock(360, Recoil.HIT_ROCK, 1.5) < Recoil.rock(360, Recoil.HIT_ROCK, 1))
assert(Recoil.rock(36, Recoil.HIT_ROCK, 1) < Recoil.rock(360, Recoil.HIT_ROCK, 1))
assert(near(math.deg(Recoil.rock(100000, Recoil.HIT_ROCK, 0.85)), 4, 1e-6))

-- The muzzle tips up in the world however the gun is mounted: upright, on its side as on the roof, or upside down. It never
-- goes to a side, and the gun slides back along its barrel.
for roll = 0, 270, 90 do
	for _, pitch in { -40, 0, 40 } do
		local shown = CFrame.Angles(0, 1, 0) * CFrame.Angles(math.rad(pitch), 0, math.rad(roll))
		local after = shown * Recoil.move(shown, 7, math.rad(5))
		local name = `A gun turned {roll} degrees that aims {pitch} up`
		assert(near(math.deg(math.asin(after.LookVector.Y)), pitch + 5, 0.01), `{name} doesn't tip its muzzle up`)
		assert(near(after.LookVector:Dot(CFrame.Angles(0, 1, 0).RightVector), 0, 1e-4), `{name} tips to a side`)
		assert((after.Position + shown.LookVector * 7).Magnitude < 1e-3, `{name} doesn't slide back`)
	end
end
-- One that aims straight up has no higher side, but still slides back.
local high = CFrame.Angles(math.pi / 2, 0, 0)
assert(near((high * Recoil.move(high, 7, 0.1)).Position.Y, -7, 1e-3), "A gun that aims straight up doesn't slide back")

-- An exploding mech blows apart: each part flies away from the middle and up, at least half as fast as the fastest.
local x, y, z = Recoil.scatter(10, 0, 1)
assert(near(x, 45, 1e-6) and near(y, 55, 1e-6) and z == 0, "A part on the right should fly right and up")
x, y, z = Recoil.scatter(0, -10, 0)
assert(near(z, -22.5, 1e-6) and near(y, 27.5, 1e-6) and x == 0, "The slowest part flies half as fast")
x, y, z = Recoil.scatter(0, 0, 0.5)
assert(x == 0 and z == 0 and y > 0, "A part in the very middle goes straight up")
-- Everything a mech still had flies, and so do the parts the lethal hit broke off a moment before. Parts lost earlier
-- in the fight stay where they lie. Only what was still attached has to break off first.
local flying = Recoil.flying({ true, false, false, true }, { 2 })
assert(flying[1] == true and flying[4] == true, "Attached parts should break off and fly")
assert(flying[2] == false, "A part the lethal hit broke off should fly too, without breaking off twice")
assert(flying[3] == nil, "A part lost earlier should stay where it lies")
print("ok: gun kick, rocking bodies, blowing apart")
