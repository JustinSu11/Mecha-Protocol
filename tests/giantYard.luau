--!nocheck
-- The yard in the middle of the hangar, as models/map/giant_yard.luau builds it (docs/maps/giant-bay.md): the floor is whole, each
-- of the 32 waiting places has room for the biggest mech, that mech gets from every one to the road and all the way around it, pilots
-- stay on the stage and mechs off it, the practice targets stand free, and the basement is closed for a mech that sinks into it.
local roblox = require("@lune/roblox")
local GiantBayKit = require("../.lune/giantBayKit")
local Vector3 = roblox.Vector3

local MECH = 330
-- As far as the biggest mech reaches when it turns.
local TURNING = MECH / 2 * math.sqrt(2)
-- From the middle of the yard, in studs: its end, a waiting place, and the two edges of the road.
local EDGE, WAIT, ROAD, ROAD_END = 3202, 2300, 800, 1160
local DECK = 64
local BAYS, HALF_TURN = 32, math.rad(11.25 / 2)

local yard = GiantBayKit.whole()
local ring = yard.HangarRing
local middle = GiantBayKit.turn(1).Position

-- Whether any of a part can be within `reach` of a place, seen from above.
local function isAround(part, at: Vector3, reach: number): boolean
	local x, z, size = part.CFrame.X - at.X, part.CFrame.Z - at.Z, part.Size
	return math.sqrt(x * x + z * z) < reach + size.Magnitude / 2
end

local solids, tall = {}, {}
for _, part in ring:GetDescendants() do
	if part:IsA("BasePart") and part.CanCollide then
		table.insert(solids, part)
		-- What a mech bumps into between the waiting places and the stage. All of it stands upright.
		local isTall = part.CFrame.Position.Y + part.Size.Y / 2 > 1 and not part:IsA("WedgePart")
		if isTall and isAround(part, middle, WAIT + TURNING) then
			table.insert(tall, part)
		end
	end
end

-- What the code reads. Weapons work as high as a mech can get here, also on top of the stage.
assert((yard:GetAttribute("HangarMiddle") - Vector3.new(0, 0, 7500)).Magnitude < 0.01, "The middle is somewhere else")
assert(ring:GetAttribute("YardRadius") == EDGE, "The yard has another size")
assert(ring:GetAttribute("StageRadius") == 330, "Hatches would open on the stage")
assert(ring:GetAttribute("YardHeight") == 1600, "Weapons stop at another height")
assert(yard:GetAttribute("Airlocks") == nil or yard:GetAttribute("Airlocks") == BAYS, "Another number of bays")
assert(yard:GetAttribute("LiftDepth") > MECH, "The biggest mech doesn't sink far enough")
assert(ring.Yard.ModelStreamingMode == roblox.Enum.ModelStreamingMode.Persistent, "The far side of the yard is missing")
-- The yard takes the place of the practice arenas, also in the Travel menu.
assert(#ring.PracticeArenas:GetChildren() == 0, "A practice arena is left")
for _, stop in ring.TravelStops:GetChildren() do
	assert(not string.match(stop.Name, "^Practice"), `The Travel menu still has {stop.Name}`)
end

-- The floor. Every piece ends at the same height, and together they are as large as the yard, so none lies over another.
local floors, area = {}, 0
for slot = 1, BAYS do
	floors[slot] = {}
end
for _, part in solids do
	local at = part.CFrame.Position - middle
	local far = Vector3.new(at.X, 0, at.Z).Magnitude
	if far > EDGE then
		continue
	end
	local size = part.Size
	-- A wedge of the floor lies on its side.
	local isWedge = part:IsA("WedgePart")
	local top = at.Y + (if isWedge then size.X else size.Y) / 2
	if math.abs(top) < 0.01 then
		table.insert(floors[math.round(math.atan2(at.X, at.Z) / HALF_TURN / 2) % BAYS + 1], part)
		area += if isWedge then size.Y * size.Z / 2 else size.X * size.Z
	else
		-- The ceiling of the basement stays far enough under the floor that the two don't flicker.
		assert(top > 1 or top < -4.9, `{part:GetFullName()} makes a step of {top} studs in the yard`)
	end
end
for _, part in ring.Yard:GetChildren() do
	local long = math.max(part.Size.X, part.Size.Y, part.Size.Z)
	assert(long <= 2048, `{part.Name} is {long} studs long, and Roblox allows 2,048`)
end
-- A ring with 32 sides, and the stage stands on the part of it that is closer than 300.
local whole = BAYS * math.tan(HALF_TURN) * (EDGE ^ 2 - 300 ^ 2)
assert(math.abs(area - whole) < 10, `The floor is {area - whole} square studs too large`)
for x = -EDGE, EDGE, 41 do
	for z = -EDGE, EDGE, 41 do
		local slot = math.round(math.atan2(x, z) / HALF_TURN / 2) % BAYS
		local turn = slot * 2 * HALF_TURN
		-- How far out this is in the direction of its bay.
		local out = x * math.sin(turn) + z * math.cos(turn)
		if out > EDGE - 0.1 or out < 340 then
			continue
		end
		local isGround = false
		for beside = -1, 1 do
			for _, part in floors[(slot + beside) % BAYS + 1] do
				isGround = isGround or GiantBayKit.holds(part, middle + Vector3.new(x, -0.1, z))
			end
		end
		assert(isGround, `A hole in the yard at {x}, {z}`)
	end
end

-- Whether an upright part stands within `reach` of a place, in studs.
local function isNear(part, at: Vector3, reach: number): boolean
	local from, half = part.CFrame:PointToObjectSpace(at), part.Size / 2
	local x, z = math.max(math.abs(from.X) - half.X, 0), math.max(math.abs(from.Z) - half.Z, 0)
	return x * x + z * z < reach * reach
end

-- Whether the biggest mech can walk straight from one place to another.
local function isClear(from: Vector3, to: Vector3): boolean
	local way, long = roblox.CFrame.lookAt(from, to), (to - from).Magnitude
	for _, part in tall do
		local box = GiantBayKit.boxOf(way, part)
		if
			box.low.X < MECH / 2 + 5
			and box.high.X > -MECH / 2 - 5
			and box.low.Z < MECH / 2
			and box.high.Z > -long - MECH / 2
		then
			return false
		end
	end
	return true
end

local longest = 0
for slot = 1, BAYS do
	local at = GiantBayKit.turn(slot) * Vector3.new(0, 0, WAIT)
	local mark = ring.Airlocks[string.format("Airlock%02d", slot)].Platform
	assert(
		(mark.CFrame.Position - at).Magnitude < 3.1,
		`Bay {slot} waits somewhere else than straight ahead of its dock`
	)
	-- Two mechs beside each other have room, and the biggest one turns around there without touching anything.
	local beside = GiantBayKit.turn(slot + 1) * Vector3.new(0, 0, WAIT)
	assert((beside - at).Magnitude >= 360, `The waiting places of bay {slot} and the next one are too close`)
	for _, part in tall do
		assert(not isNear(part, at, TURNING), `{part:GetFullName()} is in the way where bay {slot} waits`)
	end
	-- From there it walks around the targets to the road, with one turn on the way.
	local shortest = math.huge
	for degrees = 0, 24, 2 do
		for _, s in { -1, 1 } do
			local way = GiantBayKit.turn(slot, s * degrees / 11.25)
			local turning, goal = way * Vector3.new(0, 0, 1870), way * Vector3.new(0, 0, (ROAD + ROAD_END) / 2)
			local isFree = isClear(at, turning) and isClear(turning, goal)
			for _, part in tall do
				isFree = isFree and not isNear(part, turning, TURNING)
			end
			if isFree then
				shortest = math.min(shortest, (turning - at).Magnitude + (goal - turning).Magnitude)
			end
		end
	end
	assert(shortest < 2000, `The biggest mech walks {shortest} studs from where bay {slot} waits to the road`)
	longest = math.max(longest, shortest)
end

-- All the way around the road, and it can turn on it anywhere.
for degrees = 0, 359 do
	local at = GiantBayKit.turn(1, degrees / 11.25) * Vector3.new(0, 0, (ROAD + ROAD_END) / 2)
	for _, part in tall do
		assert(not isNear(part, at, TURNING), `{part:GetFullName()} is in the way on the road at {degrees} degrees`)
	end
end
-- The road is one color all the way, and nothing else has it.
for _, part in ring.Yard:GetChildren() do
	local at = part.CFrame.Position - middle
	local far = Vector3.new(at.X, 0, at.Z).Magnitude
	if part.Name == "YardRoad" then
		assert(far > ROAD and far < ROAD_END, `A piece of the road lies {far} studs out`)
	end
end

-- The stage: one closed block with eight sides, from the floor to over the screens, so no mech gets onto it or in between.
local stage = {}
for _, part in ring.Yard:GetChildren() do
	if string.match(part.Name, "^Stage") and part.CanCollide then
		table.insert(stage, part)
	end
end
local function isSolid(at: Vector3): boolean
	for _, part in stage do
		if GiantBayKit.holds(part, at) then
			return true
		end
	end
	return false
end
for degrees = 0, 359, 3 do
	local side = math.rad((degrees + 22.5) % 45 - 22.5)
	local way = GiantBayKit.turn(1, degrees / 11.25)
	for y = 1, 551, 25 do
		assert(isSolid(way * Vector3.new(0, y, 328 / math.cos(side))), `The stage is open at {degrees} degrees, {y}`)
	end
	for out = 0, 320, 20 do
		assert(isSolid(way * Vector3.new(0, 553, out)), `A mech falls into the stage at {degrees} degrees, {out}`)
		assert(isSolid(way * Vector3.new(0, DECK - 1, out)), `A hole in the deck at {degrees} degrees, {out}`)
	end
end
-- A pilot arrives anywhere on the stop, on the deck and with room to stand, and can walk around the columns.
local stop = ring.TravelStops.Stage
assert(math.abs(stop.CFrame.Position.Y + stop.Size.Y / 2 - DECK) < 0.2, "The stop isn't on the deck")
for x = -0.5, 0.5, 0.05 do
	for z = -0.5, 0.5, 0.25 do
		for y = 1, 7, 2 do
			local at = stop.CFrame * Vector3.new(x * stop.Size.X, y, z * stop.Size.Z)
			assert(not isSolid(at), `Pilots arrive inside a wall of the stage at {at - middle}`)
		end
	end
end
for degrees = 0, 359, 3 do
	for y = DECK + 1, DECK + 100, 20 do
		local at = GiantBayKit.turn(1, degrees / 11.25) * Vector3.new(0, y, 290)
		assert(not isSolid(at), `The way around the deck is blocked at {degrees} degrees`)
	end
end
-- Each screen looks out over the yard from in front of what carries it.
local screens = 0
for _, part in ring.Yard:GetChildren() do
	if part.Name == "StageScreen" then
		screens += 1
		local at = part.CFrame.Position - middle
		local out = Vector3.new(at.X, 0, at.Z).Unit
		assert(part.CFrame.LookVector:Dot(out) > 0.999, "A screen looks the wrong way")
		assert(at.Y - part.Size.Y / 2 > DECK + 100, "A screen hangs too low over the pilots")
		assert(not isSolid(part.CFrame * Vector3.new(0, 0, -2)), "Something covers a screen")
	end
end
assert(screens == 4, `The stage has {screens} screens`)

-- The targets, one in each of the eight groups, each with a clear view of the two closest waiting places.
local targets = ring.YardTargets:GetChildren()
assert(#targets == 8, `There are {#targets} targets`)
for _, spot in targets do
	assert(
		spot.Anchored and spot.Transparency == 1 and not spot.CanCollide and not spot.CanQuery,
		"A box can be noticed"
	)
	local at = spot.CFrame.Position
	local out = (at - middle) * Vector3.new(1, 0, 1)
	assert(out.Magnitude > 1390 and out.Magnitude < 1510, `{spot.Name} stands {out.Magnitude} studs out`)
	assert(spot.CFrame.LookVector:Dot(out.Unit) > 0.98, `{spot.Name} doesn't look at the gates`)
	-- A mech of 120 studs in every direction can stand there in any direction, and other mechs don't get wedged beside it.
	for _, part in tall do
		assert(not isNear(part, at, 60 * math.sqrt(2) + 5), `{part:GetFullName()} is too close to {spot.Name}`)
	end
	local places = {}
	for slot = 1, BAYS do
		places[slot] = GiantBayKit.turn(slot) * Vector3.new(0, at.Y, WAIT)
	end
	table.sort(places, function(a, b)
		return (a - at).Magnitude < (b - at).Magnitude
	end)
	for index = 1, 2 do
		for share = 0, 1, 0.01 do
			local point = at + (places[index] - at) * share
			for _, part in tall do
				assert(not GiantBayKit.holds(part, point), `{part:GetFullName()} covers {spot.Name}`)
			end
		end
	end
end

-- The basement. A mech sinks where it stands, which can be right at the end of the yard, and only the floor and the ceiling under it
-- are in its way.
local SINK = yard:GetAttribute("LiftDepth")
local basement = {}
for _, part in solids do
	local at, half = part.CFrame.Position, part.Size / 2
	if not part:IsA("WedgePart") and at.Y - half.Y < -4.1 and at.Y + half.Y > -SINK - 10 then
		local isCeiling = part.Name == "BasementCeiling"
		assert(
			isCeiling or not isNear(part, middle, EDGE + TURNING),
			`{part:GetFullName()} is in the way of a sinking mech`
		)
	end
	if part:GetAttribute("Room") == "Basement" then
		table.insert(basement, part)
		assert(part.CanQuery and not part.CanTouch and not part.CastShadow, `{part.Name} is set up wrong`)
		-- Under the floor of the hall it can't be seen from outside. The ground there starts 4,460 studs out.
		if at.Y + half.Y > -400 then
			local far = 0
			for _, x in { -half.X, half.X } do
				for _, z in { -half.Z, half.Z } do
					local corner = part.CFrame * Vector3.new(x, 0, z) - middle
					far = math.max(far, math.sqrt(corner.X ^ 2 + corner.Z ^ 2))
				end
			end
			assert(far < 4460, `{part.Name} sticks out from under the hall, {far} studs from the middle`)
		end
	end
end
-- From anywhere in there, every line ends on something solid. The camera stays inside, because it stops at the same parts. Plain
-- numbers, because reading them from a part is slow.
local blocks = {}
local function numbers(vector: Vector3): { number }
	return { vector.X, vector.Y, vector.Z }
end
for _, part in basement do
	local frame = part.CFrame
	table.insert(blocks, {
		at = numbers(frame.Position - middle),
		axes = { numbers(frame.RightVector), numbers(frame.UpVector), numbers(frame.LookVector) },
		half = numbers(part.Size / 2),
	})
end
local function meets(block, from: { number }, way: { number }): boolean
	local near, far = 0, math.huge
	for index, axis in block.axes do
		local offset, along = 0, 0
		for each = 1, 3 do
			offset += (block.at[each] - from[each]) * axis[each]
			along += way[each] * axis[each]
		end
		if math.abs(along) < 1e-9 then
			if math.abs(offset) > block.half[index] then
				return false
			end
			continue
		end
		local one, other = (offset - block.half[index]) / along, (offset + block.half[index]) / along
		near, far = math.max(near, math.min(one, other)), math.min(far, math.max(one, other))
		if near > far then
			return false
		end
	end
	return true
end
for _, out in { 0, 1700, EDGE, EDGE + TURNING - 1 } do
	for _, turned in { 4, 49, 95, 200 } do
		for _, y in { -12, -190, -SINK } do
			local place = { out * math.sin(math.rad(turned)), y, out * math.cos(math.rad(turned)) }
			for turn = 0, 359, 5 do
				for pitch = -88, 88, 8 do
					local flat, up = math.cos(math.rad(pitch)), math.sin(math.rad(pitch))
					local way = { flat * math.sin(math.rad(turn + 0.7)), up, flat * math.cos(math.rad(turn + 0.7)) }
					local isShut = false
					for _, block in blocks do
						isShut = meets(block, place, way)
						if isShut then
							break
						end
					end
					assert(
						isShut,
						`The basement is open from {table.concat(place, ", ")}, at {turn} degrees, {pitch} up`
					)
				end
			end
		end
	end
end
print(
	`ok: the floor is whole, the biggest mech walks at most {math.round(longest)} studs from its waiting place to the road and all the way around it, nothing gets onto the stage, and the basement is closed`
)
