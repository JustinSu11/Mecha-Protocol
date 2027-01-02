--!strict
-- Picks where the lifts come up: random places, with every squad about equally far from the one nearest to it. Two teams
-- each get a side of the arena.
local SpawnPlan = {}

export type Spot = { x: number, z: number }

-- A squad's nearest neighbor is at most this many times as far away as any other squad's.
SpawnPlan.EVENNESS = 1.25
-- How often to try a distance before settling for a slightly shorter one.
local TRIES = 8
local SHORTER = 0.95
-- Below this share of the first distance, the spots are too uneven to keep every squad equally far apart. Then the
-- squads only get as far apart as possible, the best of this many tries.
local GIVE_UP_EVEN = 0.55
local FAR_TRIES = 40

local function apart(a: Spot, b: Spot): number
	return math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2)
end

-- Starts anywhere, then keeps adding a random spot that is `gap` or a little more from the closest one so far.
local function try(spots: { Spot }, count: number, gap: number, most: number): { number }?
	local chosen = { math.random(1, #spots) }
	local nearest: { number } = {}
	for index, spot in spots do
		nearest[index] = apart(spot, spots[chosen[1]])
	end
	while #chosen < count do
		local options: { number } = {}
		for index, distance in nearest do
			if distance > 0 and distance >= gap and distance <= most then
				table.insert(options, index)
			end
		end
		if #options == 0 then
			return nil
		end
		local added = options[math.random(1, #options)]
		table.insert(chosen, added)
		for index, spot in spots do
			nearest[index] = math.min(nearest[index], apart(spot, spots[added]))
		end
	end
	return chosen
end

-- Starts anywhere, then keeps adding the spot furthest from all chosen so far. Bunched spots can't fool it.
local function farthest(spots: { Spot }, count: number): ({ number }, number)
	local chosen = { math.random(1, #spots) }
	local taken = { [chosen[1]] = true }
	local nearest: { number } = {}
	for index, spot in spots do
		nearest[index] = apart(spot, spots[chosen[1]])
	end
	local closest = math.huge
	while #chosen < count do
		local best, distance = 0, -1
		for index, value in nearest do
			if not taken[index] and value > distance then
				best, distance = index, value
			end
		end
		closest = math.min(closest, distance)
		table.insert(chosen, best)
		taken[best] = true
		for index, spot in spots do
			nearest[index] = math.min(nearest[index], apart(spot, spots[best]))
		end
	end
	return chosen, closest
end

-- Returns one spot for each squad, as places in the list. They are as far apart as the search can make them.
function SpawnPlan.spread(spots: { Spot }, count: number): { number }
	assert(count >= 1 and count % 1 == 0 and count <= #spots, "Expected one place per squad")
	local radius = 1
	for _, spot in spots do
		radius = math.max(radius, math.sqrt(spot.x ^ 2 + spot.z ^ 2))
	end
	-- The distance between neighbors if this many squads filled the whole circle perfectly.
	local first = 1.9 * radius / math.sqrt(count)
	local gap = first
	while gap > first * GIVE_UP_EVEN do
		for _ = 1, TRIES do
			local chosen = try(spots, count, gap, gap * SpawnPlan.EVENNESS)
			if chosen then
				return chosen
			end
		end
		gap *= SHORTER
	end
	local best, widest = {}, -1
	for _ = 1, FAR_TRIES do
		local chosen, closest = farthest(spots, count)
		if closest > widest then
			best, widest = chosen, closest
		end
	end
	return best
end

-- The share of the places that each team picks from. What is left lies between the two teams.
local SIDE = 0.4

-- Returns one spot for each squad, as places in the list. `teams` has the team of each squad. The first two teams get
-- opposite sides of the arena, in another direction each match. As in Robocraft, where each team starts at its own end.
function SpawnPlan.sides(spots: { Spot }, teams: { number }): { number }
	local members: { [number]: { number } } = {}
	local order: { number } = {}
	for squad, team in teams do
		if not members[team] then
			members[team] = {}
			table.insert(order, team)
		end
		table.insert(members[team], squad)
	end
	assert(#order <= 2 and #teams <= #spots, "Expected two teams and one place per squad")
	local angle = math.random() * 2 * math.pi
	local x, z = math.cos(angle), math.sin(angle)
	local along: { number } = {}
	for index in spots do
		along[index] = index
	end
	table.sort(along, function(a: number, b: number)
		return spots[a].x * x + spots[a].z * z < spots[b].x * x + spots[b].z * z
	end)
	local places: { number } = {}
	for side, team in order do
		local squads = members[team]
		local others = #teams - #squads
		local size = math.clamp(math.floor(#spots * SIDE), #squads, #spots - others)
		local pool: { number } = {}
		local middle = { x = 0, z = 0 }
		for step = 1, size do
			local index = along[if side == 1 then step else #along + 1 - step]
			pool[step] = index
			middle.x += spots[index].x / size
			middle.z += spots[index].z / size
		end
		local own: { Spot } = {}
		for step, index in pool do
			own[step] = { x = spots[index].x - middle.x, z = spots[index].z - middle.z }
		end
		for step, pick in SpawnPlan.spread(own, #squads) do
			places[squads[step]] = pool[pick]
		end
	end
	return places
end

return SpawnPlan
