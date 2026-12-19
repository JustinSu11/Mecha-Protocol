--!strict
-- Answers Roblox when a player paid Robux. Roblox sends a purchase again until it hears that it was handed out, so
-- that answer only goes out once the purchase is stored.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Products = require(ReplicatedStorage.Shared.Products)
local PlayerData = require(script.Parent.PlayerData)

local Receipts = {}

local SAVE_AGAIN_AFTER = 10

type Receipt = { PlayerId: number, ProductId: number, PurchaseId: string }

local function process(receipt: Receipt): Enum.ProductPurchaseDecision
	local later = Enum.ProductPurchaseDecision.NotProcessedYet
	local product = Products.list[receipt.ProductId]
	if not product then
		warn(`Product {receipt.ProductId} was bought, but the game doesn't know what it gives`)
		return later
	end
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	if not player or not PlayerData.wait(player) then
		return later
	end
	PlayerData.addPurchase(player, receipt.PurchaseId, product)
	while player.Parent do
		if PlayerData.store(player) then
			return Enum.ProductPurchaseDecision.PurchaseGranted
		end
		task.wait(SAVE_AGAIN_AFTER)
	end
	-- If the save on leaving worked, the next try finds the purchase in it and only answers. If not, nothing was
	-- stored, and the next try hands it out.
	return later
end

function Receipts.start()
	MarketplaceService.ProcessReceipt = process
end

return Receipts
