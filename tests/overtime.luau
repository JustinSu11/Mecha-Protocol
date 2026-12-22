--!strict
-- Overtime as Justin picked it on 2026-12-22: double match Scrap for 5 fights, for 49 Robux. Looted Scrap is never doubled.
local Overtime = require("../src/shared/Overtime")
local Products = require("../src/shared/Products")
local Purchases = require("../src/shared/Purchases")
local SaveRecord = require("../src/shared/SaveRecord")

local _, record = SaveRecord.open(nil, "A", 1000)
assert(record)
local save = record.save
local product: Products.Product = { kind = "Overtime", id = "", count = 1 }

assert(Overtime.use(save.extras, 1600) == 0, "Nobody gets double Scrap without buying it")
assert(
	Purchases.add(save, "one", product, 20000) and Overtime.left(save.extras) == 5,
	"One purchase should last 5 fights"
)
assert(not Purchases.add(save, "one", product, 20000) and Overtime.left(save.extras) == 5, "Handed out twice")

-- The normal pay once more makes it double. A fight without pay, such as one without damage, costs nothing.
assert(Overtime.use(save.extras, 1600) == 1600 and Overtime.left(save.extras) == 4)
assert(Overtime.use(save.extras, 0) == 0 and Overtime.left(save.extras) == 4, "A fight without pay used one up")

-- It can be bought again while some is left, and adds up.
assert(Purchases.isAllowed(save, product, 20000 * 86400), "Overtime can't be bought twice")
assert(Purchases.add(save, "two", product, 20000) and Overtime.left(save.extras) == 9)
for _ = 1, 9 do
	assert(Overtime.use(save.extras, 100) == 100)
end
assert(Overtime.use(save.extras, 100) == 0 and Overtime.left(save.extras) == 0, "It should end after its fights")
assert(Purchases.isAllowed(save, product, 20000 * 86400), "Overtime can't be bought once it ran out")

print("overtime: ok")
