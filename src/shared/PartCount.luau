--!strict
-- Turns a list of parts into one entry for each kind, for showing what a crate held.
local Parts = require("./Parts")

local PartCount = {}

-- Each part ID once, the best grade first, and how many of each there are. Parts of the same grade keep their order, so
-- the main part of a crate, which comes first, stays in front of its smaller parts.
function PartCount.kinds(ids: { string }): ({ string }, { [string]: number })
	local counts: { [string]: number } = {}
	local kinds: { string } = {}
	local places: { [string]: number } = {}
	for _, id in ids do
		if Parts.list[id] then
			if not counts[id] then
				table.insert(kinds, id)
				places[id] = #kinds
			end
			counts[id] = (counts[id] or 0) + 1
		end
	end
	table.sort(kinds, function(a: string, b: string)
		local gradeA, gradeB = Parts.list[a].grade, Parts.list[b].grade
		return if gradeA == gradeB then places[a] < places[b] else gradeA > gradeB
	end)
	return kinds, counts
end

return PartCount
