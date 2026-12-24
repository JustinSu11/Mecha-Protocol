--!strict
-- Picks which mech a spectator sees next.
local WatchList = {}

-- `names` are the mechs still fighting, and `step` is 1 for the next one, -1 for the one before and 0 to stay.
-- When the watched mech is gone, the one after it takes its place. Returns nothing if nobody is fighting.
-- `closeness` puts some mechs before the rest for someone who watches none yet: the lowest number first.
function WatchList.pick(names: { string }, current: string, step: number, closeness: { [string]: number }?): string?
	local sorted = table.clone(names)
	table.sort(sorted)
	if #sorted == 0 then
		return nil
	end
	if current == "" and closeness then
		local best = sorted[1]
		for _, name in sorted do
			if (closeness[name] or math.huge) < (closeness[best] or math.huge) then
				best = name
			end
		end
		return best
	end
	local at = table.find(sorted, current)
	if at then
		return sorted[(at + step - 1) % #sorted + 1]
	end
	for _, name in sorted do
		if name > current then
			return name
		end
	end
	return sorted[1]
end

return WatchList
