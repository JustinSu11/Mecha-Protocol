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

-- A glancing hit: only one edge of the other blade touches, far out on the spinning one.
local long = CFrame.new(52, 0, 0) * CFrame.Angles(0, math.rad(-90), 0)
local glancing = CFrame.new(46.681526, 0, -7.789875) * CFrame.Angles(0, math.rad(-100), 0)
local first = Contact.between(long, SIZE, glancing, SIZE)
local second = Contact.between(glancing, SIZE, long, SIZE)
assert((first - Vector3.new(68, 0, -2)).Magnitude < 0.1, `The edge touches at {first}`)
assert((first - second).Magnitude < 1e-3, "The order of the two blocks changed where they touch")

-- Another corner is close by here, but only one edge really touches.
local turned = CFrame.Angles(0, math.rad(-175), 0)
local edge = turned + (Vector3.new(68, 0, -2) - turned * Vector3.new(2, 0, -22))
for _, at in { Contact.between(long, SIZE, edge, SIZE), Contact.between(edge, SIZE, long, SIZE) } do
	assert((at - Vector3.new(68, 0, -2)).Magnitude < 0.1, `A corner close by moved the hit to {at}`)
end

-- Two blades that cross have no corner there.
local crossing = CFrame.new(60, 11, 0) * CFrame.Angles(math.rad(90), 0, 0)
local cross = Contact.between(blade, SIZE, crossing, SIZE)
assert(math.abs(cross.X - 60) < 4 and math.abs(cross.Y) <= 6.1, `Crossing blades touch at {cross}`)
assert((cross - Contact.between(crossing, SIZE, blade, SIZE)).Magnitude < 1e-3)

-- Two blocks face to face touch between their middles.
local face =
	Contact.between(CFrame.new(0, 0, 0), Vector3.new(10, 10, 10), CFrame.new(10, 0, 0), Vector3.new(10, 10, 10))
assert((face - Vector3.new(5, 0, 0)).Magnitude < 1e-3, `They touch at {face}`)
print("ok: spinning tips, glancing edges, crossing blades, a touch near the mount, and blocks face to face")
