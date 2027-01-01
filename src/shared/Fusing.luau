--!strict
-- The rules for turning ten spare parts of one grade into one chosen part of the next. Nothing about it is random.
local BuildRules = require("./BuildRules")
local Parts = require("./Parts")

local Fusing = {}

Fusing.COUNT = 10

-- How many copies no saved build needs. Two builds can share the same copies.
function Fusing.spare(id: string, owned: { [string]: number }, builds: { BuildRules.Build }): number
	local needed = 0
	for _, build in builds do
		local used = 0
		for _, placed in build do
			used += if placed.id == id then 1 else 0
		end
		needed = math.max(needed, used)
	end
	return math.max((owned[id] or 0) - needed, 0)
end

-- How many of those the player can lose and still have one. Only these are sold or put into a fusion for them: a part that
-- was just bought is on no mech yet.
function Fusing.extra(have: number, spare: number): number
	return math.max(math.min(spare, have - 1), 0)
end

-- What is wrong with making `target` from `used`, which maps part IDs to how many go in. Nothing if it's allowed.
function Fusing.problem(
	target: string,
	used: { [string]: number },
	owned: { [string]: number },
	builds: { BuildRules.Build }
): string?
	local made = Parts.list[target]
	if not made or made.grade < 2 then
		return "That part can't be made by fusing"
	end
	local total = 0
	for id, count in used do
		local part = Parts.list[id]
		if not part or part.grade ~= made.grade - 1 then
			return "Every part has to be exactly one grade lower"
		end
		if count % 1 ~= 0 or count < 1 or count > Fusing.spare(id, owned, builds) then
			return "You don't have those spare parts"
		end
		total += count
	end
	return if total == Fusing.COUNT then nil else `Fusing takes exactly {Fusing.COUNT} parts`
end

return Fusing
