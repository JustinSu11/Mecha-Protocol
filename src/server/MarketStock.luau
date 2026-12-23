--!strict
-- Today's Black Market. Every server has the same stock, and it changes at 00:00 UTC.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BlackMarket = require(ReplicatedStorage.Shared.BlackMarket)
local HeldParts = require(ReplicatedStorage.Shared.HeldParts)
local Products = require(ReplicatedStorage.Shared.Products)

local MarketStock = {}

-- `offers` cost Scrap and `deals` cost Robux. `day` counts days since 1970.
export type Stock = { day: number, offers: { BlackMarket.Offer }, deals: { Products.Deal } }

local stock: Stock = { day = -1, offers = {}, deals = {} }

function MarketStock.today(): Stock
	local day = os.time() // BlackMarket.DAY
	if stock.day ~= day then
		local random = Random.new(day)
		local function roll(): number
			return random:NextInteger(0, 999999) / 1000000
		end
		local held = HeldParts.read(workspace:GetAttribute("HeldParts"))
		local offers = BlackMarket.stock(roll, held)
		stock = { day = day, offers = offers, deals = BlackMarket.pickDeals(Products.deals(), roll, held) }
	end
	return stock
end

return MarketStock
