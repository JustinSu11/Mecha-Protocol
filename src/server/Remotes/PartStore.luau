--!strict
-- A player asks to buy a part with Scrap or to sell a spare one.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PartPrices = require(ReplicatedStorage.Shared.PartPrices)
local Docks = require(script.Parent.Parent.Docks)
local Funnels = require(script.Parent.Parent.Funnels)
local PlayerData = require(script.Parent.Parent.PlayerData)

local PartStore = {}

local SHORTEST_GAP = 0.15

function PartStore.start()
	local trade = Instance.new("RemoteFunction")
	trade.Name = "TradePart"
	trade.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- `action` is "buy", "sell" or "look". Returns whether it worked, and how many the player has and how many of
	-- those no saved build needs.
	trade.OnServerInvoke = function(player: Player, action: unknown, id: unknown): (boolean, number, number)
		local now = os.clock()
		if type(id) ~= "string" or now - (last[player] or 0) < SHORTEST_GAP then
			return false, 0, 0
		end
		last[player] = now
		local worked = action == "look"
		if Docks.isOutOfMatch(player) then
			if action == "buy" then
				worked = PlayerData.buyPart(player, id)
				Funnels.shopping(player, id, worked, PartPrices.buy(id))
			elseif action == "sell" then
				worked = PlayerData.sellPart(player, id)
			end
		end
		return worked, PlayerData.countPart(player, id)
	end
end

return PartStore
