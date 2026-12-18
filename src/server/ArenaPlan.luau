--!strict
-- Pure rules for the 4x4 Solo yard. The server supplies the current Studio inventory.
local Plan = {}

export type Choice = { module: string, turns: number, x: number, z: number, scrapWeight: number }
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

function Plan.nextLayout(
	modules: { string },
	skies: { string },
	previous: { string },
	lastSky: string?,
	slotSize: number
): Layout
	assert(#modules >= 2 and #skies >= 2, "The yard needs multiple modules and skies")
	assert(slotSize > 0 and slotSize < math.huge, "Expected a positive slot width")
	local slots: { Choice } = {}
	local used: { [string]: number } = {}
	for i = 1, 16 do
		local col = (i - 1) % 4
		local row = math.floor((i - 1) / 4)
		local name = choose(modules, previous[i], used)
		used[name] = (used[name] or 0) + 1
		slots[i] = {
			module = name,
			turns = math.random(0, 3),
			x = (col - 1.5) * slotSize,
			z = (row - 1.5) * slotSize,
			scrapWeight = if (row == 1 or row == 2) and (col == 1 or col == 2) then 2 else 1,
		}
	end
	return { sky = choose(skies, lastSky, {}), slots = slots }
end

return Plan
