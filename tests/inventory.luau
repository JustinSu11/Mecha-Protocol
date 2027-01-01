--!strict
local BuildRules = require("../src/shared/BuildRules")
local Inventory = require("../src/shared/Inventory")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

-- The free pieces of a body as the medium tab lists them: the cube, its shapes, the rods and the big block.
local FREE =
	"JunkCube JunkSlope JunkCorner JunkInnerCorner JunkPyramid JunkPoint JunkCutCorner JunkRoundSlope JunkRoundCorner JunkRoundInner JunkHollowSlope JunkHollowCorner JunkHollowInner JunkCone JunkShortRod JunkRod JunkLongRod JunkRodElbow JunkRodHub JunkFrame"

-- Every starter part is on the starter mech, and the free cubes, shaped cubes and Scrap Frames never run out.
local starter = Inventory.entries(StarterKit.owned, StarterKit.build, nil, nil, "Medium")
local types = 0
for _, entry in starter do
	types += if Parts.first[entry.id] == entry.id then 1 else 0
end
assert(types == 22, "Two kinds of starter part, the cube, its thirteen shapes, the big block and five kinds of rod")
for _, entry in starter do
	local expected = if BuildRules.FREE[entry.id] then math.huge else 0
	assert(entry.left == expected, `{entry.id} has {entry.left} left`)
end
local spare = Inventory.entries(StarterKit.owned, {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
	{ id = "JunkLeg", cell = { x = 0, y = -1, z = 0 }, face = 2 },
})
for _, entry in spare do
	local expected = if entry.id == "JunkLeg"
		then 1
		elseif BuildRules.FREE[entry.id] then math.huge
		else StarterKit.owned[entry.id]
	assert(entry.left == expected, `{entry.id} should have {expected} left`)
end
-- A player who owns no cubes or frames still has them, the plain cube first and the big block last.
local frames = Inventory.entries(
	{},
	{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
	nil,
	nil,
	"Medium"
)
local free: { string } = {}
for _, entry in frames do
	assert(entry.left == math.huge, `{entry.id} runs out`)
	if Parts.first[entry.id] == entry.id then
		table.insert(free, entry.id)
	end
end
assert(table.concat(free, " ") == FREE, table.concat(free, " "))

-- Tabs go in order, types stay together, and the best grade of a type comes first.
local owned = { JunkCannon = 2, ForbiddenCannon = 1, RiotCannon = 1, JunkLeg = 4, GodLeg = 1, JunkRamPlate = 0 }
owned.Nonsense = 3
local sorted =
	Inventory.entries(owned, { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }, nil, nil, "Medium")
local order: { string } = {}
for _, entry in sorted do
	if Parts.first[entry.id] == entry.id then
		table.insert(order, entry.id)
	end
end
-- The free chassis pieces are in the Structure tab, which comes first.
assert(
	table.concat(order, " ") == FREE .. " GodLeg JunkLeg ForbiddenCannon RiotCannon JunkCannon",
	table.concat(order, " ")
)

local weapons = Inventory.entries(owned, { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }, "Weapon")
assert(#weapons == 3 and weapons[1].id == "ForbiddenCannon")
assert(#Inventory.entries(owned, { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }, "Utility") == 0)

-- Searching looks at the part's name, type, grade and tab, in any case.
local function found(search: string): string
	local ids: { string } = {}
	for _, entry in
		Inventory.entries(
			owned,
			{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
			nil,
			{ search = search },
			"Medium"
		)
	do
		if Parts.first[entry.id] == entry.id then
			table.insert(ids, entry.id)
		end
	end
	return table.concat(ids, " ")
end
assert(found("world") == "ForbiddenCannon", "World-Breaker by name")
assert(found("LEG") == "GodLeg JunkLeg" and found("junk") == FREE .. " JunkLeg JunkCannon")
assert(found("weapon") == "ForbiddenCannon RiotCannon JunkCannon" and found("zzz") == "")
assert(found("") == table.concat(order, " "), "An empty search shows everything")

-- Each kind of body block has a list of its own, with the same shapes and looks in the same order. Without one picked,
-- the kinds of a shape stand side by side.
local medium = Inventory.entries(
	{},
	{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
	"Structure",
	nil,
	"Medium"
)
local heavy = Inventory.entries(
	{},
	{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
	"Structure",
	nil,
	"Heavy"
)
assert(#medium == #heavy)
for at, entry in medium do
	local isBlock = Parts.block[entry.id] ~= nil
	assert(heavy[at].id == (if isBlock then "Heavy" .. entry.id else entry.id), `{heavy[at].id} is at {at}`)
end
local all = Inventory.entries({}, { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }, "Structure")
assert(all[1].id == "JunkCube" and all[2].id == "HeavyJunkCube" and all[3].id == "LightJunkCube")
assert(all[4].id == "CompactJunkCube" and all[5].id == "JunkSlope")

-- The quick slots keep the parts picked last, without doubles.
local slots: { string } = {}
slots = Inventory.remember(slots, "JunkLeg")
slots = Inventory.remember(slots, "JunkCannon")
assert(Inventory.remember(slots, "JunkLeg") == slots, "A part already in a slot changes nothing")
assert(slots[1] == "JunkLeg" and slots[2] == "JunkCannon")
local ids: { string } = {}
for id in Parts.list do
	table.insert(ids, id)
end
table.sort(ids)
for at = 1, 12 do
	slots = Inventory.remember(slots, ids[at])
end
assert(#slots == 9 and slots[#slots] == ids[12], "A full bar drops its oldest part")
assert(not table.find(slots, "JunkLeg"))

-- The inventory window lists everything owned, with the best grade first.
local stock = Inventory.stock(owned)
assert(stock[1] == "ForbiddenCannon" and stock[2] == "GodLeg", table.concat(stock, " "))
assert(#stock == 5, "Five kinds of part are owned, without the one at zero and the one that doesn't exist")
assert(table.find(stock, "JunkRamPlate") == nil)
for at = 2, #stock do
	assert(Parts.list[stock[at - 1]].grade >= Parts.list[stock[at]].grade, "Grades only go down the list")
end
local guns = Inventory.stock(owned, "Weapon")
assert(table.concat(guns, " ") == "ForbiddenCannon RiotCannon JunkCannon", table.concat(guns, " "))
assert(#Inventory.stock({}) == 0)

-- The filters cut that list down, one at a time or together.
local function filtered(filter: Inventory.Filter, kind: Parts.Kind?): string
	return table.concat(Inventory.stock(owned, kind, filter), " ")
end
local function gradeOf(id: string): number
	return Parts.list[id].grade
end
assert(filtered({ type = "Cannon" }) == "ForbiddenCannon RiotCannon JunkCannon", filtered({ type = "Cannon" }))
assert(filtered({ type = "Cannon", grade = gradeOf("RiotCannon") }) == "RiotCannon", "a type and a grade together")
assert(filtered({ search = "cannon", grade = gradeOf("GodLeg") }) == "", "a filter that nothing passes")
-- The words of a search count in any order.
assert(filtered({ search = "cannon riot" }) == "RiotCannon", filtered({ search = "cannon riot" }))

-- Only what the player has is offered, so a choice never leads to an empty list. Types wait for a kind, because all of
-- them at once are too many to read.
local offered = Inventory.choices(Inventory.stock(owned), nil, {})
assert(#offered.types == 0, "types are offered before a kind is picked")
assert(offered.grades[1] == gradeOf("ForbiddenCannon"), "the best grade comes first")
local gunChoices = Inventory.choices(Inventory.stock(owned), "Weapon", { grade = gradeOf("RiotCannon") })
assert(table.concat(gunChoices.types, " ") == "Cannon", table.concat(gunChoices.types, " "))
assert(#gunChoices.grades == 3, "the other grades stay open to change to")
local everything: { [string]: number } = {}
for id in Parts.list do
	everything[id] = 1
end
for _, kind in Inventory.KINDS do
	local found = Inventory.choices(Inventory.stock(everything), kind, {})
	-- Twelve and "Any type": what a phone shows without getting crowded.
	assert(#found.types <= 12, `{kind} asks the player to pick from {#found.types} types`)
	for _, name in found.types do
		assert(#Inventory.stock(everything, kind, { type = name }) > 0, `{name} leads to an empty list`)
	end
end

-- The starter mech has one cannon. A part it doesn't have counts as none.
assert(Inventory.count(StarterKit.build, "JunkCannon") == 1, "The starter mech's cannon isn't counted once")
assert(Inventory.count(StarterKit.build, "JunkMachineGun") == 0, "A part that isn't on the mech is counted")

-- Opening the builder again keeps them. Free blocks count although nobody owns a copy, and a part that is gone leaves.
local kept: { string } = { "JunkCube", "JunkRod", "JunkCannon", "JunkLeg" }
kept = Inventory.stillHad(kept, { JunkCannon = 1, JunkLeg = 0 })
assert(table.concat(kept, " ") == "JunkCube JunkRod JunkCannon", `the quick slots kept {table.concat(kept, " ")}`)
print("ok: parts left, tabs, sorting, searching, quick slots and the inventory window's list")
