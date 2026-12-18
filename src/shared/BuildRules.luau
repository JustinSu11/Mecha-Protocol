--!strict
-- Decides whether a build is a valid mech. The server has the final say; the builder shows the same answers.
-- Checks that need positions, such as reaching the ground and the width limit, belong to the code that assembles it.
local Parts = require("./Parts")

local BuildRules = {}

-- `parent` is the position in the list of the part this one hangs from, and `snap` is the snap it uses there.
export type Placed = { id: string, parent: number?, snap: number? }
export type Build = { Placed }

-- The load test in milestone 1 sets the real limit.
BuildRules.MAX_PARTS = 40

function BuildRules.power(build: Build): number
	local total = 0
	for _, placed in build do
		total += Parts.list[placed.id].power
	end
	return total
end

-- Returns everything wrong with the build, in words the builder can show. An empty list means it is valid.
-- `owned` is how many copies of each part the player has.
function BuildRules.problems(build: Build, owned: { [string]: number }): { string }
	local problems: { string } = {}
	local counts: { [string]: number } = {}
	local kinds: { [string]: number } = {}
	local taken: { [string]: boolean } = {}

	if #build > BuildRules.MAX_PARTS then
		return { `Too many parts: {#build} of {BuildRules.MAX_PARTS}` }
	end
	for index, placed in build do
		local part = Parts.list[placed.id]
		if not part then
			return { `Part {index} doesn't exist` }
		end
		counts[placed.id] = (counts[placed.id] or 0) + 1
		kinds[part.kind] = (kinds[part.kind] or 0) + 1

		if index == 1 then
			if part.kind ~= "Cpu" or placed.parent ~= nil then
				table.insert(problems, "The build has to start from a CPU")
			end
			continue
		end
		-- A parent always comes earlier in the list, so every part leads back to the CPU and nothing can loop.
		local parent = if placed.parent and placed.parent < index then build[placed.parent] else nil
		local parentPart = parent and Parts.list[parent.id]
		if not parentPart or not placed.snap or not parentPart.snaps[placed.snap] or not part.mount then
			table.insert(problems, `{part.name} isn't attached to anything`)
			continue
		end
		local spot = `{placed.parent}:{placed.snap}`
		if taken[spot] then
			table.insert(problems, `{part.name} is in the same spot as another part`)
		end
		taken[spot] = true
	end

	if kinds.Cpu ~= 1 then
		table.insert(problems, "A mech needs exactly one CPU")
	end
	if not kinds.Movement then
		table.insert(problems, "A mech needs a movement part")
	end
	if not kinds.Weapon then
		table.insert(problems, "A mech needs a weapon")
	end
	for id, count in counts do
		local have = owned[id] or 0
		if count > have then
			table.insert(problems, `{Parts.list[id].name}: uses {count}, you own {have}`)
		end
	end
	return problems
end

return BuildRules
