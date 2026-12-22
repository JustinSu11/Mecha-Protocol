--!strict
-- Which columns of a table fit beside a name that has to stay readable. In pixels.
local ColumnFit = {}

export type Column = {
	wide: number,
	-- The highest goes first when there is no room. A column without one always stays.
	drop: number?,
}

-- Returns the columns that fit in `room` with at least `name` left over, in the order they came. Each takes `gap` more
-- than its width.
function ColumnFit.keep<T>(columns: { T & Column }, room: number, name: number, gap: number): { T & Column }
	local kept = table.clone(columns)
	while true do
		local left, worst = room, nil :: number?
		for at, column in kept do
			left -= column.wide + gap
			if column.drop and (not worst or column.drop > (kept[worst].drop or 0)) then
				worst = at
			end
		end
		if left >= name or not worst then
			return kept
		end
		table.remove(kept, worst)
	end
end

return ColumnFit
