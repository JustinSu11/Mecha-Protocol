--!strict
-- Picks which mech a spectator sees next.
local WatchList = {}

-- `names` are the mechs still fighting, and `step` is 1 for the next one, -1 for the one before and 0 to stay.
-- When the watched mech is gone, the one after it takes its place. Returns nothing if nobody is fighting.
function WatchList.pick(names: { string }, current: string, step: number): string?
	local sorted = table.clone(names)
	table.sort(sorted)
	if #sorted == 0 then
		return nil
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
