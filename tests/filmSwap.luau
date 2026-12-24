--!strict
-- The part a player won goes on a film copy of their mech in place of the weapon of its type on the right, without ever
-- taking a part that moves the mech.
local FilmSwap = require("../src/shared/FilmSwap")

local function box(id: string, x: number, y: number, z: number): FilmSwap.Box
	return { id = id, x = x, y = y, z = z, wide = 12, high = 12, deep = 36 }
end

local function check(boxes: { FilmSwap.Box }, id: string, wanted: number?, isReplaced: boolean)
	local index, replaces = FilmSwap.choose(boxes, id)
	assert(index == wanted, `{id} went to {index}, not {wanted}`)
	assert(replaces == isReplaced, `{id} replaces: {replaces}`)
end

-- Of two mirrored cannons, the one on the mech's right. Of two on the right, the outer one.
local mech = {
	box("ColossusLeg", 30, -30, 0),
	box("ColossusCannon", -35, 40, 0),
	box("ColossusCannon", 35, 40, 0),
	box("ColossusCannon", 45, 40, 0),
	box("ColossusLauncher", 45, -20, 0),
}
check(mech, "ForbiddenCannon", 4, true)
-- A higher one of the same type wins over the one on the right.
check({ box("JunkCannon", 35, 0, 0), box("JunkCannon", -35, 20, 0) }, "ForbiddenCannon", 2, true)
-- Without one of its type, the biggest weapon goes.
local big = box("JunkFist", -40, 0, 0)
big.high = 76
check({ box("JunkCannon", 35, 20, 0), big, box("JunkLeg", 20, -40, 0) }, "ForbiddenRailgun", 2, true)
-- Without any weapon, it sits on the highest body block near the middle.
check({
	box("JunkLeg", 0, -40, 0),
	box("LightJunkCube", 0, 0, 0),
	box("LightJunkCube", 0, 10, 0),
	box("LightJunkCube", 50, 30, 0),
}, "ForbiddenCannon", 3, false)
-- Parts that move the mech never make way.
check(mech, "ForbiddenLeg", nil, false)
print("filmSwap: ok")
