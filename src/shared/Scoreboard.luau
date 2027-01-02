--!strict
-- Every fighter's score in the match, which the server publishes so the HUD can show the squads' scores during a
-- fight and a table of every fighter at the end. One line per fighter: squad, user id (0 for a bot), score, damage
-- dealt, whether its mech still works, and its name. Names can't hold tabs or line breaks.
local Scoreboard = {}

export type Row = { squad: number, id: number, score: number, dealt: number, alive: boolean, name: string }
export type Squad = { squad: number, score: number, alive: boolean }

function Scoreboard.encode(rows: { Row }): string
	local lines: { string } = {}
	for _, row in rows do
		local name = string.gsub(row.name, "[\t\n]", " ")
		table.insert(
			lines,
			`{row.squad}\t{row.id}\t{math.floor(row.score)}\t{math.floor(row.dealt)}\t{if row.alive then 1 else 0}\t{name}`
		)
	end
	return table.concat(lines, "\n")
end

-- Lines that don't read are left out.
function Scoreboard.decode(text: string): { Row }
	local rows: { Row } = {}
	if text == "" then
		return rows
	end
	for _, line in string.split(text, "\n") do
		local parts = string.split(line, "\t")
		local squad, id, score, dealt = tonumber(parts[1]), tonumber(parts[2]), tonumber(parts[3]), tonumber(parts[4])
		if squad and id and score and dealt and parts[6] then
			table.insert(
				rows,
				{ squad = squad, id = id, score = score, dealt = dealt, alive = parts[5] == "1", name = parts[6] }
			)
		end
	end
	return rows
end

-- The highest score first, then the most damage, then by name, so the table doesn't jump around.
function Scoreboard.sorted(rows: { Row }): { Row }
	local copy = table.clone(rows)
	table.sort(copy, function(a: Row, b: Row): boolean
		if a.score ~= b.score then
			return a.score > b.score
		elseif a.dealt ~= b.dealt then
			return a.dealt > b.dealt
		end
		return a.name < b.name
	end)
	return copy
end

-- Each squad's total score, and whether any of its mechs still works, the highest score first.
function Scoreboard.squads(rows: { Row }): { Squad }
	local found: { [number]: Squad } = {}
	local list: { Squad } = {}
	for _, row in rows do
		local squad = found[row.squad]
		if not squad then
			squad = { squad = row.squad, score = 0, alive = false }
			found[row.squad] = squad
			table.insert(list, squad)
		end
		squad.score += row.score
		squad.alive = squad.alive or row.alive
	end
	table.sort(list, function(a: Squad, b: Squad): boolean
		if a.score ~= b.score then
			return a.score > b.score
		end
		return a.squad < b.squad
	end)
	return list
end

-- How many mechs of a team still work, and how many it has.
function Scoreboard.left(rows: { Row }, team: number): (number, number)
	local left, all = 0, 0
	for _, row in rows do
		if row.squad == team then
			all += 1
			left += if row.alive then 1 else 0
		end
	end
	return left, all
end

-- The squad of the player with this user id, if they are on the board.
function Scoreboard.squadOf(rows: { Row }, id: number): number?
	for _, row in rows do
		if row.id == id then
			return row.squad
		end
	end
	return nil
end

-- The best squad other than `own` that is still alive: the one the player has to beat. A destroyed squad can't win,
-- whatever its score, so the best of those shows only once no other squad is left.
function Scoreboard.rival(rows: { Row }, own: number): Squad?
	local out: Squad? = nil
	for _, squad in Scoreboard.squads(rows) do
		if squad.squad ~= own then
			if squad.alive then
				return squad
			end
			out = out or squad
		end
	end
	return out
end

return Scoreboard
