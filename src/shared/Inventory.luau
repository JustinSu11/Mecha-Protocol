--!strict
-- The builder's part list: what a player has left to place, sorted and filtered, and the quick slots.
local BuildRules = require("./BuildRules")
local Chassis = require("./Chassis")
local Grades = require("./Grades")
local PartInfo = require("./PartInfo")
local Parts = require("./Parts")
local Sets = require("./Sets")

local Inventory = {}

-- The tabs, in order.
Inventory.KINDS = { "Structure", "Movement", "Weapon", "Utility" } :: { Parts.Kind }
-- How many quick slots there are, one for each number key.
Inventory.SLOTS = 9

-- `left` is how many copies aren't on the mech yet.
export type Entry = { id: string, left: number }

-- What a part list is cut down to, next to its kind. `type` is a name from `PartInfo.type`.
export type Filter = { search: string?, type: string?, grade: number? }
-- The types and grades that the player has parts of, with the other filters as they are. Nothing else is offered, so a
-- choice never leads to an empty list. Types belong to one kind, so there are none without a kind.
export type Choices = { types: { string }, grades: { number } }

-- Every word of the search has to be somewhere in what is written about the part, in any order.
local function matches(id: string, search: string): boolean
	local part = Parts.list[id]
	local set = Sets.of[id]
	local text = string.lower(
		`{part.name} {Parts.jobs[id]} {PartInfo.type(id)} {Grades.shown[part.grade]} {part.kind} `
			.. (if set then set.name else "")
	)
	for word in string.gmatch(string.lower(search), "%S+") do
		if not string.find(text, word, 1, true) then
			return false
		end
	end
	return true
end

local function passes(id: string, filter: Filter): boolean
	return (not filter.type or PartInfo.type(id) == filter.type)
		and (not filter.grade or Parts.list[id].grade == filter.grade)
		and (not filter.search or matches(id, filter.search))
end

-- What the filters offer for the parts in `ids`, which are all the parts of the list before any filter. Types go by
-- name, and the best grade comes first.
function Inventory.choices(ids: { string }, kind: Parts.Kind?, filter: Filter): Choices
	local choices: Choices = { types = {}, grades = {} }
	for _, id in ids do
		local part, name = Parts.list[id], PartInfo.type(id)
		if kind and part.kind ~= kind then
			continue
		end
		local hasType = table.find(choices.types, name) ~= nil
		if kind and not hasType and passes(id, { search = filter.search, grade = filter.grade }) then
			table.insert(choices.types, name)
		end
		local hasGrade = table.find(choices.grades, part.grade) ~= nil
		if not hasGrade and passes(id, { search = filter.search, type = filter.type }) then
			table.insert(choices.grades, part.grade)
		end
	end
	table.sort(choices.types)
	table.sort(choices.grades, function(a: number, b: number)
		return a > b
	end)
	return choices
end

-- The free pieces of a body, in the order players reach for them: the cube, its shapes, the rods, then the big block.
local BODY: { string } = {}
for index, base in Chassis.SHAPES do
	if index == #Chassis.SHAPES then
		table.move({ "JunkShortRod", "JunkRod", "JunkLongRod", "JunkRodElbow", "JunkRodHub" }, 1, 5, #BODY + 1, BODY)
	end
	table.insert(BODY, base.id)
end

-- Where a part is in that order. The other parts come after.
local function bodyPlace(id: string): number
	return table.find(BODY, Parts.first[Parts.shape[id] or id]) or math.huge
end

local function blockPlace(id: string): number
	for index, kind in Chassis.KINDS do
		if kind.name == Parts.block[id] then
			return index
		end
	end
	return 0
end

-- How many of a part a build uses.
function Inventory.count(build: BuildRules.Build, id: string): number
	local count = 0
	for _, placed in build do
		count += if placed.id == id then 1 else 0
	end
	return count
end

-- The parts a player owns, best grade first within each type of part. `kind` keeps one tab, `filter` what
-- the player asked for, and `block` keeps the body blocks of one kind, such as "Heavy".
function Inventory.entries(
	owned: { [string]: number },
	build: BuildRules.Build,
	kind: Parts.Kind?,
	filter: Filter?,
	block: string?
): { Entry }
	local used: { [string]: number } = {}
	for _, placed in build do
		used[placed.id] = (used[placed.id] or 0) + 1
	end
	local entries: { Entry } = {}
	-- Free parts are always in the list, with no end to them.
	local all = table.clone(owned)
	for id in BuildRules.FREE do
		all[id] = math.huge
	end
	for id, count in all do
		local part = Parts.list[id]
		if part and count > 0 and (not kind or part.kind == kind) then
			local isShown = not block or not Parts.block[id] or Parts.block[id] == block
			if isShown and (not filter or passes(id, filter)) then
				table.insert(entries, { id = id, left = math.max(0, BuildRules.have(owned, id) - (used[id] or 0)) })
			end
		end
	end
	table.sort(entries, function(a, b)
		local partA, partB = Parts.list[a.id], Parts.list[b.id]
		local kindA, kindB = table.find(Inventory.KINDS, partA.kind) or 0, table.find(Inventory.KINDS, partB.kind) or 0
		if kindA ~= kindB then
			return kindA < kindB
		end
		local bodyA, bodyB = bodyPlace(a.id), bodyPlace(b.id)
		if bodyA ~= bodyB then
			return bodyA < bodyB
		end
		local blockA, blockB = blockPlace(a.id), blockPlace(b.id)
		if blockA ~= blockB then
			return blockA < blockB
		end
		if Parts.jobs[a.id] ~= Parts.jobs[b.id] then
			return Parts.jobs[a.id] < Parts.jobs[b.id]
		end
		if partA.grade ~= partB.grade then
			return partA.grade > partB.grade
		end
		local designs = Parts.designs[Parts.first[a.id]]
		return (table.find(designs, a.id) or 0) < (table.find(designs, b.id) or 0)
	end)
	return entries
end

-- Every part a player owns, for the inventory window: best grade first, then by name. `kind` keeps one kind.
function Inventory.stock(owned: { [string]: number }, kind: Parts.Kind?, filter: Filter?): { string }
	local ids: { string } = {}
	for id, count in owned do
		local part = Parts.list[id]
		if part and count > 0 and (not kind or part.kind == kind) and (not filter or passes(id, filter)) then
			table.insert(ids, id)
		end
	end
	table.sort(ids, function(a, b)
		local partA, partB = Parts.list[a], Parts.list[b]
		if partA.grade ~= partB.grade then
			return partA.grade > partB.grade
		end
		if partA.name ~= partB.name then
			return partA.name < partB.name
		end
		return a < b
	end)
	return ids
end

-- Puts a part in the quick slots if it isn't there yet. A full bar drops its oldest part.
function Inventory.remember(slots: { string }, id: string): { string }
	if table.find(slots, id) then
		return slots
	end
	local changed = table.clone(slots)
	if #changed >= Inventory.SLOTS then
		table.remove(changed, 1)
	end
	table.insert(changed, id)
	return changed
end

-- The quick slots without the parts the player no longer has. Free blocks stay, although nobody owns a copy of one.
function Inventory.stillHad(slots: { string }, owned: { [string]: number }): { string }
	local kept: { string } = {}
	for _, id in slots do
		if BuildRules.have(owned, id) > 0 then
			table.insert(kept, id)
		end
	end
	return kept
end

return Inventory
