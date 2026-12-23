-- Robux purchases: each one is handed out once, and Roblox only hears about it after it was saved.
local Banners = require("../src/shared/Banners")
local Crates = require("../src/shared/Crates")
local Looks = require("../src/shared/Looks")
local Packs = require("../src/shared/Packs")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local Products = require("../src/shared/Products")
local Purchases = require("../src/shared/Purchases")
local SaveRecord = require("../src/shared/SaveRecord")
local Season = require("../src/shared/Season")
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local shopPalettes: { [string]: boolean } = {}
for _, pack in Paint.packs do
	shopPalettes[pack.id] = pack.season == nil
end
local SOLD_FINISHES = { Rust = true, Tread = true, Foil = true, Concrete = true }

-- Every product gives something that is sold for Robux.
for id, product in Products.list do
	local count = product.count
	assert(id > 0 and id % 1 == 0 and count >= 1 and count % 1 == 0, `Product {id} has a bad number`)
	if product.kind == "Crate" then
		-- All six crates have Robux prices, also the ones that Scrap buys.
		assert(Crates.list[product.id], `Product {id} isn't a crate`)
		assert(count == 1 or count == 3 or count == 10, `Product {id} isn't a bundle of 1, 3 or 10`)
	elseif product.kind == "Palette" then
		assert(shopPalettes[product.id] and count == 1, `Product {id} isn't a palette from the shop`)
		local isLimited = false
		for _, pack in Paint.packs do
			isLimited = isLimited or (pack.id == product.id and pack.limited == true)
		end
		-- Otherwise a limited palette would sell without a number, or a normal one would run out.
		assert((product.limited == true) == isLimited, `Product {id} and its palette disagree about being limited`)
		assert(not (isLimited and product.gift), `Limited palette {id} can be gifted`)
	elseif product.kind == "Finish" then
		assert(SOLD_FINISHES[product.id] and count == 1, `Product {id} isn't a finish from the shop`)
	elseif product.kind == "Banner" then
		assert(Banners.byId[product.id] and count == 1, `Product {id} isn't a kill banner`)
	elseif product.kind == "Pack" then
		assert(Packs.byId[product.id] and count == 1, `Product {id} isn't a pack`)
	elseif product.kind == "Look" then
		assert(Looks.byId[product.id] and count == 1, `Product {id} isn't a mech look`)
	elseif product.kind == "Train" then
		assert(product.id == "Dance" and count == 1, `Product {id} isn't a car of the Getaway`)
	elseif product.kind == "SeasonSkip" then
		assert(count == 1 or count == 10, `Product {id} doesn't skip 1 or 10 levels`)
	elseif product.kind == "ServerBoost" then
		assert((product.id == "Scrap" or product.id == "XP") and count == 1, `Product {id} isn't a server boost`)
		assert(not product.gift, `Boost {id} can be gifted, but it changes the server`)
	elseif product.kind ~= "Part" then
		assert(product.id == "" and count == 1, `Product {id} isn't one of its kind`)
	else
		local part = Parts.list[product.id]
		assert(part and part.grade >= 7, `Product {id} isn't a part that costs Robux`)
		assert(part.grade <= Products.HIGHEST_PART_GRADE, `Product {id} sells a part that only comes from crates`)
		if product.deal then
			assert(not product.gift, `Deal {id} can be gifted`)
			assert(count == 1 and #Products.offers("Part", product.id) > 0, `Deal {id} has no normal product`)
		end
	end
end

-- Everything docs/DESIGN.md sells for Robux has a product, and a gift version where it can be a gift.
local function has(kind: Products.Kind, id: string, count: number, isGift: boolean): boolean
	for _, product in Products.list do
		if
			product.kind == kind
			and product.id == id
			and product.count == count
			and (product.gift == true) == isGift
		then
			return true
		end
	end
	return false
end
for _, id in { "Rustbox", "Lockbox", "Warden", "Doomsday", "Contraband", "Kingpin" } do
	for _, count in { 1, 3, 10 } do
		assert(
			has("Crate", id, count, false) and has("Crate", id, count, true),
			`{count} {id} can't be bought or given`
		)
	end
end
for _, kind in { "StarterPack", "MechSlot", "Overtime", "SeasonPass", "SeasonSkip" } :: { Products.Kind } do
	assert(has(kind, "", 1, false) and has(kind, "", 1, true), `{kind} can't be bought or given`)
end
for _, id in { "Scrap", "XP" } do
	assert(has("ServerBoost", id, 1, false), `The {id} boost can't be bought`)
end
assert(has("Clan", "", 1, false) and has("Banner", "Wreck", 1, false) and has("SeasonSkip", "", 10, false))
for _, pack in Packs.list do
	assert(has("Pack", pack.id, 1, false), `The pack {pack.id} can't be bought`)
end
for id in SOLD_FINISHES do
	assert(has("Finish", id, 1, false), `The finish {id} can't be bought`)
end
for id, isInShop in shopPalettes do
	assert(has("Palette", id, 1, false) == isInShop, `The palette {id} is wrong in the shop`)
end

-- The shop lists the ways to buy a crate from the smallest to the largest. These products are only for this test.
Products.list[901] = { kind = "Crate", id = "Kingpin", count = 10 }
Products.list[902] = { kind = "Crate", id = "Kingpin", count = 1 }
Products.list[903] = { kind = "Part", id = "ExtinctionCannon", count = 1 }
local offers = Products.offers("Crate", "Kingpin")
assert(#offers >= 2 and offers[1].count == 1 and offers[#offers].count == 10)
assert(#Products.offers("Part", "Kingpin") == 0)

-- A deal needs the normal product of its part, and the Parts tab never sells the deal.
Products.list[904] = { kind = "Part", id = "ExtinctionCannon", count = 1, deal = true }
Products.list[905] = { kind = "Part", id = "ExtinctionLeg", count = 1, deal = true }
local deals = Products.deals()
assert(#deals == 1 and deals[1].product == 904 and deals[1].normal == 903)
assert(#Products.offers("Part", "ExtinctionCannon") == 1 and #Products.offers("Part", "ExtinctionLeg") == 0)

local function newSave()
	local _, record = SaveRecord.open(nil, "A", 1000)
	assert(record)
	return record.save
end

-- The same purchase counts once, and two purchases of the same thing count twice.
local save = newSave()
local crates = { kind = "Crate" :: "Crate", id = "Kingpin", count = 5 }
local DAY = 20000
assert(Purchases.add(save, "one", crates, DAY) and not Purchases.add(save, "one", crates, DAY))
assert(save.crates.Kingpin == 5, "A purchase was handed out twice")
assert(Purchases.add(save, "two", crates, DAY) and save.crates.Kingpin == 10)
local cannon = { kind = "Part" :: "Part", id = "ExtinctionCannon", count = 1 }
assert(Purchases.add(save, "three", cannon, DAY) and save.owned.ExtinctionCannon == 1)
-- Only a deal counts as bought from the Black Market, next to what was bought there with Scrap that day.
save.market = { day = DAY, bought = { JunkLeg = 1 } }
assert(Purchases.add(save, "four", cannon, DAY) and not save.market.bought.ExtinctionCannon)
assert(Purchases.add(save, "five", Products.list[904], DAY) and save.owned.ExtinctionCannon == 3)
assert(save.market.bought.ExtinctionCannon == 1 and save.market.bought.JunkLeg == 1)
assert(Purchases.add(save, "six", Products.list[904], DAY + 1))
assert(save.market.day == DAY + 1 and not save.market.bought.JunkLeg)
for number = 1, 200 do
	Purchases.add(save, `more {number}`, crates, DAY)
end
assert(#save.receipts == SaveRecord.MOST_RECEIPTS and save.receipts[#save.receipts] == "more 200")

-- The small items. The numbers are the ones in docs/DESIGN.md.
local function product(kind: Products.Kind, id: string, count: number?): Products.Product
	return { kind = kind, id = id, count = count or 1 }
end
local NOON = DAY * 86400 + 43200
local starter = newSave()
assert(Purchases.isAllowed(starter, product("StarterPack", ""), NOON))
Purchases.add(starter, "pack", product("StarterPack", ""), DAY)
-- 1 Lamp Post, 2 Lift Legs, 3,200 Scrap and a palette. A crate would make the whole pack a paid random item.
assert(starter.owned.StreetRailgun == 1 and starter.owned.StreetLeg == 2 and next(starter.crates) == nil)
assert(Parts.list.StreetRailgun.name == "Lamp Post" and Parts.list.StreetLeg.name == "Lift Leg")
assert(starter.scrap == 3200 and starter.extras.PaletteWasteland == 1)
assert(not Purchases.isAllowed(starter, product("StarterPack", ""), NOON), "The starter pack is sold twice")
assert(not Purchases.isAllowed(starter, product("Palette", "Wasteland"), NOON), "A palette is sold twice")
Purchases.add(starter, "rust", product("Finish", "Rust"), DAY)
assert(starter.extras.FinishRust == 1 and Purchases.isAllowed(starter, product("Finish", "Foil"), NOON))
-- A limited palette keeps the number of the copy, and can't be bought twice or as a gift.
local collector = newSave()
local numbered: Products.Product = { kind = "Palette", id = "Limited", count = 1, limited = true }
assert(Purchases.isAllowed(collector, numbered, NOON))
assert(Purchases.add(collector, "copy", numbered, DAY, false, 37) and collector.extras.PaletteLimited == 37)
assert(not Purchases.isAllowed(collector, numbered, NOON), "A limited palette is sold twice")
local wrapped: Products.Product = { kind = "Palette", id = "Limited", count = 1, limited = true, gift = true }
assert(not Purchases.isAllowed(newSave(), wrapped, NOON), "A limited palette is sold as a gift")
-- A palette they already have, from a friend, turns into 1,600 Scrap.
Purchases.add(starter, "again", product("Palette", "Wasteland"), DAY)
assert(starter.scrap == 4800 and starter.extras.PaletteWasteland == 1)
-- A new slot starts as a copy of the mech they pilot, and changing one leaves the other alone.
Purchases.add(starter, "slot", product("MechSlot", ""), DAY)
assert(#starter.builds == 2 and #starter.builds[2] == #starter.builds[1] and starter.builds[2] ~= starter.builds[1])

-- The dance car is theirs for good. A second one, such as a gift, turns into 20 single rides, about its price: 20 x 249.
local host = newSave()
Purchases.add(host, "car", product("Train", "Dance"), DAY)
assert(host.extras.TrainDance == 1 and not host.extras.TrainRides, "The dance car came with something else")
Purchases.add(host, "second", product("Train", "Dance"), DAY)
assert(host.extras.TrainDance == 1 and host.extras.TrainRides == 20, "A second car isn't 20 rides")
Purchases.add(host, "ride", product("TrainRide", ""), DAY)
assert(host.extras.TrainRides == 21 and not Purchases.add(host, "ride", product("TrainRide", ""), DAY))
assert(host.extras.TrainRides == 21, "One purchase gave two rides")

-- Who can't have random items gets one fixed part for each crate, of the grade in the design doc.
for id, grade in { Rustbox = 3, Lockbox = 4, Warden = 5, Doomsday = 6, Contraband = 8, Kingpin = 9 } do
	local limited = newSave()
	local before = table.clone(limited.owned)
	Purchases.add(limited, "gift", product("Crate", id, 10), DAY, true)
	local parts = 0
	for part, has in limited.owned do
		local more = has - (before[part] or 0)
		parts += more
		assert(more == 0 or Parts.list[part].grade == grade, `{part} came instead of a {id}`)
	end
	assert(parts == 10 and next(limited.crates) == nil, "A restricted player got a crate")
end
local limitedPack = newSave()
Purchases.add(limitedPack, "pack", product("StarterPack", ""), DAY, true)
assert(next(limitedPack.crates) == nil and limitedPack.scrap == 3200)
assert(
	limitedPack.owned.StreetRailgun == 1 and limitedPack.owned.StreetLeg == 2,
	"A restricted player got another pack"
)

-- The pass and skips need a running season whose premium track is finished.
local pass, skip, ten = product("SeasonPass", ""), product("SeasonSkip", "", 1), product("SeasonSkip", "", 10)
local racer = newSave()
assert(not Purchases.isAllowed(racer, pass, NOON) and not Purchases.isAllowed(racer, skip, NOON))
Season.START = DAY
assert(not Purchases.isAllowed(racer, pass, NOON), "The pass is sold without its rewards")
Season.themes[1].isReady = true
assert(Purchases.isAllowed(racer, pass, NOON))
Purchases.add(racer, "pass", pass, DAY)
assert(not Purchases.isAllowed(racer, pass, NOON), "The same season's pass is sold twice")
Purchases.add(racer, "skips", ten, DAY)
-- 10 bought levels on top of the 2 that everyone starts with.
assert(Season.level(racer.season) == 12 and racer.extras.PaletteFreshWeld == 1 and racer.owned.MilitaryLeg == 2)
for number = 1, 3 do
	Purchases.add(racer, `skips {number}`, ten, DAY)
end
Purchases.add(racer, "one", skip, DAY)
assert(Season.level(racer.season) == 43 and not Purchases.isAllowed(racer, ten, NOON), "Too many levels are sold")
assert(Purchases.isAllowed(racer, skip, NOON))
assert(Purchases.isAllowed(racer, { kind = "SeasonPass", id = "", count = 1, gift = true }, NOON))

-- Holiday items are sold from the first day to the last one in UTC. 1796083200 is 2026-12-01 00:00 UTC.
local FIRST_OF_DECEMBER = 1796083200
local advent: Products.Product =
	{ kind = "Palette", id = "Frostbite", count = 1, from = "2026-12-01", to = "2026-12-24" }
for _, case in
	{
		{ FIRST_OF_DECEMBER - 1, false },
		{ FIRST_OF_DECEMBER, true },
		{ FIRST_OF_DECEMBER + 24 * 86400 - 1, true },
		{ FIRST_OF_DECEMBER + 24 * 86400, false },
	} :: { { any } }
do
	assert(Purchases.isAllowed(newSave(), advent, case[1]) == case[2], `Advent at {case[1]}`)
end
Products.list[906] = { kind = "Finish", id = "TestOnly", count = 1, to = "2020-01-01" }
Products.list[907] = { kind = "Finish", id = "TestOnly", count = 1, gift = true }
assert(#Products.offers("Finish", "TestOnly") == 0, "The shop offers an old item, or a gift as the player's own")

-- The real answer to Roblox, with a pretend player and pretend saving.
local service: { [string]: any } = {}
local player = { Parent = true :: any }
local present: any = player
local stored: { [string]: boolean } = {}
local given: { string } = {}
local failures, waits = 0, 0
local leaveAfter = math.huge
local KNOWN = {
	[7] = crates,
	[9] = { kind = "Crate", id = "Kingpin", count = 1, gift = true },
	[10] = { kind = "ServerBoost", id = "Scrap", count = 1 },
	[11] = { kind = "Palette", id = "Limited", count = 1, limited = true },
}
-- The number LimitedShop gives the copy, or nothing while the count can't be stored.
local copy: number? = nil
local numbers: { [string]: number } = {}
local boosts: { string } = {}
-- Each thanks the buyer's game heard: the product, and whether it was a gift.
local thanks: { string } = {}
local friend: number? = 42
local sent: { string } = {}
local canSend = true
local data = {
	wait = function()
		return player.Parent and {} or nil
	end,
	addPurchase = function(_, purchase: string, _, _, number: number?)
		if number then
			numbers[purchase] = number
		end
		if not table.find(given, purchase) then
			table.insert(given, purchase)
		end
	end,
	receiverOf = function()
		return friend
	end,
	hasPurchase = function(_, purchase: string)
		return table.find(given, purchase) ~= nil
	end,
	noteGift = function(_, purchase: string)
		table.insert(given, purchase)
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
local paid: { number } = {}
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
	script = {
		Parent = {
			PlayerData = data,
			-- Counts each purchase the tracking hears about.
			Funnels = {
				paid = function(_, product: number)
					table.insert(paid, product)
				end,
				giftSent = function() end,
			},
			Gifts = {
				send = function(receiver: number, gift: any): boolean
					if canSend then
						table.insert(sent, `{gift.id} to {receiver}`)
					end
					return canSend
				end,
			},
			PurchaseThanks = {
				send = function(_, id: number, isGift: boolean)
					table.insert(thanks, `{id} {isGift}`)
				end,
			},
			ServerBoosts = {
				add = function(_, kind: string)
					table.insert(boosts, kind)
				end,
			},
			LimitedShop = {
				sell = function()
					return copy
				end,
			},
			RandomItemPolicy = {
				wait = function()
					return true
				end,
			},
		},
	},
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
assert(#paid == 1 and paid[1] == 7, "Roblox asked twice, and the tracking counted the purchase twice")
assert(#thanks == 1 and thanks[1] == "7 false", "The buyer wasn't thanked exactly once")
assert(buy("b", 8) == "later" and #given == 1, "An unknown product was confirmed")
-- A gift goes to the friend, once, and only counts once it is in their box.
canSend = false
assert(buy("g", 9) == "later" and not table.find(given, "g"), "A gift that wasn't sent was confirmed")
canSend = true
assert(buy("g", 9) == "granted" and buy("g", 9) == "granted" and #sent == 1 and sent[1] == "g to 42")
assert(#thanks == 2 and thanks[2] == "9 true", "A gift that wasn't sent was thanked for, or one that was wasn't")
friend = nil
assert(buy("h", 9) == "granted" and stored.h and #sent == 1, "A gift without a receiver was lost")
failures = 3
assert(buy("c", 7) == "granted" and stored.c and waits == 3, "A purchase was confirmed before it was saved")
failures, leaveAfter = 100, waits + 2
assert(buy("d", 7) == "later" and not stored.d, "A purchase that was never saved was confirmed")
present = nil
assert(buy("e", 7) == "later" and not table.find(given, "e"), "A purchase went to a player who isn't here")
-- A server boost starts once, however often Roblox asks.
present, leaveAfter, failures = player, math.huge, 0
player.Parent = true
assert(buy("s", 10) == "granted" and buy("s", 10) == "granted", "A boost wasn't confirmed")
assert(#boosts == 1 and boosts[1] == "Scrap", "A boost started twice, or not at all")
-- A limited palette waits until its copy is counted, and is handed out with that number.
assert(buy("n", 11) == "later" and not table.find(given, "n"), "A copy without a number was handed out")
copy = 37
assert(buy("n", 11) == "granted" and numbers.n == 37, "A copy lost its number")
print("ok: each purchase once, confirmed only when saved, and nothing lost when saving fails or the player leaves")
