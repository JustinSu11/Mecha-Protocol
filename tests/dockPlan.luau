-- The bridge, the walkways and the lift of a mech dock leave a mech its room, and take players where they lead. The numbers
-- come from docs/maps/giant-bay.md: a mech is at most 330 studs wide, its way out is 338, and the walkways are 80, 152 and
-- 224 studs up.
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local MECH, WAY_OUT = 330, 338
local LEVELS = { 80, 152, 224 }
local LOW, HIGH = LEVELS[1], LEVELS[3]

assert(table.concat(DockPlan.LEVELS, " ") == table.concat(LEVELS, " "), "The walkways are where the design has them")
assert(DockPlan.LOW == LOW and DockPlan.HIGH == HIGH, "The bridge belongs to the upper walkway")
assert(DockPlan.IN * 2 == WAY_OUT, "The walkways leave the way out free")
assert(DockPlan.IN == DockPlan.BRIDGE, "The two halves of the closed bridge meet, with no gap to step over")
assert(math.abs(DockPlan.FRONT) - 18 >= MECH / 2, "The closed bridge stays out of the mech's own space")

-- Where a point of a bridge half ends up on the ground. Closed, a half reaches from the walkway to the middle.
local function turned(side: number, x: number, z: number, open: number): (number, number)
	local angle = DockPlan.bridgeTurn(side, open)
	local hx, hz = side * DockPlan.HINGE_X, DockPlan.HINGE_Z
	local dx, dz = x - hx, z - hz
	-- The same turn as CFrame.Angles(0, angle, 0).
	return hx + dx * math.cos(angle) + dz * math.sin(angle), hz - dx * math.sin(angle) + dz * math.cos(angle)
end
for _, side in { -1, 1 } do
	for _, x in { DockPlan.IN, DockPlan.IN - DockPlan.BRIDGE } do
		for _, z in { DockPlan.FRONT, DockPlan.FRONT + 18 } do
			local sx, sz = turned(side, side * x, z, 0)
			assert(math.abs(sx - side * x) < 1e-6 and math.abs(sz - z) < 1e-6, "A closed bridge stands as it was built")
			local ox, oz = turned(side, side * x, z, 1)
			assert(side * ox >= WAY_OUT / 2 - 1e-6, `An open bridge stands in the way out, at {ox}`)
			assert(oz <= DockPlan.FRONT + 1e-6, "An open bridge points to the airlock")
			-- On its way it never sweeps through a docked mech.
			for step = 0, 20 do
				local mx, mz = turned(side, side * x, z, step / 20)
				assert(math.abs(mx) > MECH / 2 or math.abs(mz) > MECH / 2, "The bridge sweeps through the mech")
			end
		end
	end
end

-- The bridge closes for people up there, and for nobody else.
local function up(x: number, y: number, z: number): boolean
	return DockPlan.isUp(Vector3.new(x, y, z))
end
assert(up(178, HIGH + 3, 0), "Beside the mech on the upper walkway")
assert(up(0, HIGH + 3, 178), "Behind the mech")
assert(up(0, HIGH + 3, -178), "On the bridge")
assert(up(-224, HIGH + 3, 40), "At the top of the stairs")
assert(up(205, HIGH + 3, 34), "Coming out of the lift")
assert(not up(178, LEVELS[2] + 3, 0), "The middle walkway doesn't need the bridge")
assert(not up(178, LOW + 3, 0), "Nor does the lower one")
assert(not up(203, 3, -211), "Neither does the pilot at the rig")
assert(not up(178, HIGH + 3, -500), "Nor someone in the air over the lane")

-- It stays open for a mech on its way to the door, 595 studs from the middle, until the mech is clear of its tips.
local tips = math.abs(DockPlan.FRONT) + DockPlan.BRIDGE
assert(DockPlan.isNear(Vector3.new(0, 100, -tips - MECH / 2 + 5)), "The bridge closes on the back of a mech")
assert(not DockPlan.isNear(Vector3.new(0, 100, -595)), "The bridge waits for a mech in the airlock")

-- The lift stops level with the floors it serves: 1.4 studs is the car's own floor.
local FLOORS = { 1.4, table.unpack(LEVELS) }
for stop, floor in FLOORS do
	assert(math.abs(DockPlan.liftHeight(stop, stop, 0) + 1.4 - floor) < 0.05, `The lift misses floor {stop}`)
end
for from = 1, 4 do
	for to = 1, 4 do
		if from ~= to then
			local time = DockPlan.liftTime(from, to)
			assert(time > 1 and time < 6, `From {from} to {to} takes {time} seconds`)
			assert(DockPlan.liftHeight(from, to, 0) == DockPlan.STOPS[from], "It starts at its stop")
			assert(math.abs(DockPlan.liftHeight(from, to, time) - DockPlan.STOPS[to]) < 1e-9, "It arrives in time")
			assert(math.abs(DockPlan.liftHeight(from, to, time * 5) - DockPlan.STOPS[to]) < 1e-9, "And it stays there")
		end
	end
end

-- Justin's mech got stuck on a catwalk of its dock on 2026-12-24. A mech turns around its CPU, so a lopsided one swings
-- out of the middle, and in Studio the posts hooked one that turned before it drove out. So mechs go through every piece
-- of a dock, by the sizes on its design page. The shelves beside it stay solid. tests/giantBay.luau looks at the bay itself.
local function piece(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number): (CFrame, Vector3)
	return CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vector3.new(x1 - x0, y1 - y0, z1 - z0)
end
for name, size in
	{
		["lower walkway"] = { 169, 79, -149, 187, 80, 187 },
		["upper walkway"] = { 169, 223, -187, 187, 224, 187 },
		["walkway behind it"] = { -169, 223, 169, 169, 224, 187 },
		railing = { 186, 224, -187, 187, 229, 26 },
		gate = { 169, 224, -187, 170, 233, -169 },
		bridge = { 0, 223, -187, 169, 224, -169 },
		post = { 187, 0, -160, 207, 344, -139 },
		spine = { 30, 0, 187, 50, 384, 209 },
		stairs = { 219, 0, 0, 229, 23, 34 },
		lift = { 207, 0, 22, 231, 254, 23 },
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
print("ok: the bridge clears the way out, the lift meets every walkway, and no mech gets stuck in a dock")
