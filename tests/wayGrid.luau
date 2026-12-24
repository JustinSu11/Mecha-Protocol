--!strict
-- Bots plan their way with this grid. A mech must not walk into a cliff, and must find the way around one.
local WayGrid = require("../src/server/WayGrid")

local STEPS, CELL = 40, 50
local WIDE = STEPS * CELL

-- A grid from a picture of the ground: `height` gives the height at a place, or nothing where there is no ground. `roof`
-- gives how much is free under what hangs there, and `tall` is the height of the mech.
local function build(
	height: (number, number) -> number | false,
	roof: ((number, number) -> number)?,
	tall: number?
): WayGrid.Grid
	local heights: { number | false }, roofs: { number } = {}, {}
	for row = 0, STEPS - 1 do
		for column = 0, STEPS - 1 do
			local x, z = (column + 0.5) * CELL, (row + 0.5) * CELL
			table.insert(heights, height(x, z))
			table.insert(roofs, if roof then roof(x, z) else math.huge)
		end
	end
	return WayGrid.new(STEPS, CELL, 0, 0, heights, roofs, tall or 0)
end

-- How long the way is, from the place it starts to its last spot.
local function long(spots: { WayGrid.Spot }): number
	local sum = 0
	for index = 2, #spots do
		sum += math.sqrt((spots[index].x - spots[index - 1].x) ^ 2 + (spots[index].z - spots[index - 1].z) ^ 2)
	end
	return sum
end

-- Whether a mech that reaches `half` studs to each side can go straight there.
local function isStraight(
	grid: WayGrid.Grid,
	fromX: number,
	fromZ: number,
	toX: number,
	toZ: number,
	half: number
): boolean
	return WayGrid.isStraight(grid, fromX, fromZ, toX, toZ, WayGrid.roomFor(grid, half))
end

local function near(a: number, b: number, off: number, what: string)
	assert(math.abs(a - b) <= off, `{what}: {a} instead of about {b}`)
end

-- Flat ground: straight there.
local flat = build(function(): number
	return 0
end)
assert(isStraight(flat, 200, 200, 1800, 1700, 50), "Nothing is in the way on flat ground")
local across = WayGrid.find(flat, 200, 1000, 1800, 1000, 1)
assert(across, "There is a way across flat ground")
near(long(across), 1600, CELL * 2, "The way across flat ground")
near(across[#across].x, 1800, CELL, "It ends at the goal")

-- The outside of the grid is no ground.
assert(not isStraight(flat, 1000, 1000, 1000, -300, 50), "Nobody walks out of the arena")
assert(WayGrid.isInside(flat, 10, 10) and not WayGrid.isInside(flat, -10, 10), "It knows where it ends")

-- A gentle hill of 20 degrees is no obstacle, and neither is a slope of 45 degrees, the steepest climb that DESIGN.md
-- gives a speed for. One of 60 degrees is.
local hill = build(function(x: number): number
	return math.max(0, 300 - math.abs(x - 1000)) * math.tan(math.rad(20))
end)
assert(isStraight(hill, 200, 1000, 1800, 1000, 50), "A mech walks over a gentle hill")
local climb = build(function(x: number): number
	return math.max(0, 300 - math.abs(x - 1000)) * math.tan(math.rad(44.9))
end)
assert(isStraight(climb, 200, 1000, 1800, 1000, 50), "A mech climbs 45 degrees")
local steep = build(function(x: number): number
	return math.max(0, 300 - math.abs(x - 1000)) * math.tan(math.rad(60))
end)
assert(not isStraight(steep, 200, 1000, 1800, 1000, 50), "A mech can't walk up a steep ridge")
assert(not WayGrid.find(steep, 200, 1000, 1800, 1000, 1), "A ridge from edge to edge has no way around it")

-- A long ridge that is open at one end: the way goes around that end, and every step of it is free.
local ridge = build(function(x: number, z: number): number
	return if math.abs(x - 1000) < 100 and z < 1500 then 300 else 0
end)
local around = WayGrid.find(ridge, 600, 200, 1400, 200, 1)
assert(around, "There is a way around the ridge")
local farthest = 0
for index, spot in around do
	farthest = math.max(farthest, spot.z)
	assert(math.abs(spot.x - 1000) >= 100 or spot.z >= 1500, `It walks into the ridge at {spot.x}, {spot.z}`)
	if index > 1 then
		local last = around[index - 1]
		assert(isStraight(ridge, last.x, last.z, spot.x, spot.z, 30), "A step of the way isn't free")
	end
end
assert(farthest >= 1500 and farthest < 1900, `It goes around the open end, not to {farthest}`)
-- Straight to the end of the ridge and back is about 2 x 1,350 studs.
assert(long(around) < 3400, `The way around is {long(around)} studs long`)

-- A block stands beside the line. A mech of 100 studs that passes it at 30 studs would catch its shoulder on the corner,
-- and one that passes it at 80 studs goes straight on.
local corner = build(function(x: number, z: number): number | false
	return if x > 900 and x < 1100 and z < 1000 then false else 0
end)
local closed = 1000
assert(not isStraight(corner, 200, closed + 30, 1800, closed + 30, 50), "It would catch on the corner")
assert(isStraight(corner, 200, closed + 80, 1800, closed + 80, 50), "It has enough room beside the corner")
assert(isStraight(corner, 1800, closed + 30, 200, closed + 30, 20), "A slim mech has enough room there")

-- Two ways through a wall: a narrow gap close by for small mechs, and a wide one farther away for big ones.
local gaps = build(function(x: number, z: number): number | false
	local isGap = math.abs(z - 400) < 100 or math.abs(z - 1500) < 300
	return if math.abs(x - 1000) < 50 and not isGap then false else 0
end)
local function crossing(room: number): number
	local way = WayGrid.find(gaps, 600, 400, 1400, 400, room)
	assert(way, `There is a way with {room} cells of room`)
	for _, spot in way do
		if math.abs(spot.x - 1000) < 50 then
			return spot.z
		end
	end
	error("It never gets to the other side")
end
near(crossing(1), 400, 100, "A small mech takes the narrow gap")
near(crossing(4), 1500, 200, "A big mech takes the wide gap")

-- Its goal can stand where the mech doesn't fit, such as right at a cliff. It gets as close as it can.
local beside = WayGrid.find(ridge, 600, 200, 880, 200, 1)
assert(beside, "It walks up to a goal beside a cliff")
assert(beside[#beside].x < 880 and beside[#beside].x > 600, "It stops where it still fits")

-- A wreck lies across the arena and hangs 200 studs over the ground. Past its end the sky is open.
local function bridge(x: number, z: number): number
	return if math.abs(x - 1000) < 100 and z < 1500 then 200 else math.huge
end
local function level(): number
	return 0
end
local low, high = build(level, bridge, 150), build(level, bridge, 330)
assert(isStraight(low, 200, 400, 1800, 400, 50), "A normal mech walks through under the wreck")
assert(not isStraight(high, 200, 400, 1800, 400, 50), "The tallest mech doesn't fit under it")
local past = WayGrid.find(high, 600, 400, 1400, 400, 1)
assert(past, "The tallest mech finds the way around the wreck")
local reach = 0
for _, spot in past do
	reach = math.max(reach, spot.z)
end
assert(reach >= 1500, `The tallest mech goes around the wreck's end, not through at {reach}`)

-- Wrecks stand close together all over the arena. In two matches on 2026-12-24 the map closed every square beside a wreck
-- too, and found no way in 8 of 10 cases. Rows of wrecks 200 studs wide with 100 studs between them, where the gaps of
-- one row face the wrecks of the next one: a mech of 80 studs gets through.
local rows = build(function(x: number, z: number): number | false
	local row = x // 200
	local isWreck = row % 2 == 1 and row < 9 and (z + (row // 2 % 2) * 150) % 300 >= 100
	return if isWreck then false else 0
end)
local through = WayGrid.find(rows, 100, 1000, 1900, 1000, WayGrid.roomFor(rows, 40))
assert(through, "A mech gets through rows of wrecks")
assert(long(through) < 2600, `The way through the rows is {long(through)} studs long`)
for _, spot in through do
	assert(rows.room[(spot.z // CELL) * STEPS + spot.x // CELL + 1] > 0, "It walks into a wreck")
end

-- Nobody can climb the block in the middle, so with its goal up there a mech goes to the foot of it. And one that starts
-- up there jumps down on the way.
local block = build(function(x: number, z: number): number
	return if math.abs(x - 1000) < 200 and math.abs(z - 1000) < 200 then 300 else 0
end)
local foot = WayGrid.find(block, 200, 1000, 900, 1000, 1)
assert(foot, "It goes to the foot of the block")
near(foot[#foot].x, 750, 50, "It ends in front of the block")
local down = WayGrid.find(block, 900, 1000, 200, 1000, 1)
assert(down, "It finds the way down from the block")
near(down[1].x, 750, 50, "It first jumps down")
-- When both are up there, it stays up there.
local above = WayGrid.find(block, 850, 850, 1150, 1150, 1)
assert(above, "It finds the way on top of the block")
for _, spot in above do
	assert(math.abs(spot.x - 1000) < 200 and math.abs(spot.z - 1000) < 200, "It leaves the block")
end

-- Where no way is wide enough, it takes the widest one there is.
local tight = build(function(x: number, z: number): number | false
	local isGap = math.abs(z - 400) < 50 or math.abs(z - 1500) < 100
	return if math.abs(x - 1000) < 50 and not isGap then false else 0
end)
local squeezed = WayGrid.find(tight, 600, 400, 1400, 400, WayGrid.roomFor(tight, 160))
assert(squeezed, "It tries the widest gap")
for _, spot in squeezed do
	if math.abs(spot.x - 1000) < 50 then
		near(spot.z, 1500, 100, "It takes the wider gap of the two")
	end
end

-- A long way takes longer than a frame, so the search stops again and again.
local rests = 0
WayGrid.find(ridge, 600, 200, 1400, 200, 1, function()
	rests += 1
end)
assert(rests >= 5, `The search only stopped {rests} times`)
