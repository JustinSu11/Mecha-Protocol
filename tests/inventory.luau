--!strict
local Inventory = require("../src/shared/Inventory")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

-- Every starter part is on the starter mech, and the CPU is never listed.
local starter = Inventory.entries(StarterKit.owned, StarterKit.build)
assert(#starter == 5, "Five kinds of starter part besides the CPU")
for _, entry in starter do
	assert(entry.left == 0 and Parts.list[entry.id].kind ~= "Cpu")
end
local spare = Inventory.entries(StarterKit.owned, { { id = "JunkCpu" }, { id = "JunkLeg", parent = 1, snap = 2 } })
for _, entry in spare do
	local expected = if entry.id == "JunkLeg" then 1 else StarterKit.owned[entry.id]
	assert(entry.left == expected, `{entry.id} should have {expected} left`)
end

-- Tabs go in order, types stay together, and the best grade of a type comes first.
local owned =
	{ JunkCannon = 2, ForbiddenCannon = 1, RiotCannon = 1, JunkLeg = 4, GodLeg = 1, JunkPlate = 0, JunkCpu = 1 }
owned.Nonsense = 3
local sorted = Inventory.entries(owned, { { id = "JunkCpu" } })
local order: { string } = {}
for _, entry in sorted do
	table.insert(order, entry.id)
end
assert(table.concat(order, " ") == "GodLeg JunkLeg ForbiddenCannon RiotCannon JunkCannon", table.concat(order, " "))

local weapons = Inventory.entries(owned, { { id = "JunkCpu" } }, "Weapon")
assert(#weapons == 3 and weapons[1].id == "ForbiddenCannon")
assert(#Inventory.entries(owned, { { id = "JunkCpu" } }, "Joint") == 0)

-- Searching looks at the part's name, type, grade and tab, in any case.
local function found(search: string): string
	local ids: { string } = {}
	for _, entry in Inventory.entries(owned, { { id = "JunkCpu" } }, nil, search) do
		table.insert(ids, entry.id)
	end
	return table.concat(ids, " ")
end
assert(found("world") == "ForbiddenCannon", "World-Breaker by name")
assert(found("LEG") == "GodLeg JunkLeg" and found("junk") == "JunkLeg JunkCannon")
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
for at = 1, Inventory.SLOTS + 3 do
	slots = Inventory.remember(slots, ids[at])
end
assert(#slots == Inventory.SLOTS and slots[#slots] == ids[Inventory.SLOTS + 3], "A full bar drops its oldest part")
assert(not table.find(slots, "JunkLeg"))

-- The inventory window lists everything owned, CPUs too, with the best grade first.
local stock = Inventory.stock(owned)
assert(stock[1] == "ForbiddenCannon" and stock[2] == "GodLeg", table.concat(stock, " "))
assert(#stock == 6, "Six kinds of part are owned, without the one at zero and the one that doesn't exist")
assert(table.find(stock, "JunkCpu") ~= nil and table.find(stock, "JunkPlate") == nil)
for at = 2, #stock do
	assert(Parts.list[stock[at - 1]].grade >= Parts.list[stock[at]].grade, "Grades only go down the list")
end
local guns = Inventory.stock(owned, "Weapon")
assert(table.concat(guns, " ") == "ForbiddenCannon RiotCannon JunkCannon", table.concat(guns, " "))
assert(#Inventory.stock(owned, "Joint") == 0 and #Inventory.stock({}) == 0)

print("ok: parts left, tabs, sorting, searching, quick slots and the inventory window's list")
