--!nocheck
-- The whole new hangar, as models/map/giant_ring.luau and giant_outside.luau build it out of the old one, which had its middle
-- somewhere else: the ring around the yard has 32 gates and is closed everywhere else, the biggest mech walks all the way around in
-- the lane with ground under it, nothing of the old scenery stands in the hangar, nothing reaches into the arenas, and what pilots
-- use on foot, the elevator and the spectators' gallery, can be reached and is in no mech's way.
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local GiantBayKit = require("../.lune/giantBayKit")
local CFrame, Vector3, Instance = roblox.CFrame, roblox.Vector3, roblox.Instance

local MECH = 330
-- Distances from the middle of the hangar, in studs: the wall of the yard, the two sides of the lane, a dock and the end of the
-- hall. The ground outside ends at 5,900, and the arenas start at 5,980.
local ARENA = 3202
local INNER, OUTER, DOCK, HALL = ARENA + 373, ARENA + 734, ARENA + 968, ARENA + 1294
local FAR, ARENAS = 5900, 5980
local ROOF = 452
-- The bays of the old ring stood this many degrees apart.
local OLD_STEP = 11.25

-- Stand-ins for what the place had on 2026-12-24: where, how big, and in the axes of which bay.
local old = {}
local function put(parent, name: string, slot: number, x0, y0, z0, x1, y1, z1)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	part.CFrame = CFrame.Angles(0, math.rad((slot - 1) * OLD_STEP), 0)
		* CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	part.Parent = parent
	table.insert(old, part)
	return part
end
local function group(name: string, parent)
	local made = Instance.new("Model")
	made.Name = name
	made.Parent = parent
	return made
end
local SMELTERS = { 3, 5, 6, 8, 11, 12, 15, 17, 20, 22, 23, 25, 26, 28, 29 }
local elevator, elevatorStop, gallery, galleryStop, start
local yard, cleared = GiantBayKit.whole(function(place)
	local ring, perimeter, foundry = place.HangarRing, group("Perimeter", place), group("Distant foundry", place)
	for slot = 1, 32 do
		local fence = group(string.format("Fence%02d", slot), perimeter)
		put(fence, "Fence post", slot, -2, 224, 3212, 2, 266, 3216)
		put(fence, "Wire", slot, -318, 240, 3213, 318, 242, 3215)
		put(fence, "Fence post", slot, -2, 224, 3714, 2, 266, 3718)
		put(fence, "Wire", slot, -367, 249, 3715, 367, 251, 3717)
		local works = group(string.format("PowerWorks%02d", slot), perimeter)
		put(works, "Exhaust", slot, 139, 236, 3256, 209, 245, 3330)
		put(works, "Service pipe", slot, 107, 236, 3356, 115, 243, 3736)
	end
	for index = 1, 8 do
		put(group(`Watch0{index}`, perimeter), "Grating", 4 * index - 1, -65, 236, 3219, 65, 486, 3304)
	end
	for _, number in SMELTERS do
		local building = group(string.format("Smelter%02d", number), foundry)
		-- The bay that it stood behind.
		local slot = number + 1
		put(building, "Mill", slot, -242, -50, 3960, 244, 405, 4224)
		put(building, "Smokestack", slot, -160, 245, 4060, -120, 780, 4100)
	end
	elevator = put(group("Elevator", place), "Crown", 1, 148, 0, 3560, 192, 32, 3588)
	elevatorStop = put(ring.TravelStops, "Elevator", 1, 164, 0, 3542, 176, 0.1, 3554)
	gallery = put(group("SpectatorSeats", ring), "Backplane", 1, 103, 0, 3356, 179, 19, 3357)
	galleryStop = put(ring.TravelStops, "Spectator area", 1, 131.5, 0, 3388, 143.5, 0.1, 3400)
	start = put(nil, "WalkthroughStart", 1, -3.5, 0, 3407.5, 3.5, 0.2, 3414.5)
	return start
end)
local ring = yard.HangarRing

-- How far something is from the middle of the hangar, seen from above.
local middle = GiantBayKit.turn(1).Position
local function farOut(at: Vector3): number
	return math.sqrt((at.X - middle.X) ^ 2 + (at.Z - middle.Z) ^ 2)
end

-- tests/giantYard.luau looks at the yard.
local solids = {}
for _, part in ring:GetDescendants() do
	if part:IsA("BasePart") and part.CanCollide and not part:IsDescendantOf(ring.Yard) then
		table.insert(solids, part)
	end
end
assert(#solids > 32 * 20, `Only {#solids} solid parts`)

-- From the middle of the yard, the ring is a wall up to the roof, with one opening of 360 x 350 studs for each bay.
local openings, closed = {}, {}
for _, part in solids do
	local at, size = part.CFrame.Position, part.Size
	-- The side that the yard sees.
	local front = part.CFrame * Vector3.new(0, 0, -size.Z / 2)
	if farOut(front) < ARENA + 50 and at.Y > 0 and size.Y > 80 then
		table.insert(closed, part)
	end
end
-- Devices load 3,328 studs around their player, and the far side of the ring is up to 9,000 away.
local function isAlwaysThere(item): boolean
	while item and item ~= yard do
		if item:IsA("Model") and item.ModelStreamingMode == roblox.Enum.ModelStreamingMode.Persistent then
			return true
		end
		item = item.Parent
	end
	return false
end
for _, part in closed do
	assert(isAlwaysThere(part), `{part:GetFullName()} is missing for a player on the far side of the yard`)
end
assert(isAlwaysThere(yard["Distant foundry"].Smelter03.Mill), "The foundry is missing from the middle of the yard")
for step = 0, 360 * 20 - 1 do
	local way = CFrame.Angles(0, math.rad(step / 20 + 0.013), 0).LookVector * -1
	-- A bay reaches 5.6 degrees to each side.
	local ahead = {}
	for _, part in closed do
		if (part.CFrame.Position - middle):Dot(way) > ARENA * 0.98 then
			table.insert(ahead, part)
		end
	end
	for _, y in { 5, 345, 355, 435 } do
		local isClosed = false
		for _, part in ahead do
			local from = part.CFrame:PointToObjectSpace(middle + Vector3.new(0, y, 0))
			local line = part.CFrame:VectorToObjectSpace(way)
			local reach = (-part.Size.Z / 2 - from.Z) / line.Z
			local x = from.X + line.X * reach
			isClosed = isClosed
				or (
					reach > ARENA - 40
					and math.abs(x) <= part.Size.X / 2 + 0.05
					and math.abs(from.Y) <= part.Size.Y / 2 + 0.05
				)
		end
		if not isClosed then
			assert(y < 350, `The ring is open {y} studs up at {step / 20} degrees`)
			openings[y] = (openings[y] or 0) + 1
		end
	end
end
-- 360 studs are 6.435 degrees of a ring at 3,202 studs.
local wide = math.deg(2 * math.atan(180 / ARENA)) * 20 * 32
for _, y in { 5, 345 } do
	assert(math.abs(openings[y] / wide - 1) < 0.02, `The openings add up to {openings[y]}, not {wide}`)
end

for slot = 1, 32 do
	-- Half a bay to each side of its middle, in steps small enough that every spot of the lane gets looked at.
	for _, turned in { -0.5, -0.25, 0, 0.25, 0.5 } do
		local axes = GiantBayKit.turn(slot, turned)
		-- The lane has a corner between two bays, where its middle is a little further out.
		local lane = (INNER + OUTER) / 2 / math.cos(math.rad(turned * 11.25))
		local floors = {}
		local here = axes * Vector3.new(0, 0, lane)
		for _, part in solids do
			local reach = part.Size.Magnitude / 2 + 300
			if math.abs(part.CFrame.X - here.X) > reach or math.abs(part.CFrame.Z - here.Z) > reach then
				continue
			end
			local box = GiantBayKit.boxOf(axes, part)
			-- Mechs go through the plinths of the walls.
			local isAhead = box.high.Z > INNER and box.low.Z < OUTER and math.abs(box.low.X + box.high.X) < 900
			if isAhead and part.Name ~= DockPlan.WALL_FOOT then
				local isClear = box.high.Y <= 1
					or box.low.Y >= MECH + 5
					or box.low.X >= 100
					or box.high.X <= -100
					or box.low.Z >= lane + MECH / 2
					or box.high.Z <= lane - MECH / 2
				assert(isClear, `The biggest mech hits {box.name} in the lane at bay {slot + turned}`)
				if math.abs(box.high.Y) < 0.05 then
					table.insert(floors, part)
				end
			end
		end
		for z = INNER + 5, OUTER, 40 do
			local hasGround = false
			for _, part in floors do
				local at = part.CFrame:PointToObjectSpace(axes * Vector3.new(0, 0, z))
				local size = part.Size / 2
				hasGround = hasGround
					or (part:IsA("WedgePart") or math.max(math.abs(at.X) - size.X, math.abs(at.Z) - size.Z) < 0.1)
			end
			assert(hasGround, `A hole in the lane at bay {slot + turned}, {z}`)
		end
	end
end

-- Behind the ring lies flat ground, a little lower than the floors, as far as 5,900 studs out. It starts under the hall, so there is
-- no gap, and doesn't lie under the yard. No piece is longer than Roblox allows.
local grounds = ring.OuterGround:GetChildren()
for _, plate in grounds do
	local size = plate.Size
	assert(math.max(size.X, size.Z) <= 2048, `A piece of ground is {size.X} x {size.Z} studs`)
	local top = plate.CFrame.Position.Y + size.Y / 2
	assert(top < -4 and top > -20, `A piece of ground lies at {top}`)
end
for degrees = 0.1, 360, 0.9 do
	local way = GiantBayKit.turn(1, degrees / 11.25)
	local ahead = {}
	for _, plate in grounds do
		if plate.CFrame.LookVector:Dot(way.LookVector) > 0.98 then
			table.insert(ahead, plate)
		end
	end
	for far = ARENA, FAR - 1, 60 do
		local covers = 0
		for _, plate in ahead do
			local at = plate.CFrame:PointToObjectSpace(way * Vector3.new(0, 0, far))
			covers += if math.abs(at.X) <= plate.Size.X / 2 and math.abs(at.Z) <= plate.Size.Z / 2 then 1 else 0
		end
		if far > HALL - 10 then
			assert(covers > 0, `No ground {far} studs out at {degrees} degrees`)
		elseif far < DOCK then
			assert(covers == 0, `Ground lies under the hangar at {degrees} degrees, {far}`)
		end
	end
end

-- The scenery stands on the roof or behind the walls.
local function corners(part): { Vector3 }
	local found, half = {}, part.Size / 2
	for _, x in { -1, 0, 1 } do
		for _, y in { -1, 1 } do
			for _, z in { -1, 0, 1 } do
				table.insert(found, part.CFrame * Vector3.new(x * half.X, y * half.Y, z * half.Z))
			end
		end
	end
	return found
end
-- Nothing of the hangar reaches into the arenas, and the foundry stands on its own ground.
for _, part in yard:GetDescendants() do
	if part:IsA("BasePart") then
		for _, corner in corners(part) do
			assert(farOut(corner) < ARENAS, `{part:GetFullName()} reaches {farOut(corner)} studs out`)
		end
	end
end
local buildings = yard["Distant foundry"]:GetChildren()
for _, building in buildings do
	for _, corner in corners(building.Mill) do
		assert(farOut(corner) < FAR - 20, `{building.Name} stands {farOut(corner)} studs out, past the ground`)
		-- And no building stands in the next one.
		for _, other in buildings do
			local at, half = other.Mill.CFrame:PointToObjectSpace(corner), other.Mill.Size / 2
			assert(
				other == building or math.abs(at.X) > half.X or math.abs(at.Z) > half.Z,
				`{building.Name} stands in {other.Name}`
			)
		end
	end
end
local highest = 0
for _, part in old do
	if not part:IsDescendantOf(yard.Perimeter) and not part:IsDescendantOf(yard["Distant foundry"]) then
		continue
	end
	for _, corner in corners(part) do
		for slot = 1, 32 do
			local at = GiantBayKit.turn(slot):Inverse() * corner
			local isInside = at.Z > 0 and math.abs(at.X) <= at.Z * math.tan(math.rad(11.25 / 2)) and at.Z < HALL
			assert(not isInside or corner.Y >= ROOF - 13, `{part:GetFullName()} stands in the hall of bay {slot}`)
		end
	end
	if part.Name == "Smokestack" then
		-- From the middle of the yard, the chimneys show over the fence on the roof.
		local top = part.CFrame.Position
		highest += if (top.Y + part.Size.Y / 2) / farOut(top) > (ROOF + 30) / ARENA then 1 else 0
	end
end
assert(highest == #SMELTERS, `Only {highest} of {#SMELTERS} chimneys can be seen from the yard`)

-- Pilots walk from the lane to the elevator and to the gallery, which stand beside no dock's way out.
for name, pair in { elevator = { elevator, elevatorStop }, gallery = { gallery, galleryStop } } do
	local piece, stop = pair[1], pair[2]
	local far, before = farOut(piece.CFrame.Position), farOut(stop.CFrame.Position)
	assert(before > OUTER and before < far, `The way to the {name} isn't on the side of the lane`)
	for slot = 1, 4 do
		local box = GiantBayKit.boxOf(GiantBayKit.turn(slot), piece)
		assert(math.max(box.low.X, -box.high.X) > 180, `The {name} is in the way of the mech of bay {slot}`)
	end
	for _, solid in solids do
		local axes = CFrame.new(piece.CFrame.Position) * piece.CFrame.Rotation
		local box = GiantBayKit.boxOf(axes, solid)
		local half = piece.Size / 2
		local isApart = solid == piece
			or solid == stop
			or box.high.Y < 0.3 - half.Y
			or box.low.Y > half.Y
			or box.low.X > half.X
			or box.high.X < -half.X
			or box.low.Z > half.Z
			or box.high.Z < -half.Z
		assert(isApart, `The {name} stands in {box.name}`)
	end
end
local at = GiantBayKit.turn(1):Inverse() * start.CFrame.Position
assert(math.abs(at.X) > MECH / 2 + 5 and at.Z > OUTER and at.Z < DOCK, "Players start in the way of a mech")

-- Studio refuses to clear too much ground at once. A hall of 900 x 460 x 960 studs went through, 1600 x 900 x 1500 didn't.
for _, block in cleared do
	assert(block.Size.X * block.Size.Y * block.Size.Z <= 900 * 460 * 960, `Studio can't clear {block.Size} at once`)
end

-- The old ground goes wherever a mech walks or sinks, and what lies outside of the hangar stays.
local function isCleared(at: Vector3): boolean
	for _, block in cleared do
		local inside = block.CFrame:PointToObjectSpace(at)
		local half = block.Size / 2
		if math.abs(inside.X) <= half.X and math.abs(inside.Y) <= half.Y and math.abs(inside.Z) <= half.Z then
			return true
		end
	end
	return false
end
for slot = 1, 32 do
	for _, turned in { -0.45, 0, 0.45 } do
		local axes = GiantBayKit.turn(slot, turned)
		for z = 0, HALL - 50, 100 do
			assert(isCleared(axes * Vector3.new(0, 5, z)), `Old ground is left at bay {slot + turned}, {z}`)
		end
		assert(not isCleared(axes * Vector3.new(0, 5, HALL + 50)), "The ground outside is gone")
	end
end
-- Mechs sink through the floor anywhere in the yard, and at its edge they reach 3,435 studs out. The basement is 490 deep.
for x = -3435, 3435, 229 do
	for z = -3435, 3435, 229 do
		for y = -485, -5, 80 do
			local at = middle + Vector3.new(x, y, z)
			assert(farOut(at) > 3435 or isCleared(at), `Old ground is left in the basement at {x}, {y}, {z}`)
		end
	end
end
-- The Travel menu has these stops, and none for the practice arenas.
local stops = {}
for _, stop in ring.TravelStops:GetChildren() do
	table.insert(stops, stop.Name)
end
table.sort(stops)
assert(table.concat(stops, ", ") == "Elevator, Spectator area, Stage", `The stops are {table.concat(stops, ", ")}`)
print(
	`ok: 32 gates in a closed ring, the biggest mech walks all the way around, and the old scenery stands clear of it and of the arenas`
)
