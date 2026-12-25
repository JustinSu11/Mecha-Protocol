--!strict
-- Keeps the server boosts that players bought for everyone here. Clients read when each one ends from attributes on
-- ReplicatedStorage, and hear who bought one so they can thank them on screen. A boost ends with the server, except for
-- the players who were there: matches are paid on another server, so it goes along with each of them as their own, in
-- attributes of the same names on the Player. MatchTravel takes it across.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Rewards = require(ReplicatedStorage.Shared.Rewards)
local ServerBoost = require(ReplicatedStorage.Shared.ServerBoost)

local ServerBoosts = {}

local event = Instance.new("RemoteEvent")
event.Name = "ServerBoosted"
event.Parent = ReplicatedStorage

-- What players brought from another server. It is theirs alone, so nobody else here gets it.
local carried: { [Player]: { [ServerBoost.Kind]: number } } = {}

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
	local own = carried[buyer]
	if own and own[kind] then
		-- What they brought along is theirs alone, and they paid for more of it. Everyone else here gets the usual time.
		ServerBoosts.carry(buyer, { [kind] = ServerBoost.extend(ServerBoosts.endsFor(buyer)[kind], now) })
	end
	ReplicatedStorage:SetAttribute(ServerBoost.attribute(kind), ServerBoost.extend(endsAt(kind), now))
	event:FireAllClients(buyer.DisplayName, kind)
end

-- The boosts that are on for this player, with when each one ends.
function ServerBoosts.endsFor(player: Player): { [ServerBoost.Kind]: number }
	local own = carried[player]
	local now = os.time()
	local ends: { [ServerBoost.Kind]: number } = {}
	for _, kind in ServerBoost.KINDS do
		local at = ServerBoost.later(endsAt(kind), if own then own[kind] else nil)
		if at and ServerBoost.isOn(at, now) then
			ends[kind] = at
		end
	end
	return ends
end

-- Keeps the boosts that a player brought with them, and shows their screen when each one ends.
function ServerBoosts.carry(player: Player, ends: { [ServerBoost.Kind]: number })
	-- They may have left while their boosts were read.
	if not player.Parent then
		return
	end
	local own = carried[player] or {}
	carried[player] = own
	for _, kind in ServerBoost.KINDS do
		local at = ServerBoost.later(own[kind], ends[kind])
		if at then
			own[kind] = at
			player:SetAttribute(ServerBoost.attribute(kind), at)
		end
	end
end

-- A match's normal pay with the boosts that are on for this player.
function ServerBoosts.apply(payout: Rewards.Payout, player: Player): Rewards.Payout
	return ServerBoost.apply(payout, ServerBoosts.endsFor(player), os.time())
end

Players.PlayerRemoving:Connect(function(player: Player)
	carried[player] = nil
end)

return ServerBoosts
