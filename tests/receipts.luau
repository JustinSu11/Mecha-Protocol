-- A purchase that arrives while a player is on the way to another server. Runs the real PlayerData and Receipts. Roblox
-- never sends a purchase again once it was answered as granted, so that answer needs the purchase in the save.
-- See "Matches on their own servers" in docs/DESIGN.md: "A purchase that arrives just then is handed out on the next
-- server."
local StandIns = require("./lib/standIns")

local OVERTIME, OVERTIME_GIFT = 3750278421, 3750279404
local CRATE, LIMITED, BOOST = 3750277794, 3750278444, 3750278426
local GRANTED, LATER = "ProductPurchaseDecision.PurchaseGranted", "ProductPurchaseDecision.NotProcessedYet"
local FRIEND = 99

local silent = StandIns.silent()
-- Runs once, while Receipts waits for something.
local meanwhile: (() -> ())? = nil
local function pause()
	local run = meanwhile
	if run then
		meanwhile = nil
		run()
	end
end
local boosts = 0
-- Purchase numbers in the friend's gift box, which keeps each one once.
local box: { [string]: boolean } = {}

local world = StandIns.server({
	["server/Admins"] = {
		isAdmin = function()
			return false
		end,
	},
	["server/Tracking"] = silent,
	["server/Funnels"] = silent,
	["server/PurchaseThanks"] = silent,
	["server/ClanHall"] = silent,
	["server/LimitedShop"] = {
		sell = function()
			pause()
			return 7
		end,
	},
	["server/RandomItemPolicy"] = {
		wait = function()
			pause()
			return true
		end,
	},
	["server/Gifts"] = {
		send = function(_: number, gift: { id: string })
			box[gift.id] = true
			pause()
			return true
		end,
	},
	["server/ServerBoosts"] = {
		add = function()
			boosts += 1
		end,
	},
})

-- Whether the saves can't be written right now.
local isDown = false
local stores = world.services.DataStoreService
local real = stores.GetDataStore
stores.GetDataStore = function(self: any, name: string): any
	local store = real(self, name)
	local update = store.UpdateAsync
	return setmetatable({
		UpdateAsync = function(_: any, key: string, change: any): any
			if isDown then
				error("502: API Services rejected the request")
			end
			return update(store, key, change)
		end,
	}, { __index = store })
end

local PlayerData = world.load("server/PlayerData")
PlayerData.start()
world.load("server/Receipts").start()
local process = world.services.MarketplaceService.ProcessReceipt

local ids = 0
local function join(): any
	ids += 1
	local player = world.join(ids)
	world.pass(1)
	assert(PlayerData.get(player), "Their save didn't load")
	return player
end

-- Sends a purchase, as Roblox does. `answer` is set once the game answers.
local function buy(player: any, product: number, purchase: string): { answer: any }
	local sending = { answer = nil :: any }
	local thread = coroutine.create(function()
		sending.answer = process({ PlayerId = player.UserId, ProductId = product, PurchaseId = purchase })
	end)
	local ok, problem = coroutine.resume(thread)
	assert(ok, problem)
	world.pass(1)
	return sending
end

local function stored(player: any): any
	return world.stored.Players[`player_{player.UserId}`].save
end
local function has(player: any, purchase: string): boolean
	return table.find(stored(player).receipts, purchase) ~= nil
end

-- A purchase is granted once. A second delivery is answered without giving it again.
local anna = join()
assert(buy(anna, OVERTIME, "a").answer == GRANTED and has(anna, "a"), "A normal purchase wasn't granted")
local given = StandIns.copy(stored(anna).extras)
assert(next(given), "Nothing was given")
assert(buy(anna, OVERTIME, "a").answer == GRANTED, "The second delivery wasn't answered")
assert(StandIns.copy(stored(anna).extras).Overtime == given.Overtime, "It was given twice")

-- A gift goes into the friend's box, and the buyer's purchase counts as handed out.
PlayerData.planGift(anna, OVERTIME_GIFT, FRIEND)
assert(buy(anna, OVERTIME_GIFT, "gift").answer == GRANTED, "A gift wasn't granted")
assert(box.gift and has(anna, "gift"), "The gift isn't noted")
assert(stored(anna).extras.Overtime == given.Overtime, "The buyer got their own gift")

-- The save goes to another server while the game waits for something: nothing is granted, and nothing was answered
-- as granted even when the move fails afterwards and the save comes back.
for _, case in { { LIMITED, "limited" }, { CRATE, "crate" }, { OVERTIME_GIFT, "moving gift" } } do
	local product, purchase = case[1] :: number, case[2] :: string
	local player = join()
	if product == OVERTIME_GIFT then
		PlayerData.planGift(player, product, FRIEND)
	end
	meanwhile = function()
		assert(PlayerData.handOver(player), "The save wasn't handed over")
	end
	local sending = buy(player, product, purchase)
	assert(meanwhile == nil, `The {purchase} purchase waited for nothing`)
	assert(sending.answer == LATER, `A {purchase} purchase during a hand-over was answered {sending.answer}`)
	assert(not has(player, purchase), "The handed-over save has a purchase that wasn't finished")
	assert(PlayerData.takeBack(player))
	world.pass(20)
	assert(sending.answer == LATER, `The {purchase} purchase was granted without being in the save`)
	assert(buy(player, product, purchase).answer == GRANTED and has(player, purchase), "It was lost")
end

-- The save is handed over while the game still tries to store the purchase: the purchase travels in the save, this
-- server answers "later", and the next one only answers.
local ben = join()
isDown = true
local sending = buy(ben, BOOST, "boost")
assert(sending.answer == nil and boosts == 1, "It didn't try to store the purchase again")
isDown = false
assert(PlayerData.handOver(ben) and has(ben, "boost"), "The purchase didn't travel with the save")
world.pass(20)
assert(sending.answer == LATER, `After the hand-over the answer was {sending.answer}`)
assert(PlayerData.takeBack(ben))
assert(buy(ben, BOOST, "boost").answer == GRANTED and boosts == 1, "The boost ran twice, or was never answered")

-- The same when the player is gone before it could be stored.
local cara = join()
isDown = true
local left = buy(cara, OVERTIME, "left")
world.leave(cara)
world.pass(60)
assert(left.answer == LATER, "It never gave up on a player who left")
isDown = false

assert(#world.errors == 0, table.concat(world.errors, "\n"))
print("receipts: ok")
