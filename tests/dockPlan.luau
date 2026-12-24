-- The bridge, the walkways and the lift of a mech dock leave a mech its room, and take players where they lead. The numbers
-- come from docs/maps/dock-design.md: a mech is at most 120 studs wide, its way out is 128, and the walkways are 44 and
-- 80 studs up.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local DockPlan = require("../src/shared/DockPlan")
local MechLayout = require("../src/shared/MechLayout")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local MECH, WAY_OUT = 120, 128
local LOW, HIGH = 44, 80

assert(DockPlan.LOW == LOW and DockPlan.HIGH == HIGH, "The walkways are at hip and shoulder height")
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
assert(up(73, HIGH + 3, 0), "Beside the mech on the upper walkway")
assert(up(0, HIGH + 3, 73), "Behind the mech")
assert(up(0, HIGH + 3, -73), "On the bridge")
assert(up(-119, HIGH + 3, 40), "At the top of the stairs")
assert(up(100, HIGH + 3, 34), "Coming out of the lift")
assert(not up(73, LOW + 3, 0), "The lower walkway doesn't need the bridge")
assert(not up(95, 3, -91), "Neither does the pilot at the rig")
assert(not up(73, HIGH + 3, -300), "Nor someone in the air over the walkway of the hangar")

-- The lift stops level with the floors it serves: 1.4 studs is the car's own floor.
local FLOORS = { 1.4, LOW, HIGH }
for stop, floor in FLOORS do
	assert(math.abs(DockPlan.liftHeight(stop, stop, 0) + 1.4 - floor) < 0.05, `The lift misses floor {stop}`)
end
for from = 1, 3 do
	for to = 1, 3 do
		if from ~= to then
			local time = DockPlan.liftTime(from, to)
			assert(time > 1 and time < 6, `From {from} to {to} takes {time} seconds`)
			assert(DockPlan.liftHeight(from, to, 0) == DockPlan.STOPS[from], "It starts at its stop")
			assert(math.abs(DockPlan.liftHeight(from, to, time) - DockPlan.STOPS[to]) < 1e-9, "It arrives in time")
			assert(math.abs(DockPlan.liftHeight(from, to, time * 5) - DockPlan.STOPS[to]) < 1e-9, "And it stays there")
		end
	end
end

-- Justin's mech got stuck on a catwalk of its dock on 2026-12-24. Whatever the rules let a player build turns all the way
-- around in the middle of a dock without touching anything solid, and never fits between two solid things on the way.
local TURNS = math.sqrt(2) * MechLayout.MAX_SIZE / 2
-- A mech steps over anything lower.
local STEP = 14
-- How close a solid piece comes to the middle of the dock, seen from above.
local function nearest(low: Vector3, high: Vector3): number
	local x, z = math.max(low.X, -high.X, 0), math.max(low.Z, -high.Z, 0)
	return math.sqrt(x * x + z * z)
end
local through = 0
local function check(name: string, frame: CFrame, size: Vector3)
	if DockPlan.isInTheWay(frame, size) then
		through += 1
		return
	end
	local half = Vector3.new(0, 0, 0)
	for axis, way in { X = frame.RightVector, Y = frame.UpVector, Z = frame.LookVector } do
		local long = (size :: any)[axis] / 2
		half += Vector3.new(math.abs(way.X) * long, math.abs(way.Y) * long, math.abs(way.Z) * long)
	end
	local low, high = frame.Position - half, frame.Position + half
	assert(high.Y <= STEP or nearest(low, high) >= TURNS, `A mech that turns around catches on {name}`)
end

-- The old docks, which 31 of the 32 still are: every solid piece of one, as it stands in the game.
for _, part in serde.decode("json", fs.readFile("docs/maps/dock01.json")).dock.parts do
	if part.canCollide then
		local size = part.size
		check(part.path, CFrame.new(table.unpack(part.cf)), Vector3.new(size[1], size[2], size[3]))
	end
end
assert(through >= 4, `Only {through} pieces of the old dock's catwalks let a mech through`)

-- The new dock, by the sizes on its design page: walkways from 64 to 82 studs at both heights around three sides, their
-- railings, and the bridge with its gates. Its posts, the stairs, the lift, the rig and the desk stay solid.
local function piece(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number): (CFrame, Vector3)
	return CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vector3.new(x1 - x0, y1 - y0, z1 - z0)
end
for _, y in { LOW, HIGH } do
	for _, side in { -1, 1 } do
		local turn = CFrame.Angles(0, if side == 1 then 0 else math.pi, 0)
		for name, box in
			{
				walkway = { 64, y - 1, -44, 82, y, 44 },
				["inner railing"] = { 64, y, -44, 65, y + 5, 44 },
				["outer railing"] = { 81, y, -44, 82, y + 5, 44 },
				gate = { 64, y, -82, 65, y + 9, -64 },
				bridge = { 0, y - 1, -82, 64, y, -64 },
			}
		do
			local frame, size = piece(table.unpack(box))
			assert(DockPlan.isInTheWay(turn * frame, size), `A mech gets stuck on the {name} at {y}`)
		end
	end
	assert(DockPlan.isInTheWay(piece(-64, y - 1, 64, 64, y, 82)), "A mech gets stuck on the walkway behind it")
end
for name, box in
	{
		post = { 85.5, 0, -57, 98.5, 150, -43 },
		["foot of a post"] = { 81, 0, -62, 103, 5, -38 },
		spine = { 30, 0, 82, 50, 190, 104 },
		stairs = { -124, 0, 0, -114, 23, 34 },
		["top of the stairs"] = { -125, 21, -11, -101, 22, 0 },
		lift = { 102, 0, 22, 126, 110, 23 },
		rig = { 88, 0, -98, 102, 12, -84 },
		desk = { 81, 0, -68, 89, 10, -64 },
		floor = { -90, -1, -90, 90, 0, 90 },
	}
do
	assert(not DockPlan.isInTheWay(piece(table.unpack(box))), `A mech walks through the {name}`)
end
print("ok: the bridge clears the way out, the lift meets both walkways, and no mech gets stuck in a dock")
