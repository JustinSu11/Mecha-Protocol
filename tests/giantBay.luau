--!nocheck
-- Builds a bay and the yard the way the scripts in models/map do in Studio, on a stand-in for the place, and checks what
-- docs/maps/giant-bay.md promises: the biggest mech, 330 studs in every direction, gets from its dock through its gate to its
-- waiting place in the yard without touching anything, turns around on the way, and always has ground under it.
local roblox = require("@lune/roblox")
local GiantBayKit = require("../.lune/giantBayKit")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local MECH = 330
-- Distances from the middle of the yard, in studs: the end of the yard, the doorway of the hall, a dock, the outer wall and a
-- waiting place.
local ARENA, DOOR, DOCK, WALL, WAIT = 3202, 3575, 4170, 4480, 2300

for _, slot in { 1, 22 } do
	local turn, ring, dock, lock = GiantBayKit.build(slot)
	-- Most of the yard is far from this bay.
	local function near(forMechs: boolean)
		local found = {}
		for _, solid in GiantBayKit.solids(turn, ring, dock, forMechs) do
			if solid.high.Z > WAIT - 250 and solid.low.X < 450 and solid.high.X > -450 then
				table.insert(found, solid)
			end
		end
		return found
	end
	local solids = near(true)
	assert(#solids > 20, `Only {#solids} solid parts in bay {slot}`)

	-- Nothing stands in the room of the mech, from its dock to its waiting place.
	local half = MECH / 2
	local turning = math.sqrt(2) * half
	for _, room in
		{
			{ "in its dock", -turning, turning, DOCK - turning, DOCK + turning },
			{ "on its way to the door", -turning, turning, DOOR, DOCK },
			{ "in the lane", -half * 2, half * 2, DOOR, DOOR + MECH + 20 },
			-- The frame of the gate stands 50 studs out into the yard, and is as wide open as the gate.
			{ "through the gate", -half - 5, half + 5, ARENA - 50, DOOR },
			{ "in the yard", -turning, turning, WAIT, ARENA - 50 },
			{ "at its waiting place", -turning, turning, WAIT - turning, WAIT + turning },
		}
	do
		local where, x0, x1, z0, z1 = table.unpack(room)
		for _, solid in solids do
			local isClear = solid.high.Y <= 1
				or solid.low.Y >= MECH + 5
				or solid.high.X <= x0 + 0.01
				or solid.low.X >= x1 - 0.01
				or solid.high.Z <= z0 + 0.01
				or solid.low.Z >= z1 - 0.01
			assert(isClear, `The biggest mech hits {solid.name} {where}, in bay {slot}`)
		end
	end

	-- There is ground everywhere between the wall behind the dock and the far side of the waiting place.
	local floors = {}
	for _, solid in solids do
		if math.abs(solid.high.Y) < 0.05 and solid.low.X < 180 and solid.high.X > -180 then
			table.insert(floors, solid.part)
		end
	end
	for z = WAIT - 180 + 2, WALL - 5, 5 do
		for x = -180 + 1, 180 - 1, 10 do
			local isGround = false
			for _, part in floors do
				isGround = isGround or GiantBayKit.holds(part, turn * Vector3.new(x, -0.1, z))
			end
			assert(isGround, `A hole in the floor of bay {slot} at {x}, {z}`)
		end
	end

	-- The modeled walls of the hall stand 30 studs in front of the plain ones, with a plinth 56 high. A pilot on foot stops in
	-- front of it at every wall, and still walks through the gate into the yard. This bay has a wall at both ends.
	local forPilots = near(false)
	local function isSolid(x: number, y: number, z: number): boolean
		for _, box in forPilots do
			local at, size = box.part.CFrame:PointToObjectSpace(turn * Vector3.new(x, y, z)), box.part.Size / 2
			if math.abs(at.X) < size.X and math.abs(at.Y) < size.Y and math.abs(at.Z) < size.Z then
				return true
			end
		end
		return false
	end
	for _, y in { 3, 30, 54 } do
		for _, into in { 2, 15, 28 } do
			for x = 200, 340, 35 do
				assert(
					isSolid(x, y, DOOR + into) and isSolid(-x, y, DOOR + into),
					`Pilots get into the door's wall at {x}`
				)
				assert(
					isSolid(x, y, WALL - into) and isSolid(-x, y, WALL - into),
					`Pilots get into the outer wall at {x}`
				)
			end
			for z = DOOR + 50, WALL - 50, 60 do
				local edge = z * math.tan(math.rad(GiantBayKit.plan.STEP / 2)) - 5 - into
				assert(isSolid(edge, y, z) and isSolid(-edge, y, z), `Pilots get into the end wall at {z}`)
			end
			assert(not isSolid(0, y, DOOR + into) and not isSolid(170, y, DOOR + into), "Pilots can't leave the hall")
		end
	end

	-- The yard sees a wall up to the roof with the open gate in it, 360 studs wide and 350 high.
	for x = -310, 310, 20 do
		for y = 3, 439, 4 do
			local isShut = false
			for _, solid in solids do
				isShut = isShut
					or (
						solid.high.Z > ARENA + 1
						and solid.low.Z < ARENA + 20
						and solid.low.X <= x
						and solid.high.X >= x
						and solid.low.Y <= y
						and solid.high.Y >= y
					)
			end
			local isGate = math.abs(x) < 180 and y < 350
			assert(isShut ~= isGate, `The wall of the yard at bay {slot} is wrong at {x}, {y} studs up`)
		end
	end

	-- What is left of the airlock is an unseen mark of a waiting place on the yard's floor, straight ahead of the dock. The code
	-- tells it from an airlock by the missing door, and nothing in the yard may bump into it.
	local left = lock:GetChildren()
	assert(#left == 1 and left[1].Name == "Platform", `The airlock of bay {slot} still has {#left} things in it`)
	local mark = lock.Platform
	local place = turn:ToObjectSpace(mark.CFrame)
	assert((place.Position - Vector3.new(0, -3, WAIT)).Magnitude < 0.1, `The waiting place lies at {place.Position}`)
	assert(place.LookVector.Z < -0.999, "The waiting place doesn't look at the middle of the yard")
	assert((mark.Size - Vector3.new(136, 6, 136)).Magnitude < 0.01, "The waiting place has another size")
	assert(mark.Anchored and mark.Transparency == 1 and not mark.CastShadow, "The waiting place can be seen")
	assert(not (mark.CanCollide or mark.CanTouch or mark.CanQuery), "Something can bump into the waiting place")

	-- The dock stands where the mech does.
	local spot = turn:Inverse() * dock.MechSpot.CFrame.Position
	assert(math.abs(spot.X) < 0.1 and math.abs(spot.Z - DOCK) < 0.1, "The mech doesn't stand in the middle of its dock")
end
print("ok: the biggest mech gets from its dock through the gate to its waiting place, with ground under it all the way")
