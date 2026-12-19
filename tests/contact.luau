-- Finds where blocks touch with the real code. Roblox's own types are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Damage = require("../src/shared/Damage")
local Parts = require("../src/shared/Parts")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Contact = luau.load(fs.readFile("src/server/Contact.luau"), { environment = { Vector3 = Vector3 } })()

-- A blade 52 studs out on a mech that spins at 0.45 radians a second hits a standing blade with its tip.
local SIZE = Vector3.new(4, 12, 44)
local blade = CFrame.new(52, 0, 0) * CFrame.Angles(0, math.rad(90), 0)
local standing = CFrame.new(72, 0, -24)
for _, at in { Contact.between(blade, SIZE, standing, SIZE), Contact.between(standing, SIZE, blade, SIZE) } do
	assert(at.X > 69.9 and at.X < 74.1 and math.abs(at.Z + 2) < 0.1, `They touch at the tip, not at {at}`)
	local toward = (standing.Position - blade.Position).Unit
	local speed = Vector3.new(0, 0.45, 0):Cross(at):Dot(toward)
	assert(speed > 23 and speed < 26, `The tip moves in at {speed}`)
	local _, struck = Damage.clash(Parts.list.JunkBlade, Parts.list.JunkBlade, speed, 0, 1, 1)
	assert(struck > 0, "A spinning tip should cut")
end
-- Close to the middle of the mech the same blade is slow, so a touch there is still a bump.
local inner = CFrame.new(32, 0, -24)
local near = Contact.between(blade, SIZE, inner, SIZE)
assert(near.X < 34.1 and Vector3.new(0, 0.45, 0):Cross(near).Magnitude < 20, `They touch near the mount, not at {near}`)

-- Two blocks face to face touch between their middles.
local face =
	Contact.between(CFrame.new(0, 0, 0), Vector3.new(10, 10, 10), CFrame.new(10, 0, 0), Vector3.new(10, 10, 10))
assert((face - Vector3.new(5, 0, 0)).Magnitude < 1e-3, `They touch at {face}`)
print("ok: the tip of a spinning blade, a touch near its mount, and two blocks face to face")
