--!strict
-- Keeps the server boosts that players bought for everyone here. Clients read when each one ends from attributes on
-- ReplicatedStorage, and hear who bought one so they can thank them on screen. A boost ends with the server.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Rewards = require(ReplicatedStorage.Shared.Rewards)
local ServerBoost = require(ReplicatedStorage.Shared.ServerBoost)

local ServerBoosts = {}

local event = Instance.new("RemoteEvent")
event.Name = "ServerBoosted"
event.Parent = ReplicatedStorage

local function endsAt(kind: ServerBoost.Kind): number?
	local value = ReplicatedStorage:GetAttribute(ServerBoost.attribute(kind))
	return if type(value) == "number" then value else nil
end

-- Starts a boost, or adds to the one that is on. `kind` comes from a product, so it is checked here once more.
function ServerBoosts.add(buyer: Player, kind: string)
	if kind ~= "Scrap" and kind ~= "XP" then
		warn(`A server boost of {kind} was bought, but the game doesn't know it`)
		return
	end
	local now = os.time()
	ReplicatedStorage:SetAttribute(ServerBoost.attribute(kind), ServerBoost.extend(endsAt(kind), now))
	event:FireAllClients(buyer.DisplayName, kind)
end

-- A match's normal pay with the boosts that are on now.
function ServerBoosts.apply(payout: Rewards.Payout): Rewards.Payout
	local ends: { [ServerBoost.Kind]: number } = {}
	for _, kind in ServerBoost.KINDS do
		local at = endsAt(kind)
		if at then
			ends[kind] = at
		end
	end
	return ServerBoost.apply(payout, ends, os.time())
end

return ServerBoosts
