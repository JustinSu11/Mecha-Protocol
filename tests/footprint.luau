-- Lays footprints on flat ground and on slopes with the real code.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Footprint = luau.load(fs.readFile("src/shared/Footprint.luau"), {
	environment = { CFrame = CFrame, Vector3 = Vector3 },
})()

local ground = Vector3.new(120, 14, -60)
for _, tilt in { 0, 15, 45 } do
	for turn = 0, 330, 30 do
		local normal = CFrame.Angles(math.rad(tilt), 0, 0).UpVector
		local forward = CFrame.Angles(0, math.rad(turn), 0).LookVector
		local frame = Footprint.frame(ground, normal, forward)
		assert((-frame.LookVector - normal).Magnitude < 1e-3, `A print isn't flat on a slope of {tilt} degrees`)
		local off = (frame.Position - ground):Dot(normal)
		assert(off > 0 and off < 0.5, `A print is {off} studs off the ground`)
		assert(frame.UpVector:Dot(forward) > 0.7, `A print points away from the foot at {turn} degrees`)
	end
end
-- A foot that points straight into the ground has no direction, but its print still has to lie flat.
local odd = Footprint.frame(ground, Vector3.yAxis, -Vector3.yAxis)
assert((-odd.LookVector - Vector3.yAxis).Magnitude < 1e-3, "A print without a direction isn't flat")
print("ok: footprints lie flat on the ground and point where the foot does")
