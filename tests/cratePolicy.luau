--!strict
-- Runs the real RandomItemPolicy, Receipts and Gifts with a policy check that fails at first. Until Roblox answers,
-- nobody knows whether a player may have crates, so what they paid for waits as crates and never turns into parts.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local GiftBox = require("../src/server/GiftBox")
local Products = require("../src/shared/Products")
local Purchases = require("../src/shared/Purchases")
local SaveRecord = require("../src/shared/SaveRecord")

local KINGPIN_10, KINGPIN_10_GIFT, SKIP_GIFT = 3750277869, 3750279617, 0
for id, product in Products.list do
	if product.kind == "SeasonSkip" and product.gift and product.count == 1 then
		SKIP_GIFT = id
	end
end
assert(SKIP_GIFT ~= 0, "There is no gift without crates to send")

-- Time only moves when the test says so.
local now = 0
local sleeping: { { at: number, run: thread } } = {}
local function spawn(run: any, ...: any)
	assert(coroutine.resume(coroutine.create(run), ...))
end
local function sleep(seconds: number?)
	table.insert(sleeping, { at = now + (seconds or 0.03), run = coroutine.running() })
	coroutine.yield()
end
local function pass(seconds: number)
	local stop = now + seconds
	while true do
		local first: number? = nil
		for index, one in sleeping do
			if one.at <= stop and (not first or one.at < sleeping[first].at) then
				first = index
			end
		end
		if not first then
			break
		end
		local one = table.remove(sleeping, first) :: any
		now = math.max(now, one.at)
		assert(coroutine.resume(one.run))
	end
	now = stop
end

-- What Roblox says about the player, or nothing while the check fails.
local restricted: boolean? = nil
local checks = 0

local attributes: { [string]: any } = {}
local player = {
	UserId = 1,
	Parent = true :: any,
	SetAttribute = function(_, key: string, value: any)
		attributes[key] = value
	end,
}
local joined: { (any) -> () } = {}
local leaving: { (any) -> () } = {}
local Players = {
	PlayerAdded = {
		Connect = function(_, run)
			table.insert(joined, run)
		end,
	},
	PlayerRemoving = {
		Connect = function(_, run)
			table.insert(leaving, run)
		end,
	},
	GetPlayers = function()
		return {}
	end,
	GetPlayerByUserId = function(_, id: number)
		return if id == player.UserId and player.Parent then player else nil
	end,
}
local box: unknown = nil
local store = {
	GetAsync = function()
		return box
	end,
	UpdateAsync = function(_, _, change)
		local changed = change(box)
		if changed ~= nil then
			box = changed
		end
	end,
}
local services: { [string]: any } = {
	Players = Players,
	PolicyService = {
		GetPolicyInfoForPlayerAsync = function()
			checks += 1
			assert(restricted ~= nil, "503")
			return { ArePaidRandomItemsRestricted = restricted }
		end,
	},
	MarketplaceService = {},
	DataStoreService = {
		GetDataStore = function()
			return store
		end,
	},
	ReplicatedStorage = { Shared = { Products = Products } },
}

local _, record = SaveRecord.open(nil, "test", 1800000000)
local save = assert(record).save
local data = {
	wait = function()
		return player.Parent and save or nil
	end,
	isVisiting = function()
		return false
	end,
	receiverOf = function()
		return nil
	end,
	get = function()
		return player.Parent and save or nil
	end,
	hasPurchase = function(_, purchase: string)
		return table.find(save.receipts, purchase) ~= nil
	end,
	addPurchase = function(_, purchase: string, product, isRestricted: boolean, number: number?)
		Purchases.add(save, purchase, product, 20000, isRestricted, number)
	end,
	store = function()
		return true
	end,
}

local nothing = setmetatable({}, {
	__index = function()
		return function() end
	end,
})
local modules: { [string]: any } = { PlayerData = data, GiftBox = GiftBox }
local function load(name: string): any
	return luau.load(fs.readFile(`src/server/{name}.luau`), {
		environment = {
			game = {
				GetService = function(_, service: string)
					return services[service]
				end,
			},
			script = {
				Parent = setmetatable({}, {
					__index = function(_, module: string)
						return modules[module] or nothing
					end,
				}),
			},
			require = function(module: any)
				return module
			end,
			task = { wait = sleep, spawn = spawn },
			warn = function() end,
			Enum = { ProductPurchaseDecision = { NotProcessedYet = "later", PurchaseGranted = "granted" } },
		},
	})()
end
local RandomItemPolicy = load("RandomItemPolicy")
modules.RandomItemPolicy = RandomItemPolicy
local Receipts = load("Receipts")
local Gifts = load("Gifts")
RandomItemPolicy.start()
Receipts.start()
Gifts.start()

local function join()
	player.Parent = true
	for _, run in joined do
		spawn(run, player)
	end
end
local function leave()
	for _, run in leaving do
		spawn(run, player)
	end
	player.Parent = nil
	pass(200)
end
local function buy(purchase: string, id: number): () -> string?
	local answer: string? = nil
	spawn(function()
		answer = services.MarketplaceService.ProcessReceipt({ PlayerId = 1, ProductId = id, PurchaseId = purchase })
	end)
	return function()
		return answer
	end
end
local function hasParts(): boolean
	return next(save.owned) ~= nil
end
save.owned = {}

-- The check keeps failing. A gift of crates waits in its box, and one without crates arrives.
box = { { id = "crates", product = KINGPIN_10_GIFT, from = 2 }, { id = "skip", product = SKIP_GIFT, from = 2 } }
join()
local paid = buy("paid", KINGPIN_10)
pass(60)
assert(paid() == "later", "A paid crate wasn't left for Roblox to send again")
assert(not save.crates.Kingpin and not hasParts(), "Paid or gifted crates were handed out without an answer")
assert(table.find(save.receipts, "skip"), "A gift without crates waited for the policy")
assert(#(box :: any) == 1 and (box :: any)[1].id == "crates", "A gift of crates didn't stay in the box")
assert(attributes.CanBuyCrates == nil and not RandomItemPolicy.allows(player), "Unknown was taken as an answer")

-- It keeps asking, but less and less often.
local early = checks
pass(600)
assert(checks > early, "The check gave up")
assert(checks - early <= 600 / 30, "The check doesn't wait longer between tries")

-- Roblox answers that the player may have crates: everything arrives as crates.
restricted = false
pass(200)
assert(attributes.CanBuyCrates == true and RandomItemPolicy.allows(player), "A late answer wasn't used")
assert(save.crates.Kingpin == 10, "The gifted crates didn't arrive")
local again = buy("paid", KINGPIN_10)
pass(1)
assert(again() == "granted" and save.crates.Kingpin == 20 and not hasParts(), "The paid crates didn't arrive")

-- Someone who leaves before the answer keeps their gift in the box.
leave()
restricted = nil
box = { { id = "later", product = KINGPIN_10_GIFT, from = 2 } }
join()
leave()
assert(not table.find(save.receipts, "later") and not hasParts(), "A player who left got parts for their crates")

-- A real restriction still turns crates into parts.
restricted = true
join()
local swapped = buy("swapped", KINGPIN_10)
pass(1)
assert(swapped() == "granted" and save.crates.Kingpin == 20 and hasParts(), "A restricted player got crates")
assert(table.find(save.receipts, "later") and attributes.CanBuyCrates == false)
print("ok: crates wait while the policy is unknown, and only a real restriction turns them into parts")
