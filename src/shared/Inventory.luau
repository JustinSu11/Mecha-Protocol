--!strict
-- The builder's part list: what a player has left to place, sorted and filtered, and the quick slots.
local BuildRules = require("./BuildRules")
local Grades = require("./Grades")
local Parts = require("./Parts")
local Sets = require("./Sets")

local Inventory = {}

-- The tabs, in order. The CPU has none, because every build already has its one.
Inventory.KINDS = { "Structure", "Movement", "Joint", "Arm", "Weapon", "Utility" } :: { Parts.Kind }
-- How many quick slots there are, one for each number key.
Inventory.SLOTS = 9

-- `left` is how many copies aren't on the mech yet.
export type Entry = { id: string, left: number }

local function matches(id: string, search: string): boolean
	local part = Parts.list[id]
	local set = Sets.of[id]
	local text = string.lower(
		`{part.name} {Parts.jobs[id]} {Grades.names[part.grade]} {part.kind} {if set then set.name else ""}`
	)
	return string.find(text, string.lower(search), 1, true) ~= nil
end

-- The parts a player owns, best grade first within each type of part. `kind` keeps one tab, and `search` keeps the
-- parts whose name, type, grade or set has that text in it.
local CHASSIS = {
	"JunkCube",
	"JunkSlope",
	"JunkCorner",
	"JunkInnerCorner",
	"JunkPyramid",
	"JunkPoint",
	"JunkCutCorner",
	"JunkRoundSlope",
	"JunkRoundCorner",
	"JunkRoundInner",
	"JunkHollowSlope",
	"JunkHollowCorner",
	"JunkHollowInner",
	"JunkCone",
	"JunkFrame",
	"JunkShortRod",
	"JunkRod",
	"JunkLongRod",
	"JunkRodElbow",
	"JunkRodHub",
}

function Inventory.entries(
	owned: { [string]: number },
	build: BuildRules.Build,
	kind: Parts.Kind?,
	search: string?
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
		if part and count > 0 and part.kind ~= "Cpu" and (not kind or part.kind == kind) then
			if not search or search == "" or matches(id, search) then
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
		-- The free chassis pieces come first, the plain cube before its shapes, as players reach for them most.
		local chassisA = table.find(CHASSIS, Parts.first[a.id]) or math.huge
		local chassisB = table.find(CHASSIS, Parts.first[b.id]) or math.huge
		if chassisA ~= chassisB then
			return chassisA < chassisB
		end
		if Parts.jobs[a.id] ~= Parts.jobs[b.id] then
			return Parts.jobs[a.id] < Parts.jobs[b.id]
		end
		if partA.grade ~= partB.grade then
			return partA.grade > partB.grade
		end
		return a.id < b.id
	end)
	return entries
end

-- Every part a player owns, for the inventory window: best grade first, then by name. `kind` keeps one type.
-- Unlike the builder's list, this one has the CPUs too.
function Inventory.stock(owned: { [string]: number }, kind: Parts.Kind?): { string }
	local ids: { string } = {}
	for id, count in owned do
		local part = Parts.list[id]
		if part and count > 0 and (not kind or part.kind == kind) then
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

return Inventory
