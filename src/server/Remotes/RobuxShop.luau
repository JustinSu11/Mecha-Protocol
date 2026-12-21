--!strict
-- A player asks to buy something for Robux. Roblox then shows its own purchase window, and Receipts hands it out.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Products = require(ReplicatedStorage.Shared.Products)
local Docks = require(script.Parent.Parent.Docks)
local LimitedShop = require(script.Parent.Parent.LimitedShop)
local MarketStock = require(script.Parent.Parent.MarketStock)
local Funnels = require(script.Parent.Parent.Funnels)
local PlayerData = require(script.Parent.Parent.PlayerData)
local RandomItemPolicy = require(script.Parent.Parent.RandomItemPolicy)

local RobuxShop = {}

local SHORTEST_GAP = 1

-- Whether a deal is in the Black Market today and the player hasn't bought it yet.
local function isOnSale(player: Player, product: number): boolean
	local stock = MarketStock.today()
	for _, deal in stock.deals do
		if deal.product == product then
			return not PlayerData.boughtOffers(player, stock.day)[deal.id]
		end
	end
	return false
end

-- Notes who a gift is for. Returns false if it can't be given to them.
local function plan(player: Player, product: number, receiver: unknown): boolean
	if type(receiver) ~= "number" or receiver < 1 or receiver % 1 ~= 0 or receiver == player.UserId then
		return false
	end
	local ok, isFriend = pcall(function()
		return player:IsFriendsWithAsync(receiver)
	end)
	if not ok or not isFriend then
		return false
	end
	PlayerData.planGift(player, product, receiver)
	-- The purchase can arrive on another server, so the friend has to be stored before the player pays.
	return PlayerData.store(player)
end

-- Whether a product holds crates for someone who may have them. The starter pack has fixed parts for a restricted buyer.
local function isRandom(product: Products.Product): boolean
	return product.kind == "Crate" or (product.kind == "StarterPack" and product.gift == true)
end

function RobuxShop.start()
	local buy = Instance.new("RemoteFunction")
	buy.Name = "BuyProduct"
	buy.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- `receiver` is the user ID of the friend a gift is for. Returns whether the purchase window opens.
	buy.OnServerInvoke = function(player: Player, id: unknown, receiver: unknown): boolean
		local now = os.clock()
		local product = if type(id) == "number" then Products.list[id] else nil
		if type(id) ~= "number" or not product or now - (last[player] or 0) < SHORTEST_GAP then
			return false
		end
		last[player] = now
		if not Docks.isOutOfMatch(player) or not PlayerData.canBuy(player, product) then
			return false
		end
		-- A pilot in a clan, or with a clan paid for and not started yet, doesn't need another.
		local credits = player:GetAttribute("ClanCredits")
		if
			product.kind == "Clan" and (player:GetAttribute("ClanId") or (typeof(credits) == "number" and credits > 0))
		then
			return false
		end
		if isRandom(product) and not RandomItemPolicy.allows(player) then
			return false
		end
		if product.deal and not isOnSale(player, id) then
			return false
		end
		if product.gift and not plan(player, id, receiver) then
			return false
		end
		if product.limited and not LimitedShop.hold(player, product.id) then
			return false
		end
		local ok, problem = pcall(function()
			MarketplaceService:PromptProductPurchase(player, id)
		end)
		if ok then
			Funnels.prompted(player, id, product.kind)
		else
			if product.limited then
				LimitedShop.release(player.UserId, product.id)
			end
			warn(`The purchase window for product {id} didn't open: {problem}`)
		end
		return ok
	end
end

return RobuxShop
