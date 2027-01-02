--!strict
local SpawnPlan = require("../src/server/SpawnPlan")

-- Free ground in a circle of this radius, with holes where the wrecks stand.
local RADIUS = 2500
local function arena(step: number, share: number): { SpawnPlan.Spot }
	local spots: { SpawnPlan.Spot } = {}
	for x = -RADIUS, RADIUS, step do
		for z = -RADIUS, RADIUS, step do
			local at = { x = x + math.random() * step, z = z + math.random() * step }
			if at.x ^ 2 + at.z ^ 2 <= RADIUS ^ 2 and math.random() < share then
				table.insert(spots, at)
			end
		end
	end
	return spots
end

-- How far each squad is from the one nearest to it.
local function neighbors(spots: { SpawnPlan.Spot }, chosen: { number }): (number, number)
	local shortest, longest = math.huge, 0
	for a, first in chosen do
		local nearest = math.huge
		for b, second in chosen do
			if a ~= b then
				local from, to = spots[first], spots[second]
				nearest = math.min(nearest, math.sqrt((from.x - to.x) ^ 2 + (from.z - to.z) ^ 2))
			end
		end
		shortest, longest = math.min(shortest, nearest), math.max(longest, nearest)
	end
	return shortest, longest
end

local function check(spots: { SpawnPlan.Spot }, count: number): { number }
	local chosen = SpawnPlan.spread(spots, count)
	assert(#chosen == count, "Each squad gets a place")
	local seen: { [number]: boolean } = {}
	for _, index in chosen do
		assert(spots[index] and not seen[index], "Two squads share a place")
		seen[index] = true
	end
	return chosen
end

for _, count in { 2, 3, 5, 8, 11, 16, 24, 32 } do
	local inner, outer = 0, 0
	-- Two or three squads are so far apart that they rarely use the middle. Enough matches make sure they do.
	for _ = 1, if count <= 5 then 200 else 10 do
		local spots = arena(90, 0.15)
		local chosen = check(spots, count)
		local shortest, longest = neighbors(spots, chosen)
		assert(longest <= shortest * 1.25 + 0.001, `{count} squads aren't evenly spaced`)
		-- Half of what a perfect grid over the whole arena would give.
		assert(shortest > 0.95 * RADIUS / math.sqrt(count), `{count} squads are bunched up: {shortest}`)
		for _, index in chosen do
			if math.sqrt(spots[index].x ^ 2 + spots[index].z ^ 2) < RADIUS / 2 then
				inner += 1
			else
				outer += 1
			end
		end
	end
	assert(inner > 0 and outer > 0, `{count} squads always come up in the same part of the arena`)
end

-- Each match is different, even with the same arena.
local spots = arena(90, 0.15)
local first, changed = check(spots, 8), false
for _ = 1, 5 do
	for place, index in check(spots, 8) do
		changed = changed or index ~= first[place]
	end
end
assert(changed, "The lifts come up in the same places every match")

-- The lift places the terrain arena gave on 2026-12-21: lift pads spread between the 16 modules, plus tight bunches on
-- the mesas. 32 lifts must still come up far apart and never on top of each other. A lift is about 150 studs wide, and
-- DESIGN.md asks for about 520 to 680 studs between 32 squads.
local terrainPlaces = {
	{ 1987, -45 },
	{ 1039, 886 },
	{ -284, 1270 },
	{ -726, 468 },
	{ 1688, -461 },
	{ -766, -1304 },
	{ 1979, -909 },
	{ -536, -1752 },
	{ 310, 463 },
	{ 739, 2217 },
	{ -1548, 875 },
	{ 751, -2192 },
	{ 451, 915 },
	{ -991, 875 },
	{ 258, -2170 },
	{ -524, 1783 },
	{ -247, -1312 },
	{ -782, 1321 },
	{ -28, -55 },
	{ 52, 908 },
	{ 1056, 1767 },
	{ -773, 2131 },
	{ 730, -389 },
	{ 1765, -1356 },
	{ 1491, -879 },
	{ -1747, 1232 },
	{ -1264, -1294 },
	{ -61, -1703 },
	{ 1763, 1356 },
	{ -1018, 1 },
	{ -1759, -378 },
	{ 286, -475 },
	{ -724, -2180 },
	{ 1293, 398 },
	{ -1494, 64 },
	{ 2025, 874 },
	{ -500, 890 },
	{ 11, 1668 },
	{ -2041, -897 },
	{ 221, 2189 },
	{ -2419, -478 },
	{ -2371, -471 },
	{ -2366, -395 },
	{ -2310, -522 },
	{ -2245, -486 },
	{ -2272, -405 },
	{ -2205, -1062 },
	{ -2145, -700 },
	{ -2197, -638 },
	{ -2213, -530 },
	{ -2143, -485 },
	{ -2141, -414 },
	{ -2123, -678 },
	{ -2061, -543 },
	{ -2042, -495 },
	{ -1533, 456 },
	{ -1554, 1359 },
	{ -1487, 379 },
	{ -1501, 409 },
	{ -1499, 1311 },
	{ -1337, 1906 },
	{ -1342, 1953 },
	{ -1300, 1977 },
	{ -1205, 1239 },
	{ -880, 1415 },
	{ -903, 1470 },
	{ -857, 1416 },
	{ -668, -612 },
	{ -510, -2033 },
	{ -371, 2306 },
	{ -214, 2285 },
	{ -95, -2024 },
	{ -157, -645 },
	{ -66, -2479 },
	{ 13, -2382 },
	{ -63, -1982 },
	{ -10, 2259 },
	{ 43, -2430 },
	{ 54, -2381 },
	{ 71, -2253 },
	{ 105, -2217 },
	{ 21, -2096 },
	{ 189, -2410 },
	{ 194, -2188 },
	{ 150, 1485 },
	{ 280, -1446 },
	{ 278, -1393 },
	{ 234, 1228 },
	{ 202, 1288 },
	{ 232, 1578 },
	{ 303, -1486 },
	{ 303, 1616 },
	{ 439, -1065 },
	{ 462, -1017 },
	{ 397, 1052 },
	{ 530, -1047 },
	{ 515, -931 },
	{ 488, 1008 },
	{ 564, 1575 },
	{ 821, 1353 },
	{ 970, -477 },
	{ 929, -356 },
	{ 981, 36 },
	{ 1057, -1712 },
	{ 1169, -1792 },
	{ 1162, -1728 },
	{ 1171, -1611 },
	{ 1129, -1596 },
	{ 1107, -1471 },
	{ 1139, -1412 },
	{ 1145, 154 },
	{ 1218, -1817 },
	{ 1230, -1701 },
	{ 1213, 1959 },
	{ 1352, -1996 },
	{ 1345, -1932 },
	{ 1387, -1960 },
	{ 1422, -1953 },
	{ 1498, -447 },
	{ 1541, 153 },
	{ 1556, -1333 },
	{ 1626, -467 },
	{ 1601, -416 },
	{ 1574, 142 },
	{ 1680, -1500 },
	{ 1699, -1400 },
	{ 1672, -70 },
	{ 1791, -1476 },
	{ 1756, -1361 },
	{ 2222, 606 },
	{ 2244, 684 },
	{ 2292, 736 },
	{ 2279, 765 },
	{ 2385, 697 },
}
local bunched: { SpawnPlan.Spot } = {}
for _, place in terrainPlaces do
	table.insert(bunched, { x = place[1], z = place[2] })
end
for _ = 1, 10 do
	local shortest = neighbors(bunched, check(bunched, 32))
	assert(shortest >= 450, `32 lifts on the terrain arena come up only {shortest} studs apart`)
end

-- Few and badly placed spots still give everyone their own.
local poor = { { x = 0, z = 0 }, { x = 1, z = 0 }, { x = 2000, z = 0 }, { x = 2003, z = 5 } }
for count = 1, 4 do
	check(poor, count)
end
assert(not pcall(SpawnPlan.spread, poor, 5))
assert(not pcall(SpawnPlan.spread, poor, 0))
assert(not pcall(SpawnPlan.spread, poor, 1.5))
assert(not pcall(SpawnPlan.spread, {}, 1))
print("ok: squads come up all over the arena, evenly spaced, in new places each match, and far apart on bunched ground")

-- Two teams start on opposite sides, as in Robocraft. Nobody starts beside an enemy, and teammates aren't on top of each
-- other.
for _, size in { 2, 8, 16 } do
	local isTurned = false
	local before: number? = nil
	for _ = 1, 20 do
		local spots = arena(90, 0.15)
		local teams: { number } = {}
		for index = 1, 2 * size do
			teams[index] = if index % 2 == 1 then 2001 else 2002
		end
		local places = SpawnPlan.sides(spots, teams)
		local middle = { { x = 0, z = 0 }, { x = 0, z = 0 } }
		local seen: { [number]: boolean } = {}
		for index, place in places do
			assert(not seen[place], "Two mechs share a place")
			seen[place] = true
			local own = middle[2 - index % 2]
			own.x += spots[place].x / size
			own.z += spots[place].z / size
		end
		assert(#places == 2 * size)
		local function far(a: SpawnPlan.Spot, b: SpawnPlan.Spot): number
			return math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2)
		end
		for index, place in places do
			for other, place2 in places do
				if other ~= index then
					local least = if teams[other] == teams[index] then 300 else 500
					assert(far(spots[place], spots[place2]) > least, "Two mechs start too close to each other")
				end
			end
		end
		-- A straight line across the arena parts the two teams.
		local isParted = false
		for degrees = 0, 359 do
			local x, z = math.cos(math.rad(degrees)), math.sin(math.rad(degrees))
			local last, first = -math.huge, math.huge
			for index, place in places do
				local along = spots[place].x * x + spots[place].z * z
				if teams[index] == 2001 then
					last = math.max(last, along)
				else
					first = math.min(first, along)
				end
			end
			isParted = isParted or last < first
		end
		assert(isParted, "A mech starts among the enemy")
		local side = math.sign(middle[1].x)
		isTurned = isTurned or (before ~= nil and before ~= side)
		before = side
	end
	assert(isTurned, "A team always gets the same side")
end
-- Also where every place is needed.
local few = {}
for index = 1, 32 do
	few[index] = { x = 5000 * math.cos(index * math.pi / 16), z = 5000 * math.sin(index * math.pi / 16) }
end
local every: { number } = {}
for index = 1, 32 do
	every[index] = if index <= 15 then 2001 else 2002
end
assert(#SpawnPlan.sides(few, every) == 32)
