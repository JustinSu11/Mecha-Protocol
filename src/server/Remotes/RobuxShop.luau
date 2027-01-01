--!strict
-- A player asks to buy something for Robux. Roblox then shows its own purchase window, and Receipts hands it out.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Looks = require(ReplicatedStorage.Shared.Looks)
local Products = require(ReplicatedStorage.Shared.Products)
local Season = require(ReplicatedStorage.Shared.Season)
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

-- Whether the pieces of every mech look in this product are in the place. The shop hides its card until then.
local function hasPieces(product: Products.Product): boolean
	local models = ReplicatedStorage:FindFirstChild("LookModels")
	for _, look in Looks.list do
		local isIn = (product.kind == "Look" and product.id == look.id)
			or (product.kind == "Pack" and product.id == "Looks")
		if isIn and not (models and models:FindFirstChild(look.id)) then
			return false
		end
	end
	return true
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

-- Opens Roblox's purchase window, if the player may buy the product. Returns whether it opened.
local function prompt(player: Player, id: number, product: Products.Product, receiver: unknown): boolean
	if not Docks.isOutOfMatch(player) or not PlayerData.canBuy(player, product) or not hasPieces(product) then
		return false
	end
	-- A pilot in a clan, or with a clan paid for and not started yet, doesn't need another.
	local credits = player:GetAttribute("ClanCredits")
	if product.kind == "Clan" and (player:GetAttribute("ClanId") or (typeof(credits) == "number" and credits > 0)) then
		return false
	end
	if product.kind == "Crate" and not RandomItemPolicy.allows(player) then
		return false
	end
	-- Where paid random items aren't allowed, boosted XP only counts for a season (see MatchPay), so with none running an
	-- XP boost would give this player nothing.
	local isXpBoost = product.kind == "ServerBoost" and product.id == "XP"
	if isXpBoost and not Season.on(os.time() // 86400) and not RandomItemPolicy.allows(player) then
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
		Funnels.prompted(player, id, product.kind, product.id)
	else
		if product.limited then
			LimitedShop.release(player.UserId, product.id)
		end
		warn(`The purchase window for product {id} didn't open: {problem}`)
	end
	return ok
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
		local opens = prompt(player, id, product, receiver)
		if not opens then
			Funnels.refused(player, product.kind, product.id)
		end
		return opens
	end
	-- Only for the analytics, which want to know that a window closed with nothing bought. Purchases come from Receipts.
	MarketplaceService.PromptProductPurchaseFinished:Connect(function(user: number, id: number, isPurchased: boolean)
		local player = Players:GetPlayerByUserId(user)
		if player and not isPurchased then
			Funnels.closedWindow(player, id)
		end
	end)
end

return RobuxShop
