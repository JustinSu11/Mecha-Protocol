-- A price that Roblox didn't send on the first try comes back within seconds, and until then the shop says it is loading.
-- Before 2027-01-01 one failed answer made everything for Robux read "COMING SOON" for 30 seconds, as if it didn't exist.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local GOOD, HIDDEN = 11, 12
local now = 100
local isDown = true
local asked: { [number]: number } = {}
local market = {
	GetProductInfoAsync = function(_, product: number)
		asked[product] = (asked[product] or 0) + 1
		if isDown then
			error("Roblox didn't answer")
		end
		return { IsForSale = product == GOOD, PriceInRobux = if product == GOOD then 49 else nil }
	end,
}
local RobuxPrices = luau.load(fs.readFile("src/client/RobuxPrices.luau"), {
	environment = {
		game = {
			GetService = function()
				return market
			end,
		},
		Enum = { InfoType = { Product = 1 } },
		os = {
			clock = function()
				return now
			end,
		},
		task = {
			spawn = function(run)
				run()
			end,
		},
	},
})()

assert(RobuxPrices.get(GOOD) == nil and RobuxPrices.isWaiting(GOOD))
assert(RobuxPrices.without(GOOD) == "LOADING PRICE", "A price on its way reads as if the product doesn't exist yet")
RobuxPrices.get(GOOD)
assert(asked[GOOD] == 1, "Every frame asks Roblox again")

-- Roblox stays silent for a minute: the tries get further apart.
for _ = 1, 60 do
	now += 1
	RobuxPrices.get(GOOD)
end
assert(asked[GOOD] >= 4 and asked[GOOD] <= 6, `Roblox was asked {asked[GOOD]} times in a minute`)

-- It is back: a product that was never asked before has its price at once, and one that failed once within 5 seconds.
RobuxPrices.get(HIDDEN)
isDown = false
for _ = 1, 5 do
	now += 1
	RobuxPrices.get(HIDDEN)
end
assert(asked[HIDDEN] == 2, "A failed price isn't asked for again within 5 seconds")
-- Roblox said that this one isn't for sale, so nothing is loading.
assert(not RobuxPrices.isWaiting(HIDDEN) and RobuxPrices.without(HIDDEN) == "COMING SOON")
assert(RobuxPrices.without(nil) == "COMING SOON")
now += 30
assert(RobuxPrices.get(GOOD) == 49 or RobuxPrices.get(GOOD) == 49)
assert(not RobuxPrices.isWaiting(GOOD))
print("Robux prices OK")
