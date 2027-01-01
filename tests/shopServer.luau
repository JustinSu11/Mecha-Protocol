--!strict
-- The server sells nothing that gives the buyer nothing (2027-01-01). Where paid random items aren't allowed, the XP an
-- XP boost adds only counts for a season (see MatchPay), so with none running that boost isn't sold there. The real
-- RobuxShop runs here against stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Products = require("../src/shared/Products")

local START = require("../src/shared/Season").START

local allowed, clock = false, 0
local isRunning = false
local invoke: (player: any, id: unknown) -> boolean
local opened: { number } = {}

local function signal(): any
	return { Connect = function() end }
end
local services: { [string]: any } = {
	MarketplaceService = {
		PromptProductPurchase = function(_, _, id: number)
			table.insert(opened, id)
		end,
		PromptProductPurchaseFinished = signal(),
	},
	Players = { PlayerRemoving = signal() },
	ReplicatedStorage = {
		Shared = { Looks = "Looks", Products = "Products", Season = "Season" },
		FindFirstChild = function() end,
	},
}
local server: { [string]: any } = {
	Docks = {
		isOutOfMatch = function()
			return true
		end,
	},
	PlayerData = {
		canBuy = function()
			return true
		end,
	},
	RandomItemPolicy = {
		allows = function()
			return allowed
		end,
	},
	Funnels = { prompted = function() end, refused = function() end },
	LimitedShop = {},
	MarketStock = {},
}
local real = require("../src/shared/Season")
local modules: { [string]: any } = {
	Looks = require("../src/shared/Looks"),
	Products = Products,
	Season = {
		on = function(day: number): number?
			return if isRunning then 1 else real.on(day)
		end,
	},
}
local parent = setmetatable({}, {
	__index = function(_, name: string)
		return name
	end,
})
local RobuxShop = luau.load(luau.compile(fs.readFile("src/server/Remotes/RobuxShop.luau")), {
	environment = setmetatable({
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = { Parent = { Parent = parent } },
		require = function(name: string): any
			return modules[name] or server[name]
		end,
		Instance = {
			new = function()
				return setmetatable({}, {
					__newindex = function(self, key, value)
						if key == "OnServerInvoke" then
							invoke = value
						else
							rawset(self, key, value)
						end
					end,
				})
			end,
		},
		os = {
			clock = function()
				return clock
			end,
			time = os.time,
		},
	}, { __index = getfenv() }),
})()
RobuxShop.start()

local player = { GetAttribute = function() end }
local function buy(kind: Products.Kind, id: string): boolean
	clock += 5
	local offer = assert(Products.offers(kind, id)[1], `No product for {kind} {id}`)
	local before = #opened
	local answer = invoke(player, offer.product)
	assert((#opened > before) == answer, "The answer isn't whether Roblox's window opened")
	return answer
end

assert(START == nil, "A season has a start now: let this test set the day itself")
assert(not buy("ServerBoost", "XP"), "An XP boost is sold to a player it gives nothing")
assert(buy("ServerBoost", "Scrap"), "The Scrap boost isn't sold there any more")
allowed = true
assert(buy("ServerBoost", "XP"), "The XP boost isn't sold where paid random items are allowed")
-- While a season runs, the boosted XP counts for it, so the boost gives something everywhere.
allowed, isRunning = false, true
assert(buy("ServerBoost", "XP"), "The XP boost isn't sold during a season")
print("ok: the XP boost is only sold where it gives something")
