--!nocheck
-- Builds the new bay the way models/map/giant_bay.luau and models/map/dock.luau do in Studio, on a stand-in for the place,
-- and checks what docs/maps/giant-bay.md promises: the biggest mech, 330 studs in every direction, gets from its dock to
-- the lift without touching anything, turns around on the way, and always has ground under it.
local roblox = require("@lune/roblox")
local GiantBayKit = require("../.lune/giantBayKit")
local DockPlan = require("../src/shared/DockPlan")
local DomeShape = require("../src/server/DomeShape")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local MECH = 330
-- Distances from the middle of the arena, in studs.
local ARENA = GiantBayKit.plan.ARENA
local DOOR, DOCK, WALL = ARENA + 373, ARENA + 968, ARENA + 1278

for _, slot in { 1, 22 } do
	local turn, ring, dock, lock = GiantBayKit.build(slot)
	local solids = GiantBayKit.solids(turn, ring, dock, true)
	assert(#solids > 20, `Only {#solids} solid parts in bay {slot}`)

	-- Nothing stands in the room of the mech, from its dock to the end of the platform.
	local half = MECH / 2
	local turning = math.sqrt(2) * half
	for _, room in
		{
			{ "in its dock", -turning, turning, DOCK - turning, DOCK + turning },
			{ "on its way to the door", -turning, turning, DOOR, DOCK },
			{ "in the lane", -half * 2, half * 2, DOOR, DOOR + MECH + 20 },
			{ "through the door", -half - 5, half + 5, ARENA + 4, DOOR },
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

	-- There is ground everywhere between the wall behind the dock and the arena's side of the platform.
	for z = ARENA + 5, WALL - 5, 5 do
		for x = -180 + 1, 180 - 1, 10 do
			local isGround = false
			for _, solid in solids do
				isGround = isGround
					or (
						math.abs(solid.high.Y) < 0.05
						and x >= solid.low.X
						and x <= solid.high.X
						and z >= solid.low.Z
						and z <= solid.high.Z
					)
			end
			assert(isGround, `A hole in the floor of bay {slot} at {x}, {z}`)
		end
	end

	-- The modeled walls of the hall stand 30 studs in front of the plain ones, with a plinth 56 high. A pilot on foot stops in
	-- front of it at every wall, and still walks through the door to the lift. This bay has a wall at both ends.
	local forPilots = GiantBayKit.solids(CFrame.new(), ring, dock, false)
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

	-- Nothing gets out of the arena above or beside the window of the airlock, up to the top of the wall.
	local front = GiantBayKit.solids(turn, ring, dock, true)
	table.insert(front, GiantBayKit.boxOf(turn, lock.Forcefield))
	for x = -310, 310, 20 do
		for y = 3, 439, 4 do
			local isShut = false
			for _, solid in front do
				isShut = isShut
					or (
						solid.low.Z < ARENA + 20
						and solid.low.X <= x
						and solid.high.X >= x
						and solid.low.Y <= y
						and solid.high.Y >= y
					)
			end
			assert(isShut, `The arena's side of bay {slot} is open at {x}, {y} studs up`)
		end
	end
	-- The dome starts inside that wall, over the opening, or the biggest mech stands in it on the platform.
	for _, corner in DomeShape.corners(ARENA + 22) do
		assert(corner.y > 350 + 40, "The dome hangs in the airlock")
	end
	assert(DomeShape.corners(ARENA + 22)[1].y < 440, "There is a gap between the wall and the dome")

	-- The dock stands where the mech does, and the door closes the whole doorway once every leaf is down.
	local spot = turn:Inverse() * dock.MechSpot.CFrame.Position
	assert(math.abs(spot.X) < 0.1 and math.abs(spot.Z - DOCK) < 0.1, "The mech doesn't stand in the middle of its dock")
	local leaves = {}
	for _, part in lock:GetChildren() do
		if part.Name == "HangarDoor" or part.Name == "DoorLeaf" then
			table.insert(leaves, part)
			assert(part.Size.X >= 360, "A leaf of the door is narrower than the doorway")
			assert(part.CFrame.Position.Y - part.Size.Y / 2 >= 350 - 0.01, "A leaf hangs in the open doorway")
			assert(part.CFrame.Position.Y + part.Size.Y / 2 <= 440, "A leaf sticks out of the roof")
		end
	end
	local overlaps = 0
	for y = 0.25, 349.75, 0.5 do
		local shut = 0
		for _, part in leaves do
			local drop = DockPlan.leafDrop(part:GetAttribute("Leaf") or #leaves, #leaves, part.Size.Y, 1)
			if math.abs(part.CFrame.Position.Y - drop - y) <= part.Size.Y / 2 then
				shut += 1
			end
			assert(part.CFrame.Position.Y - drop - part.Size.Y / 2 >= -0.01, "A leaf goes into the floor")
		end
		assert(shut > 0, `The closed door has a gap at {y} studs`)
		overlaps += if shut > 1 then 1 else 0
	end
	-- Where two leaves only touch, light shines through, as it did in Studio on 2026-12-24.
	assert(overlaps >= #leaves - 1, "The leaves of the closed door don't overlap")
	-- From the hangar nobody sees over the top leaf, under the lintel at 350. In Studio there was a dark slot.
	table.sort(leaves, function(a, b)
		return a:GetAttribute("Leaf") < b:GetAttribute("Leaf")
	end)
	local lintel = nil
	for _, part in ring:GetDescendants() do
		lintel = if part.Name == "Lintel" then GiantBayKit.boxOf(turn, part) else lintel
	end
	local top = GiantBayKit.boxOf(turn, leaves[1])
	local edge = top.high.Y - DockPlan.leafDrop(1, #leaves, leaves[1].Size.Y, 1)
	local between = lintel.low.Z - top.high.Z
	assert(between >= 0, "The top leaf hangs inside the lintel")
	for _, away in { 60, 200, 595 } do
		local over = lintel.low.Y + (lintel.low.Y - 5) / away * between
		assert(over < edge, `A pilot {away} studs from the closed door sees {over - edge} studs over it`)
	end
end
print("ok: the biggest mech gets from its dock to the lift in the new bay, with ground under it all the way")
