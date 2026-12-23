--!strict
-- Keeps parts that would show as a plain block out of crates and the Black Market. It is off unless Workspace has the attribute
-- HoldPartsWithoutModel, so it can be switched in the place without new code. A part is back as soon as its model is.
-- The server decides once when it starts, and the odds screen reads the same list, so both always match.
local Grades = require("./Grades")
local Parts = require("./Parts")

local HeldParts = {}

export type Held = { [string]: boolean }

-- The parts from crates without a model, in one line. `hasModel` says whether a part shows as more than a plain block.
function HeldParts.write(hasModel: (id: string) -> boolean): string
	local ids: { string } = {}
	for id in Parts.list do
		if Grades.parts[Parts.jobs[id]] and not hasModel(id) then
			table.insert(ids, id)
		end
	end
	table.sort(ids)
	return table.concat(ids, ",")
end

-- The list back from that line, or an empty one for anything else.
function HeldParts.read(line: unknown): Held
	local held: Held = {}
	if typeof(line) == "string" then
		for id in string.gmatch(line, "[^,]+") do
			held[id] = true
		end
	end
	return held
end

return HeldParts
