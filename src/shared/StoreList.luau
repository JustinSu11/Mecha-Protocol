--!strict
-- What the shop's Parts tab lists.
local Grades = require("./Grades")
local Parts = require("./Parts")

local StoreList = {}

-- The parts of a grade and a type. Without a type, it is any of them. Without a grade the grades take turns: the first
-- part of each one, lowest grade first, then the second of each. So the first screen shows every grade, not only the
-- cheapest one.
function StoreList.of(grade: number?, kind: Parts.Kind?): { string }
	local byGrade: { { string } } = {}
	local longest = 0
	for at = grade or 1, grade or #Grades.names do
		local ofGrade: { string } = {}
		for _, id in Parts.ofGrade(at) do
			if not kind or Parts.list[id].kind == kind then
				table.insert(ofGrade, id)
			end
		end
		table.insert(byGrade, ofGrade)
		longest = math.max(longest, #ofGrade)
	end
	local ids: { string } = {}
	for turn = 1, longest do
		for _, ofGrade in byGrade do
			if ofGrade[turn] then
				table.insert(ids, ofGrade[turn])
			end
		end
	end
	return ids
end

return StoreList
