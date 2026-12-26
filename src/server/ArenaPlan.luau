--!strict
-- Pure rules for which module goes where. The server supplies the current Studio inventory.
local Plan = {}

export type Choice = {
	module: string,
	turns: number,
	x: number,
	y: number,
	z: number,
	turn: number,
	scrapWeight: number,
}
-- `y` is how high the slot's ground is. A slot without it is level with the middle of the arena. `turn` is how far the slot
-- itself is turned, in radians. The module gets its quarter turns on top of that.
export type Place = { x: number, z: number, y: number?, turn: number? }
export type Layout = { sky: string, slots: { Choice } }

-- How many slots hold twice as much Scrap.
local RICH = 4

-- The slots closest to the middle. Two that are just as close go by their number.
local function middleSlots(places: { Place }): { [number]: boolean }
	local order: { number } = {}
	for i in places do
		order[i] = i
	end
	table.sort(order, function(a, b)
		local one, other = places[a].x ^ 2 + places[a].z ^ 2, places[b].x ^ 2 + places[b].z ^ 2
		return if one == other then a < b else one < other
	end)
	local rich: { [number]: boolean } = {}
	for at = 1, math.min(RICH, #order) do
		rich[order[at]] = true
	end
	return rich
end

local function choose(names: { string }, last: string?, uses: { [string]: number }): string
	local options = {}
	local fewest = math.huge
	for _, name in names do
		local count = uses[name] or 0
		if name ~= last and count <= fewest then
			if count < fewest then
				table.clear(options)
				fewest = count
			end
			table.insert(options, name)
		end
	end
	assert(#options > 0, "Need at least two distinct options to rotate the yard")
	return options[math.random(1, #options)]
end

-- An earlier slot that can take `module` and give its own to a slot that had `module` last time.
local function trade(slots: { Choice }, previous: { string }, module: string): Choice?
	local options: { Choice } = {}
	for at, slot in slots do
		if slot.module ~= module and previous[at] ~= module then
			table.insert(options, slot)
		end
	end
	return if #options > 0 then options[math.random(#options)] else nil
end

-- The 4 by 4 grid in the middle of the arena, for maps that don't mark their own slots.
function Plan.grid(slotSize: number): { Place }
	local places: { Place } = {}
	for i = 0, 15 do
		places[i + 1] = { x = (i % 4 - 1.5) * slotSize, z = (i // 4 - 1.5) * slotSize }
	end
	return places
end

-- `places` are the middles of the slots, measured from the middle of the arena.
function Plan.nextLayout(
	modules: { string },
	skies: { string },
	previous: { string },
	lastSky: string?,
	slotSize: number,
	places: { Place }
): Layout
	assert(#modules >= 2 and #skies >= 2, "The yard needs multiple modules and skies")
	assert(slotSize > 0 and slotSize < math.huge, "Expected a positive slot width")
	assert(#places > 0, "The arena has no slots")
	local rich = middleSlots(places)
	local slots: { Choice } = {}
	local used: { [string]: number } = {}
	for i, place in places do
		local last = previous[i]
		local name = choose(modules, last, used)
		-- The module that is due may be the one this slot can't have again. An earlier slot takes it then, so no module
		-- shows up twice while another is missing.
		if last and table.find(modules, last) and (used[last] or 0) < (used[name] or 0) then
			local other = trade(slots, previous, last)
			if other then
				name, other.module = other.module, last
				used[last] = (used[last] or 0) + 1
				used[name] -= 1
			end
		end
		used[name] = (used[name] or 0) + 1
		slots[i] = {
			module = name,
			turns = math.random(0, 3),
			x = place.x,
			y = place.y or 0,
			z = place.z,
			turn = place.turn or 0,
			scrapWeight = if rich[i] then 2 else 1,
		}
	end
	return { sky = choose(skies, lastSky, {}), slots = slots }
end

return Plan
