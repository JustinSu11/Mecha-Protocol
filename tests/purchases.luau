-- Robux purchases: each one is handed out once, and Roblox only hears about it after it was saved.
local Crates = require("../src/shared/Crates")
local Parts = require("../src/shared/Parts")
local Products = require("../src/shared/Products")
local Purchases = require("../src/shared/Purchases")
local SaveRecord = require("../src/shared/SaveRecord")
local fs = require("@lune/fs")
local luau = require("@lune/luau")

-- Every product gives something that is sold for Robux.
for id, product in Products.list do
	local count = product.count
	assert(id > 0 and id % 1 == 0 and count >= 1 and count % 1 == 0, `Product {id} has a bad number`)
	if product.kind == "Crate" then
		assert(Crates.list[product.id] and Crates.list[product.id].paid, `Product {id} isn't a Robux crate`)
	else
		local part = Parts.list[product.id]
		assert(part and part.grade >= 7, `Product {id} isn't a part that costs Robux`)
		assert(part.grade <= Products.HIGHEST_PART_GRADE, `Product {id} sells a part that only comes from crates`)
	end
end

-- The shop lists the ways to buy a crate from the smallest to the largest. These products are only for this test.
Products.list[901] = { kind = "Crate", id = "Kingpin", count = 10 }
Products.list[902] = { kind = "Crate", id = "Kingpin", count = 1 }
Products.list[903] = { kind = "Part", id = "ExtinctionCannon", count = 1 }
local offers = Products.offers("Crate", "Kingpin")
assert(#offers >= 2 and offers[1].count == 1 and offers[#offers].count == 10)
assert(#Products.offers("Part", "Kingpin") == 0)

local function newSave()
	local _, record = SaveRecord.open(nil, "A", 1000)
	assert(record)
	return record.save
end

-- The same purchase counts once, and two purchases of the same thing count twice.
local save = newSave()
local crates = { kind = "Crate" :: "Crate", id = "Kingpin", count = 5 }
assert(Purchases.add(save, "one", crates) and not Purchases.add(save, "one", crates))
assert(save.crates.Kingpin == 5, "A purchase was handed out twice")
assert(Purchases.add(save, "two", crates) and save.crates.Kingpin == 10)
assert(Purchases.add(save, "three", { kind = "Part", id = "GodCannon", count = 1 }) and save.owned.GodCannon == 1)
for number = 1, 200 do
	Purchases.add(save, `more {number}`, crates)
end
assert(#save.receipts == SaveRecord.MOST_RECEIPTS and save.receipts[#save.receipts] == "more 200")

-- The real answer to Roblox, with a pretend player and pretend saving.
local service: { [string]: any } = {}
local player = { Parent = true :: any }
local present: any = player
local stored: { [string]: boolean } = {}
local given: { string } = {}
local failures, waits = 0, 0
local leaveAfter = math.huge
local KNOWN = { [7] = crates }
local data = {
	wait = function()
		return player.Parent and {} or nil
	end,
	addPurchase = function(_, purchase: string)
		if not table.find(given, purchase) then
			table.insert(given, purchase)
		end
	end,
	store = function(): boolean
		if failures > 0 then
			failures -= 1
			return false
		end
		for _, purchase in given do
			stored[purchase] = true
		end
		return true
	end,
}
local services = {
	MarketplaceService = service,
	Players = {
		GetPlayerByUserId = function()
			return present
		end,
	},
	ReplicatedStorage = { Shared = { Products = { list = KNOWN } } },
}
local environment = {
	game = {
		GetService = function(_, name: string)
			return (services :: any)[name]
		end,
	},
	script = { Parent = { PlayerData = data } },
	require = function(module: any)
		return module
	end,
	Enum = { ProductPurchaseDecision = { PurchaseGranted = "granted", NotProcessedYet = "later" } },
	task = {
		wait = function()
			waits += 1
			if waits >= leaveAfter then
				player.Parent = nil
			end
		end,
	},
	warn = function() end,
}
luau.load(fs.readFile("src/server/Receipts.luau"), { environment = environment })().start()
local function buy(purchase: string, id: number): string
	return service.ProcessReceipt({ PlayerId = 1, ProductId = id, PurchaseId = purchase })
end

assert(buy("a", 7) == "granted" and stored.a, "A purchase wasn't handed out")
assert(buy("a", 7) == "granted" and #given == 1, "Roblox asked twice, and it was given twice")
assert(buy("b", 8) == "later" and #given == 1, "An unknown product was confirmed")
failures = 3
assert(buy("c", 7) == "granted" and stored.c and waits == 3, "A purchase was confirmed before it was saved")
failures, leaveAfter = 100, waits + 2
assert(buy("d", 7) == "later" and not stored.d, "A purchase that was never saved was confirmed")
present = nil
assert(buy("e", 7) == "later" and not table.find(given, "e"), "A purchase went to a player who isn't here")
print("ok: each purchase once, confirmed only when saved, and nothing lost when saving fails or the player leaves")
