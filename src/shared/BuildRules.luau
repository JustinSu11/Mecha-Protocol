--!strict
-- Decides whether a build is a valid mech. The server has the final say; the builder shows the same answers.
-- MechLayout checks the shape: reaching the ground and the size limit.
local Paint = require("./Paint")
local Parts = require("./Parts")

local BuildRules = {}

-- `paint` is missing on a part that was never painted, and `finish` on one that never got a finish.
-- `parent` is the position in the list of the part this one hangs from, and `snap` is the snap it uses there.
-- `turn` is how many quarter turns the part is spun around that snap, from 1 to 3. It is missing on a part left as it came.
export type Placed = {
	id: string,
	parent: number?,
	snap: number?,
	turn: number?,
	paint: Paint.Coat?,
	finish: number?,
}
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

-- Reads a build from a client or a save without trusting it. Returns nothing if it isn't shaped like a build.
-- The result can still break the rules, so check `problems` before using it.
function BuildRules.read(raw: unknown): Build?
	if type(raw) ~= "table" then
		return nil
	end
	local build: Build = {}
	for index = 1, BuildRules.MAX_PARTS do
		local item = (raw :: { unknown })[index]
		if item == nil then
			break
		end
		if type(item) ~= "table" then
			return nil
		end
		local data = item :: { [string]: unknown }
		local id, parent, snap, turn = data.id, data.parent, data.snap, data.turn
		if type(id) ~= "string" then
			return nil
		end
		if turn ~= nil and turn ~= 0 and turn ~= 1 and turn ~= 2 and turn ~= 3 then
			return nil
		end
		if (parent ~= nil and type(parent) ~= "number") or (snap ~= nil and type(snap) ~= "number") then
			return nil
		end
		local paint = Paint.read(data.paint)
		local finish = Paint.readFinish(data.finish)
		if (data.paint ~= nil and not paint) or (data.finish ~= nil and not finish) then
			return nil
		end
		build[index] = {
			id = id,
			parent = if type(parent) == "number" then parent else nil,
			snap = if type(snap) == "number" then snap else nil,
			turn = if type(turn) == "number" and turn ~= 0 then turn else nil,
			paint = paint,
			finish = finish,
		}
	end
	-- Anything else in the table means it wasn't a plain list, or it was too long.
	local count = 0
	for _ in raw :: { [unknown]: unknown } do
		count += 1
	end
	return if #build > 0 and count == #build then build else nil
end

-- Returns everything wrong with the build, in words the builder can show. An empty list means it is valid.
-- `owned` is how many copies of each part the player has.
function BuildRules.problems(build: Build, owned: { [string]: number }): { string }
	local problems: { string } = {}
	local counts: { [string]: number } = {}
	local kinds: { [string]: number } = {}
	local taken: { [string]: boolean } = {}
	local abilities = 0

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
		abilities += if part.ability then 1 else 0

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
	if abilities > 1 then
		table.insert(problems, "A mech can only carry one ability part")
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
