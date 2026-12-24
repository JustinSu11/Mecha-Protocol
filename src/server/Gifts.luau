--!strict
-- Sends gifts to a friend's box, and hands them out once that friend is on a server.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Products = require(ReplicatedStorage.Shared.Products)
local GiftBox = require(script.Parent.GiftBox)
local PlayerData = require(script.Parent.PlayerData)
local RandomItemPolicy = require(script.Parent.RandomItemPolicy)

local Gifts = {}

-- A friend on another server gets their gift within this many seconds.
local LOOK_EVERY = 120

local boxes: DataStore? = nil
local busy: { [Player]: boolean } = {}

local function keyOf(userId: number): string
	return `gifts_{userId}`
end

-- Hands out everything in a player's box. A gift only leaves the box after the save that has it was stored, and the
-- save knows the number of the purchase, so none is lost or given twice.
local function collect(player: Player)
	local store = boxes
	-- An admin's visit as a new player is never stored, so their gifts wait in the box.
	if not store or busy[player] or not PlayerData.wait(player) or PlayerData.isVisiting(player) then
		return
	end
	busy[player] = true
	local ok, raw = pcall(function()
		return store:GetAsync(keyOf(player.UserId))
	end)
	local gifts = if ok then GiftBox.read(raw) else nil
	if gifts and #gifts > 0 then
		local mayHave = RandomItemPolicy.wait(player)
		local taken: { [string]: boolean } = {}
		for _, gift in gifts do
			local product = Products.list[gift.product]
			-- An older server may not know the product yet. The gift then waits for a newer one. Crates wait in the box
			-- until it is known whether the player may have them.
			if product and (product.kind ~= "Crate" or mayHave ~= nil) then
				PlayerData.addPurchase(player, gift.id, product, mayHave == false)
				taken[gift.id] = true
			end
		end
		if next(taken) and PlayerData.store(player) then
			local removed, problem = pcall(function()
				store:UpdateAsync(keyOf(player.UserId), function(now: unknown)
					local left = GiftBox.read(now)
					return if left then GiftBox.without(left, taken) else nil
				end)
			end)
			if not removed then
				warn(`Emptying the gift box of {player.UserId} failed: {problem}`)
			end
		end
	elseif not gifts then
		warn(`The gift box of {player.UserId} couldn't be read: {raw}`)
	end
	busy[player] = nil
end

-- Puts a gift in a player's box, even if they are offline. Returns whether it is stored. Safe to run twice.
function Gifts.send(receiver: number, gift: GiftBox.Gift): boolean
	local store = boxes
	if not store then
		return false
	end
	local isStored = false
	local ok, problem = pcall(function()
		store:UpdateAsync(keyOf(receiver), function(raw: unknown)
			local gifts = GiftBox.read(raw)
			-- Returning nothing leaves a box that can't be read as it was.
			isStored = gifts ~= nil
			return if gifts then GiftBox.with(gifts, gift) else nil
		end)
	end)
	if not ok then
		warn(`Sending gift {gift.id} to {receiver} failed: {problem}`)
	end
	local player = Players:GetPlayerByUserId(receiver)
	if ok and isStored and player then
		task.spawn(collect, player)
	end
	return ok and isStored
end

function Gifts.start()
	local found, store = pcall(function()
		return DataStoreService:GetDataStore("Gifts")
	end)
	boxes = if found then store else nil
	local function join(player: Player)
		while player.Parent do
			collect(player)
			task.wait(LOOK_EVERY)
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		task.spawn(join, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		busy[player] = nil
	end)
end

return Gifts
