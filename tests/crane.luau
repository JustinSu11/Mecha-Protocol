-- Mechs can drive under the wreck of every crane in the arena. The measurement runs on made-up ground here;
-- models/map/landmarks.luau runs the same one on the real terrain in Studio.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Crane = luau.load(fs.readFile("models/map/crane.luau"), {
	environment = { CFrame = CFrame, Vector3 = Vector3 },
})()

-- DESIGN.md lets a mech be 120 studs tall, and Danny's agent asked for 150 studs of room on the slopes (D112).
local MECH, ROOM = 120, 150
assert(Crane.HEADROOM >= ROOM and ROOM > MECH)

local function flat(height: number)
	return function()
		return height
	end
end

-- Made-up boxes first, so a broken measurement can't pass.
local sheet = { { size = Vector3.new(90, 8, 60), frame = CFrame.new(0, 232, 0) } }
assert(math.abs(Crane.clearance(sheet, flat(0), 5) - 228) < 0.01, "The bottom of the box counts, not its middle")
-- Danny's agent found a hill of 265 studs through a wreck that started at 228.
assert(math.abs(Crane.clearance(sheet, flat(265), 5) + 37) < 0.01, "A wreck inside a hill has less than no room")
local function corner(x: number, z: number)
	return if x > 40 and z > 25 then 200 else 0
end
assert(math.abs(Crane.clearance(sheet, corner, 5) - 28) < 0.01, "A hill under one corner counts")
local turned = { { size = Vector3.new(100, 10, 10), frame = CFrame.new(0, 200, 0) * CFrame.Angles(0, 0, math.pi / 2) } }
assert(math.abs(Crane.clearance(turned, flat(0), 5) - 150) < 0.01, "A box that hangs on its end reaches lower")

-- The widest mech stands on the highest ground under it, so a hill beside the wreck lifts it into the wreck. A mech can
-- be 120 studs wide, so a hill 50 studs away counts and one 150 studs away doesn't.
local function hill(from: number)
	return function(x: number)
		return if x > 45 + from then 100 else 0
	end
end
assert(Crane.clearance(sheet, hill(50), 5) > 200, "The hill isn't under the wreck itself")
assert(math.abs(Crane.clearance(sheet, Crane.under(hill(50)), 5) - 128) < 0.01, "A wide mech stands on the hill")
assert(Crane.clearance(sheet, Crane.under(hill(150)), 5) > 200, "A mech can't reach a hill that far away")
assert(Crane.WIDE_ROOM > MECH, "The widest mech has to fit under a wreck too")

-- However the wreck swings, there is room under it on level ground, and it stays below the jib.
local least = math.huge
for x = -0.25, 0.25, 0.125 do
	for z = -0.25, 0.25, 0.125 do
		for y = 0, 3, 0.5 do
			local load = Crane.load(CFrame.Angles(x, y, z))
			least = math.min(least, (Crane.clearance(load, flat(0), 10)))
			for _, box in load do
				for _, side in { -1, 1 } do
					for _, up in { -1, 1 } do
						for _, deep in { -1, 1 } do
							local at = box.frame * (box.size / 2 * Vector3.new(side, up, deep))
							assert(at.Y < Crane.MAST - 6, "The wreck hangs into the jib")
						end
					end
				end
			end
		end
	end
end
assert(least >= ROOM, `Only {least} studs of room under a wreck on level ground`)
assert(Crane.clearance({ Crane.COUNTERWEIGHT }, flat(0), 5) >= ROOM, "The counterweight hangs too low")

print(`ok: cranes leave {math.floor(least)} studs under their wrecks on level ground, and hills under them count`)
