--!strict
-- A player looks at the Black Market or buys one of today's offers. Every server shows the same offers.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BlackMarket = require(ReplicatedStorage.Shared.BlackMarket)
local Docks = require(script.Parent.Parent.Docks)
local PlayerData = require(script.Parent.Parent.PlayerData)

local MarketStall = {}

local SHORTEST_GAP = 0.15

local stockedOn = -1
local offers: { BlackMarket.Offer } = {}

-- Offers change at 00:00 UTC.
local function restock(day: number)
	if stockedOn ~= day then
		local random = Random.new(day)
		offers = BlackMarket.stock(function()
			return random:NextInteger(0, 999999) / 1000000
		end)
		stockedOn = day
	end
end

function MarketStall.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "BlackMarket"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- With an ID, buys that offer for the price the player saw. Returns whether it worked, today's offers, which of
	-- them the player already bought, and the seconds until they change. Returns nothing if asked too soon.
	ask.OnServerInvoke = function(
		player: Player,
		id: unknown,
		price: unknown
	): (boolean?, { BlackMarket.Offer }?, { [string]: number }?, number?)
		local clock = os.clock()
		if clock - (last[player] or 0) < SHORTEST_GAP then
			return nil, nil, nil, nil
		end
		last[player] = clock
		local now = os.time()
		local day = now // BlackMarket.DAY
		restock(day)
		local worked = id == nil
		if type(id) == "string" and Docks.isOutOfMatch(player) then
			for _, offer in offers do
				if offer.id == id and offer.price == price then
					worked = PlayerData.buyOffer(player, offer, day)
				end
			end
		end
		return worked, offers, PlayerData.boughtOffers(player, day), BlackMarket.DAY - now % BlackMarket.DAY
	end
end

return MarketStall
