--!strict
-- What the shop's Parts tab lists.
local Grades = require("./Grades")
local Parts = require("./Parts")

local StoreList = {}

-- The parts of a grade and a type, lowest grade first. Without a grade or a type, it is any of them.
function StoreList.of(grade: number?, kind: Parts.Kind?): { string }
	local ids: { string } = {}
	for at = grade or 1, grade or #Grades.names do
		for _, id in Parts.ofGrade(at) do
			if not kind or Parts.list[id].kind == kind then
				table.insert(ids, id)
			end
		end
	end
	return ids
end

return StoreList
