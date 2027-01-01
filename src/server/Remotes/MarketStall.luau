--!strict
-- A player looks at the Black Market or buys one of today's offers with Scrap. RobuxShop sells the Robux deals.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BlackMarket = require(ReplicatedStorage.Shared.BlackMarket)
local Products = require(ReplicatedStorage.Shared.Products)
local Docks = require(script.Parent.Parent.Docks)
local MarketStock = require(script.Parent.Parent.MarketStock)
local Funnels = require(script.Parent.Parent.Funnels)
local PlayerData = require(script.Parent.Parent.PlayerData)

local MarketStall = {}

local SHORTEST_GAP = 0.15

function MarketStall.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "BlackMarket"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- With an ID, buys that offer for the price the player saw. Returns whether it worked, today's offers, which of
	-- them the player already bought, the seconds until they change, and the Robux deals. Returns nothing if asked too
	-- soon.
	ask.OnServerInvoke = function(
		player: Player,
		id: unknown,
		price: unknown
	): (
		boolean?,
		{ BlackMarket.Offer }?,
		{ [string]: number }?,
		number?,
		{ Products.Deal }?
	)
		local clock = os.clock()
		if clock - (last[player] or 0) < SHORTEST_GAP then
			return nil, nil, nil, nil, nil
		end
		last[player] = clock
		local stock = MarketStock.today()
		local worked = id == nil
		if type(id) == "string" and Docks.isOutOfMatch(player) then
			for _, offer in stock.offers do
				if offer.id == id and offer.price == price then
					worked = PlayerData.buyOffer(player, offer, stock.day)
					Funnels.shopping(player, offer.id, worked, offer.price)
				end
			end
		end
		local left = BlackMarket.DAY - os.time() % BlackMarket.DAY
		return worked, stock.offers, PlayerData.boughtOffers(player, stock.day), left, stock.deals
	end
end

return MarketStall
