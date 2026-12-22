--!strict
local BuildRules = require("../src/shared/BuildRules")
local Inventory = require("../src/shared/Inventory")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

-- Every starter part is on the starter mech, and the CPU is never listed.
-- The spare beam is left over, and the free cubes, shaped cubes and Scrap Frames never run out.
local starter = Inventory.entries(StarterKit.owned, StarterKit.build)
local types = 0
for _, entry in starter do
	types += if Parts.first[entry.id] == entry.id then 1 else 0
end
assert(
	types == 23,
	"Four kinds of starter part besides the CPU, the free Scrap Cube, its thirteen shapes and five kinds of rod"
)
for _, entry in starter do
	local expected = if entry.id == "JunkBeam" then 1 elseif BuildRules.FREE[entry.id] then math.huge else 0
	assert(entry.left == expected and Parts.list[entry.id].kind ~= "Cpu", `{entry.id} has {entry.left} left`)
end
local spare = Inventory.entries(StarterKit.owned, {
	{ id = "JunkCpu" },
	{ id = "JunkLeg", cell = { x = 0, y = -1, z = 0 }, face = 2 },
})
for _, entry in spare do
	local expected = if entry.id == "JunkLeg"
		then 1
		elseif BuildRules.FREE[entry.id] then math.huge
		else StarterKit.owned[entry.id]
	assert(entry.left == expected, `{entry.id} should have {expected} left`)
end
-- A player who owns no cubes or frames still has them, the plain cube first and the frame after the shapes.
local frames = Inventory.entries({}, { { id = "JunkCpu" } })
local free: { string } = {}
for _, entry in frames do
	assert(entry.left == math.huge, `{entry.id} runs out`)
	if Parts.first[entry.id] == entry.id then
		table.insert(free, entry.id)
	end
end
assert(
	table.concat(free, " ")
		== "JunkCube JunkSlope JunkCorner JunkInnerCorner JunkPyramid JunkPoint JunkCutCorner JunkRoundSlope JunkRoundCorner JunkRoundInner JunkHollowSlope JunkHollowCorner JunkHollowInner JunkCone JunkFrame JunkShortRod JunkRod JunkLongRod JunkRodElbow JunkRodHub",
	table.concat(free, " ")
)

-- Tabs go in order, types stay together, and the best grade of a type comes first.
local owned =
	{ JunkCannon = 2, ForbiddenCannon = 1, RiotCannon = 1, JunkLeg = 4, GodLeg = 1, JunkRamPlate = 0, JunkCpu = 1 }
owned.Nonsense = 3
local sorted = Inventory.entries(owned, { { id = "JunkCpu" } })
local order: { string } = {}
for _, entry in sorted do
	if Parts.first[entry.id] == entry.id then
		table.insert(order, entry.id)
	end
end
-- The free chassis pieces are in the Structure tab, which comes first.
assert(
	table.concat(order, " ")
		== "JunkCube JunkSlope JunkCorner JunkInnerCorner JunkPyramid JunkPoint JunkCutCorner JunkRoundSlope JunkRoundCorner JunkRoundInner JunkHollowSlope JunkHollowCorner JunkHollowInner JunkCone JunkFrame JunkShortRod JunkRod JunkLongRod JunkRodElbow JunkRodHub GodLeg JunkLeg ForbiddenCannon RiotCannon JunkCannon",
	table.concat(order, " ")
)

local weapons = Inventory.entries(owned, { { id = "JunkCpu" } }, "Weapon")
assert(#weapons == 3 and weapons[1].id == "ForbiddenCannon")
assert(#Inventory.entries(owned, { { id = "JunkCpu" } }, "Joint") == 0)

-- Searching looks at the part's name, type, grade and tab, in any case.
local function found(search: string): string
	local ids: { string } = {}
	for _, entry in Inventory.entries(owned, { { id = "JunkCpu" } }, nil, search) do
		if Parts.first[entry.id] == entry.id then
			table.insert(ids, entry.id)
		end
	end
	return table.concat(ids, " ")
end
assert(found("world") == "ForbiddenCannon", "World-Breaker by name")
assert(
	found("LEG") == "GodLeg JunkLeg"
		and found("junk")
			== "JunkCube JunkSlope JunkCorner JunkInnerCorner JunkPyramid JunkPoint JunkCutCorner JunkRoundSlope JunkRoundCorner JunkRoundInner JunkHollowSlope JunkHollowCorner JunkHollowInner JunkCone JunkFrame JunkShortRod JunkRod JunkLongRod JunkRodElbow JunkRodHub JunkLeg JunkCannon"
)
assert(found("weapon") == "ForbiddenCannon RiotCannon JunkCannon" and found("zzz") == "")
assert(found("") == table.concat(order, " "), "An empty search shows everything")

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

-- The inventory window lists everything owned, CPUs too, with the best grade first.
local stock = Inventory.stock(owned)
assert(stock[1] == "ForbiddenCannon" and stock[2] == "GodLeg", table.concat(stock, " "))
assert(#stock == 6, "Six kinds of part are owned, without the one at zero and the one that doesn't exist")
assert(table.find(stock, "JunkCpu") ~= nil and table.find(stock, "JunkRamPlate") == nil)
for at = 2, #stock do
	assert(Parts.list[stock[at - 1]].grade >= Parts.list[stock[at]].grade, "Grades only go down the list")
end
local guns = Inventory.stock(owned, "Weapon")
assert(table.concat(guns, " ") == "ForbiddenCannon RiotCannon JunkCannon", table.concat(guns, " "))
assert(#Inventory.stock(owned, "Joint") == 0 and #Inventory.stock({}) == 0)

print("ok: parts left, tabs, sorting, searching, quick slots and the inventory window's list")
