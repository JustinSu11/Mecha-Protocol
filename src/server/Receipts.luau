--!strict
-- Answers Roblox when a player paid Robux. Roblox sends a purchase again until it hears that it was handed out, so
-- that answer only goes out once the purchase is stored.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Products = require(ReplicatedStorage.Shared.Products)
local Funnels = require(script.Parent.Funnels)
local ClanHall = require(script.Parent.ClanHall)
local Gifts = require(script.Parent.Gifts)
local LimitedShop = require(script.Parent.LimitedShop)
local PlayerData = require(script.Parent.PlayerData)
local RandomItemPolicy = require(script.Parent.RandomItemPolicy)
local PurchaseThanks = require(script.Parent.PurchaseThanks)
local ServerBoosts = require(script.Parent.ServerBoosts)

local Receipts = {}

local SAVE_AGAIN_AFTER = 10

type Receipt = { PlayerId: number, ProductId: number, PurchaseId: string, CurrencySpent: number? }

local function process(receipt: Receipt): Enum.ProductPurchaseDecision
	local later = Enum.ProductPurchaseDecision.NotProcessedYet
	local product = Products.list[receipt.ProductId]
	if not product then
		warn(`Product {receipt.ProductId} was bought, but the game doesn't know what it gives`)
		return later
	end
	-- A new clan is kept in the clan records, so it works even when the buyer has left.
	if product.kind == "Clan" then
		local ok, stored, isNew = pcall(ClanHall.credit, receipt.PlayerId, receipt.PurchaseId)
		if not ok or not stored then
			return later
		end
		local buyer = Players:GetPlayerByUserId(receipt.PlayerId)
		if buyer and isNew then
			Funnels.paid(buyer, receipt.ProductId, product.kind, receipt.CurrencySpent)
			PurchaseThanks.send(buyer, receipt.ProductId, false)
		end
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	-- An admin's visit as a new player is never stored, so Roblox sends the purchase again for their own save.
	if not player or not PlayerData.wait(player) or PlayerData.isVisiting(player) then
		return later
	end
	local id, productId = receipt.PurchaseId, receipt.ProductId
	-- The copy is counted before it is handed out. Counting it again gives the same number.
	local number = if product.limited then LimitedShop.sell(receipt.PlayerId, product.id) else nil
	-- While this and the crate rules are waited for, the save can be handed over to another server. Nothing may be given
	-- then, and Roblox sends the purchase again to the server the player is on.
	if product.limited and (not number or not PlayerData.get(player)) then
		return later
	end
	local receiver = if product.gift then PlayerData.receiverOf(player, productId) else nil
	-- Crates wait until it is known whether the buyer may have them, and Roblox sends the purchase again.
	local mayHave: boolean? = true
	if product.kind == "Crate" and not receiver and not PlayerData.hasPurchase(player, id) then
		mayHave = RandomItemPolicy.wait(player)
		if mayHave == nil or not PlayerData.get(player) then
			return later
		end
	end
	-- Roblox can send a purchase again, and only the first time is tracked.
	local isNew = not PlayerData.hasPurchase(player, id)
	if isNew then
		Funnels.paid(player, productId, product.kind, receipt.CurrencySpent)
		if receiver then
			Funnels.giftSent(player, product.kind)
		end
	end
	if receiver and not PlayerData.hasPurchase(player, id) then
		if not Gifts.send(receiver, { id = id, product = productId, from = receipt.PlayerId }) then
			return later
		end
		PlayerData.noteGift(player, id, productId)
	else
		-- A gift whose receiver isn't known stays with the buyer, so it is never lost.
		PlayerData.addPurchase(player, id, product, mayHave == false, number)
		-- A boost is for the server the buyer is on now. Only the first time counts, so it never runs twice here.
		if isNew and product.kind == "ServerBoost" then
			ServerBoosts.add(player, product.id)
		end
	end
	if isNew then
		PurchaseThanks.send(player, productId, receiver ~= nil)
	end
	-- Without the save there is nothing to store it in: they left, or it went to another server.
	while player.Parent and PlayerData.get(player) do
		if PlayerData.store(player) then
			-- Only a purchase that is in the save may be answered, because Roblox never sends it again.
			if PlayerData.hasPurchase(player, id) then
				return Enum.ProductPurchaseDecision.PurchaseGranted
			end
			return later
		end
		task.wait(SAVE_AGAIN_AFTER)
	end
	-- If the save on leaving or handing over worked, the next try finds the purchase in it and only answers. If not,
	-- nothing was stored, and the next try hands it out.
	return later
end

function Receipts.start()
	MarketplaceService.ProcessReceipt = process
end

return Receipts
