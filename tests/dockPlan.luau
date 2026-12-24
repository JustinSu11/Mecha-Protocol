-- The lift of a mech dock takes a pilot up to the head of any mech, small or big, and never touches one. Justin asked for a
-- lift like MechWarrior 5's in place of the walkways on 2026-12-24. The numbers are on docs/maps/giant-bay.md.
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- The biggest mech and the way out of the bay, in studs.
local MECH, WAY_OUT = 330, 360
-- The tower is 44 studs wide, and turned towards the middle of the dock.
local TOWER = 44
local PILOT = 5

local tower = CFrame.lookAt(Vector3.new(DockPlan.LIFT_X, 0, DockPlan.LIFT_Z), Vector3.new(0, 0, 0))
for _, x in { -TOWER / 2, TOWER / 2 } do
	for _, z in { -TOWER / 2, TOWER / 2 } do
		assert((tower * Vector3.new(x, 0, z)).X > WAY_OUT / 2, "The tower stands in the way out")
	end
end

-- The closest that the platform, railings included, gets to a mech that wide and deep.
local function room(reach: number, width: number, depth: number): number
	local closest = math.huge
	for x = -DockPlan.LIFT_HALF, DockPlan.LIFT_HALF, 3 do
		for z = -DockPlan.LIFT_HALF, DockPlan.LIFT_HALF, 3 do
			local at = tower * Vector3.new(x, 0, z - reach)
			local besideX, besideZ = math.max(math.abs(at.X) - width / 2, 0), math.max(math.abs(at.Z) - depth / 2, 0)
			closest = math.min(closest, math.sqrt(besideX ^ 2 + besideZ ^ 2))
		end
	end
	return closest
end

for _, size in
	{
		{ 20, 30, 20 },
		{ 58, 110, 80 },
		{ 80, 110, 58 },
		{ 120, 120, 120 },
		{ 330, 50, 330 },
		{ 330, 200, 60 },
		{ 60, 200, 330 },
		{ 304, 330, 80 },
		{ 330, 330, 330 },
	}
do
	local width, tall, depth = table.unpack(size)
	local name = `{width} x {tall} x {depth}`
	local height, reach = DockPlan.liftStop(width, tall, depth)
	local floor = height + DockPlan.LIFT_FLOOR
	-- The pilot stands at the top of the mech, not over it or far below.
	local eyes = floor + PILOT
	assert(eyes <= tall + 6 and eyes > tall - 25, `The lift stops at {floor} for a mech of {name}`)
	local close = room(reach, width, depth)
	assert(close > 8, `The platform is {close} studs from a mech of {name}`)
	assert(close < 50, `The pilot is {close} studs away from a mech of {name}`)

	local time = DockPlan.liftTime(height, reach)
	assert(time > 1 and time < 7, `The lift takes {time} seconds for a mech of {name}`)
	local y, out = DockPlan.liftAt(height, reach, true, 0)
	assert(y == 0 and out == 0, "It starts on the ground")
	y, out = DockPlan.liftAt(height, reach, true, time * 3)
	assert(math.abs(y - height) < 1e-6 and math.abs(out - reach) < 1e-6, "It arrives and stays there")
	y, out = DockPlan.liftAt(height, reach, false, time * 3)
	assert(y == 0 and out == 0, "It comes back to the ground")
	for step = 0, 40 do
		y, out = DockPlan.liftAt(height, reach, true, time * step / 40)
		assert(y >= 0 and y <= height + 1e-6 and out >= 0 and out <= reach + 1e-6, "It goes past its stop")
		-- Pilots stand at the rig and the desk next to it, and the tower is closed for 8 studs.
		assert(out == 0 or y >= 7, `The platform slides out {y} studs above the ground, with a mech of {name}`)
		local downY, downOut = DockPlan.liftAt(height, reach, false, time * (1 - step / 40))
		assert(math.abs(downY - y) < 1e-6 and math.abs(downOut - out) < 1e-6, "It takes another way down than up")
	end
end

-- It waits on the ground until a mech has driven out: its back is 165 studs behind its middle.
assert(DockPlan.isNear(Vector3.new(0, 100, 0)) and DockPlan.isNear(Vector3.new(30, 100, -MECH / 2 - 100)))
assert(not DockPlan.isNear(Vector3.new(0, 100, -595)), "The lift waits for a mech in the airlock")
assert(not DockPlan.isNear(Vector3.new(820, 100, 0)), "The lift looks at the mech of the next bay")

-- Justin's mech got stuck on a catwalk of its dock on 2026-12-24. A mech turns around its CPU, so a lopsided one swings
-- out of the middle, and in Studio the posts hooked one that turned before it drove out. So mechs go through every piece
-- of a dock, by the sizes on its design page. The shelves beside it stay solid. tests/giantBay.luau looks at the bay itself.
local function piece(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number): (CFrame, Vector3)
	return CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vector3.new(x1 - x0, y1 - y0, z1 - z0)
end
for name, size in
	{
		tower = { 193, 0, -172, 237, 352, -128 },
		["the lift's post"] = { 193, 0, -172, 198, 352, -167 },
		platform = { 50, 90, -50, 68, 99, -32 },
		spine = { 30, 0, 187, 50, 384, 209 },
		rig = { 196, 0, -218, 210, 12, -204 },
		desk = { 208, 0, -206, 225, 6, -189 },
	}
do
	local frame, extents = piece(table.unpack(size))
	for _, turn in { 0, math.pi } do
		assert(DockPlan.isInTheWay(CFrame.Angles(0, turn, 0) * frame, extents), `A mech gets stuck on the {name}`)
	end
end
assert(not DockPlan.isInTheWay(piece(255, 0, 215, 395, 126, 285)), "A mech walks through the shelves beside its dock")
print("ok: the lift takes a pilot to the head of any mech, and no mech gets stuck in a dock")
