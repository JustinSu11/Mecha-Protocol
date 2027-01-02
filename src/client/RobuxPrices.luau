--!strict
-- Reads what products cost from Roblox, so the shop always shows the price that the purchase window asks for.
local MarketplaceService = game:GetService("MarketplaceService")

local RobuxPrices = {}

local TRY_AGAIN_AFTER = 30
-- A lookup that failed is tried again after this many seconds, then after twice as many each time, up to the number above.
local FIRST_RETRY = 3

local prices: { [number]: number } = {}
-- What Roblox has answered for, with a price or with "not for sale".
local answered: { [number]: boolean } = {}
local retryAfter: { [number]: number } = {}
-- When each product may be asked for again. Roblox limits how often a game can ask.
local askAgainAt: { [number]: number } = {}

-- The price in Robux, or nothing while it isn't known or the product isn't for sale.
function RobuxPrices.get(product: number): number?
	if not prices[product] and os.clock() >= (askAgainAt[product] or 0) then
		askAgainAt[product] = os.clock() + TRY_AGAIN_AFTER
		task.spawn(function()
			local ok, info = pcall(function()
				return MarketplaceService:GetProductInfoAsync(product, Enum.InfoType.Product)
			end)
			if not ok then
				local wait = retryAfter[product] or FIRST_RETRY
				retryAfter[product] = math.min(wait * 2, TRY_AGAIN_AFTER)
				askAgainAt[product] = os.clock() + wait
				return
			end
			answered[product] = true
			if info.IsForSale and type(info.PriceInRobux) == "number" then
				prices[product] = info.PriceInRobux
			end
		end)
	end
	return prices[product]
end

-- Whether Roblox still has to say what it costs. A shop then says so, and not that the product doesn't exist yet.
function RobuxPrices.isWaiting(product: number): boolean
	return not prices[product] and not answered[product]
end

-- What stands where the price goes while there is none, for a product that exists or doesn't.
function RobuxPrices.without(product: number?): string
	return if product and RobuxPrices.isWaiting(product) then "LOADING PRICE" else "COMING SOON"
end

return RobuxPrices
