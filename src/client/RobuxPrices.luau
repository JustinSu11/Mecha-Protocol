--!strict
-- Reads what products cost from Roblox, so the shop always shows the price that the purchase window asks for.
local MarketplaceService = game:GetService("MarketplaceService")

local RobuxPrices = {}

local TRY_AGAIN_AFTER = 30

local prices: { [number]: number } = {}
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
			if ok and info.IsForSale and type(info.PriceInRobux) == "number" then
				prices[product] = info.PriceInRobux
			end
		end)
	end
	return prices[product]
end

return RobuxPrices
