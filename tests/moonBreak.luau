-- The moon of the crate film: it starts whole, comes apart without a jump, and no piece flies through the mech or the camera
-- behind it. The numbers are where the film puts them, in radii of the moon, seen from its middle with +z toward the mech.
local MoonBreak = require("../src/shared/MoonBreak")

assert(#MoonBreak.pieces >= 30, "Justin wants to see it break, so it needs many pieces")
-- The mech stands about two and a half radii in front of it.
local MECH, ROOM = 2.47, 0.35
for _, piece in MoonBreak.pieces do
	local reach = math.max(piece.rock.size[1], piece.rock.size[2], piece.rock.size[3]) / 2
	local x, y, z = MoonBreak.sample(piece, -1)
	local off = math.sqrt((x - piece.rest[1]) ^ 2 + (y - piece.rest[2]) ^ 2 + (z - piece.rest[3]) ^ 2)
	assert(off < 0.002, `{piece.name} is {off} out of its place while the moon is whole`)
	local lastX, lastY, lastZ = x, y, z
	local farthest = 0
	for step = 1, 8 * 60 do
		local time = step / 60 - 1
		local a, b, c, qx, qy, qz, qw = MoonBreak.sample(piece, time)
		local moved = math.sqrt((a - lastX) ^ 2 + (b - lastY) ^ 2 + (c - lastZ) ^ 2)
		assert(moved < 0.1, `{piece.name} jumps {moved} radii at {time} s`)
		assert(math.abs(qx * qx + qy * qy + qz * qz + qw * qw - 1) < 1e-6, `{piece.name} has a bad turn at {time} s`)
		local near = math.sqrt(a * a + b * b + (c - MECH) ^ 2) - reach
		assert(near > ROOM, `{piece.name} comes within {near} radii of the mech at {time} s`)
		farthest = math.max(farthest, math.sqrt(a * a + b * b + c * c))
		lastX, lastY, lastZ = a, b, c
	end
	assert(farthest > 1.2, `{piece.name} stays where it is while the moon breaks`)
end

print(`ok: {#MoonBreak.pieces} pieces of a moon that starts whole and flies apart around the mech`)
