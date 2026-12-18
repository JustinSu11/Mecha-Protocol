--!strict
-- Pure rules for which module goes where. The server supplies the current Studio inventory.
local Plan = {}

export type Choice = { module: string, turns: number, x: number, z: number, scrapWeight: number }
export type Place = { x: number, z: number }
export type Layout = { sky: string, slots: { Choice } }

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
	local slots: { Choice } = {}
	local used: { [string]: number } = {}
	for i, place in places do
		local name = choose(modules, previous[i], used)
		used[name] = (used[name] or 0) + 1
		slots[i] = {
			module = name,
			turns = math.random(0, 3),
			x = place.x,
			z = place.z,
			-- The four slots around the middle hold twice as much Scrap.
			scrapWeight = if math.abs(place.x) < slotSize and math.abs(place.z) < slotSize then 2 else 1,
		}
	end
	return { sky = choose(skies, lastSky, {}), slots = slots }
end

return Plan
