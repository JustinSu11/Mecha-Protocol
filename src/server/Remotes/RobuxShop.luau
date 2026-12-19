--!strict
-- A player asks to buy something for Robux. Roblox then shows its own purchase window, and Receipts hands it out.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Products = require(ReplicatedStorage.Shared.Products)
local Docks = require(script.Parent.Parent.Docks)
local RandomItemPolicy = require(script.Parent.Parent.RandomItemPolicy)

local RobuxShop = {}

local SHORTEST_GAP = 1

function RobuxShop.start()
	local buy = Instance.new("RemoteFunction")
	buy.Name = "BuyProduct"
	buy.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- Returns whether the purchase window opens.
	buy.OnServerInvoke = function(player: Player, id: unknown): boolean
		local now = os.clock()
		local product = if type(id) == "number" then Products.list[id] else nil
		if type(id) ~= "number" or not product or now - (last[player] or 0) < SHORTEST_GAP then
			return false
		end
		last[player] = now
		if not Docks.isOutOfMatch(player) then
			return false
		end
		if product.kind == "Crate" and not RandomItemPolicy.allows(player) then
			return false
		end
		local ok, problem = pcall(function()
			MarketplaceService:PromptProductPurchase(player, id)
		end)
		if not ok then
			warn(`The purchase window for product {id} didn't open: {problem}`)
		end
		return ok
	end
end

return RobuxShop
