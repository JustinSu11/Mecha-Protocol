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
		assert(longest <= shortest * SpawnPlan.EVENNESS + 0.001, `{count} squads aren't evenly spaced`)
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

-- Few and badly placed spots still give everyone their own.
local poor = { { x = 0, z = 0 }, { x = 1, z = 0 }, { x = 2000, z = 0 }, { x = 2003, z = 5 } }
for count = 1, 4 do
	check(poor, count)
end
assert(not pcall(SpawnPlan.spread, poor, 5))
assert(not pcall(SpawnPlan.spread, poor, 0))
assert(not pcall(SpawnPlan.spread, poor, 1.5))
assert(not pcall(SpawnPlan.spread, {}, 1))
print("ok: squads come up all over the arena, evenly spaced, in new places each match")
