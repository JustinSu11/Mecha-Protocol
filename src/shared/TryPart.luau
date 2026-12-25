--!strict
-- Puts a part that is for sale on a player's own mech, to try it in the yard. It only makes a copy: nothing here or
-- after it changes what they own or what is saved.
local BuildEdit = require("./BuildEdit")
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local PartPrices = require("./PartPrices")
local Parts = require("./Parts")
local Products = require("./Products")

local TryPart = {}

-- Seconds a tried part stays on the mech once it stands in the yard.
TryPart.SECONDS = 60

-- Whether the store sells a part for Scrap, or a Robux page does.
function TryPart.isSold(id: string): boolean
	return PartPrices.buy(id) ~= nil or #Products.offers("Part", id) > 0
end

-- Whether `id` fits exactly where `other` is: the same type of part, of the same size and joined the same way.
local function fits(id: string, other: string): boolean
	local new, old = Parts.list[id], Parts.list[other]
	return Parts.jobs[id] == Parts.jobs[other]
		and new.mount == old.mount
		and new.size[1] == old.size[1]
		and new.size[2] == old.size[2]
		and new.size[3] == old.size[3]
end

-- A copy of the build with `id` in place of one of its parts, or nothing if it has none that `id` can take the place
-- of. Every copy of that part is swapped, so a pair of legs stays a pair. With several such parts on the mech, it is the
-- one there is most of, and then the one that comes first.
function TryPart.swap(build: BuildRules.Build, id: string): BuildRules.Build?
	if not Parts.list[id] then
		return nil
	end
	local counts: { [string]: number } = {}
	for _, placed in build do
		counts[placed.id] = (counts[placed.id] or 0) + 1
	end
	local out: string? = nil
	for _, placed in build do
		if placed.id ~= id and fits(id, placed.id) and (not out or counts[placed.id] > counts[out]) then
			out = placed.id
		end
	end
	if not out then
		return nil
	end
	local tried: BuildRules.Build = {}
	for index, placed in build do
		local copy = table.clone(placed)
		if copy.id == out then
			copy.id = id
		end
		tried[index] = copy
	end
	return tried
end

-- The most places looked at for one part, from the nearest on. A big mech has thousands, and the server waits for this.
local MOST_PLACES = 15
-- Movement parts this close to one height stand on the same ground, in studs.
local LEVEL = 0.1

type Place = { aim: BuildEdit.Aim, away: number }

-- The sides of a block that `id` can go on. Whatever doesn't move the mech has to look forward there.
local function sidesFor(id: string): { number }
	local sides: { number } = {}
	for face in BuildRules.FACES do
		local turn = MechLayout.turned(id, face, BuildEdit.turnOn(id, face, 0))
		local faces = Parts.list[id].kind == "Movement"
			or MechLayout.gridSpot(id, { x = 0, y = 0, z = 0 }, face, turn).back.z > 0.9
		if faces and MechLayout.goesOn(id, face) then
			table.insert(sides, face)
		end
	end
	return sides
end

-- The free cells on the blocks of a build where `id` can go, the nearest to `goal` first.
local function places(build: BuildRules.Build, id: string, goal: MechLayout.Vec): { BuildEdit.Aim }
	local each, taken = MechLayout.cells(build)
	local sides = sidesFor(id)
	local found: { Place } = {}
	for index, cells in each do
		for _, held in if MechLayout.holds(build[index].id) then cells else {} do
			for _, face in sides do
				local out = MechLayout.faceOut(face)
				local cell = { x = held.x + out.x, y = held.y + out.y, z = held.z + out.z }
				if not taken[MechLayout.cellKey(cell)] then
					local at = MechLayout.cellMiddle(cell)
					local away = (at.x - goal.x) ^ 2 + (at.y - goal.y) ^ 2 + (at.z - goal.z) ^ 2
					-- Of two places as near, the one at the mech's side.
					away += math.abs(out.z)
					table.insert(found, { aim = { cell = cell, face = face }, away = away })
				end
			end
		end
	end
	table.sort(found, function(a: Place, b: Place): boolean
		return a.away < b.away
	end)
	local aims: { BuildEdit.Aim } = {}
	for at = 1, math.min(#found, MOST_PLACES) do
		aims[at] = found[at].aim
	end
	return aims
end

-- The build with `id` added as near to `goal` as it fits, facing forward.
local function add(build: BuildRules.Build, id: string, goal: MechLayout.Vec): BuildRules.Build?
	local spots = MechLayout.place(build)
	for _, aim in places(build, id, goal) do
		local step = BuildEdit.plan(build, spots, id, aim, 0, false, { [id] = math.huge })[1]
		if not step.blocked then
			local with = BuildEdit.add(build, id, step.at, step.turn)
			if #MechLayout.problems(with) == 0 then
				return with
			end
		end
	end
	return nil
end

-- The build with a weapon or any other part that doesn't move it on a free place: across from a weapon it has, as a
-- second gun would go, or else on top. A mech without room for it gives up one part of the same kind.
local function carry(build: BuildRules.Build, id: string): BuildRules.Build?
	local kind = Parts.list[id].kind
	local spots = MechLayout.place(build)
	local low, high = MechLayout.bounds(build, spots)
	local goal = { x = (low.x + high.x) / 2, y = high.y, z = (low.z + high.z) / 2 }
	local other: number? = nil
	for index, placed in build do
		if kind ~= "Structure" and Parts.list[placed.id].kind == kind then
			other = other or index
		end
	end
	if other and kind == "Weapon" then
		local at = spots[other].position
		goal = { x = low.x + high.x - at.x, y = at.y, z = at.z }
	end
	local with = add(build, id, goal)
	if with or not other then
		return with
	end
	return add(BuildEdit.remove(build, other), id, spots[other].position)
end

-- The build on `id` in place of everything it moves on: a pair where each pair was, all at one height, as many as fit.
-- Legs that go on a mech's sides, such as a spider's, come as two pairs at least, one ahead of the other.
local function stand(build: BuildRules.Build, id: string): BuildRules.Build?
	local spots = MechLayout.place(build)
	local body: BuildRules.Build = {}
	for _, placed in build do
		if Parts.list[placed.id].kind ~= "Movement" then
			table.insert(body, placed)
		end
	end
	local tried, dropped = MechLayout.tidy(body)
	if #tried == 0 or dropped > 0 then
		return nil
	end
	local bare = MechLayout.place(tried)
	local line = BuildEdit.middle(tried, bare)
	local goals: { MechLayout.Vec } = {}
	for index, placed in build do
		local at = spots[index].position
		-- The left one of a pair comes along with the right one.
		if Parts.list[placed.id].kind == "Movement" and at.x >= line * MechLayout.CELL / 2 then
			table.insert(goals, at)
		end
	end
	if Parts.list[id].lifts and Parts.list[id].mount == "Bottom" then
		-- A rotor goes on top of the mech, not where its legs were.
		local low, high = MechLayout.bounds(tried, bare)
		goals = { { x = (low.x + high.x) / 2, y = high.y, z = (low.z + high.z) / 2 } }
	elseif #goals == 1 and Parts.list[id].mount == "Left" then
		local low, high = MechLayout.bounds(tried, bare)
		goals = { MechLayout.with(goals[1], "z", low.z), MechLayout.with(goals[1], "z", high.z) }
	end
	local level: number? = nil
	for _, goal in goals do
		local now = MechLayout.place(tried)
		for _, aim in places(tried, id, goal) do
			local steps = BuildEdit.plan(tried, now, id, aim, 0, true, { [id] = math.huge }, line)
			local fitting = true
			for _, step in steps do
				local isLevel = not level or math.abs(step.spot.position.y - level) < LEVEL
				fitting = fitting and not step.blocked and isLevel
			end
			if fitting then
				-- Put in order once at the end, because that takes most of the time on a big mech.
				local with = table.clone(tried)
				for _, step in steps do
					table.insert(with, {
						id = id,
						cell = step.at.cell,
						face = step.at.face,
						turn = if step.turn ~= 0 then step.turn else nil,
						half = step.at.half,
					})
				end
				if level or MechLayout.grounded(with, MechLayout.place(with)) then
					tried, level = with, steps[1].spot.position.y
					break
				end
			end
		end
	end
	if not level then
		return nil
	end
	local made, left = MechLayout.tidy(tried)
	return if left == 0 and #MechLayout.problems(made) == 0 then made else nil
end

-- A copy of the build with `id` on it, or nothing if there is no way to put it on. It takes the place of a part like it.
-- Without one, it goes on a free place, and what a mech moves on takes the place of what it moves on now.
function TryPart.fit(build: BuildRules.Build, id: string): BuildRules.Build?
	local part = Parts.list[id]
	if not part then
		return nil
	end
	local swapped = TryPart.swap(build, id)
	if swapped and #MechLayout.problems(swapped) == 0 then
		return swapped
	end
	return if part.kind == "Movement" then stand(build, id) else carry(build, id)
end

return TryPart
