--!strict
-- A pilot's name on the "Players here" list stays readable in a narrow window. A Studio run at 706 pixels wide showed
-- no names at all, because the numbers took the room.
local ColumnFit = require("../src/shared/ColumnFit")

local function names(room: number, name: number): string
	local columns = {
		{ id = "level", wide = 70 },
		{ id = "wins", wide = 70, drop = 2 },
		{ id = "destroyed", wide = 100, drop = 1 },
		{ id = "ratio", wide = 70, drop = 3 },
		{ id = "power", wide = 84 },
	}
	local kept = {}
	for _, column in ColumnFit.keep(columns, room, name, 8) do
		table.insert(kept, column.id)
	end
	return table.concat(kept, " ")
end

-- All five take 434.
assert(names(544, 110) == "level wins destroyed ratio power", "everything fits")
assert(names(543, 110) == "level wins destroyed power", "K/D goes first")
assert(names(465, 110) == "level destroyed power", "then wins")
assert(names(387, 110) == "level power", "then destroyed")
assert(names(50, 110) == "level power", "level and power always stay")
print("columnFit ok")
