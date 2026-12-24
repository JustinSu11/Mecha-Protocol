--!strict
-- Keeps count of how many of each player's Roblox friends are on this server. Players who become friends while they play
-- count from the next time one of them joins.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FriendBonus = require(ReplicatedStorage.Shared.FriendBonus)

local FriendsHere = {}

-- The friends of each player on this server, both ways round.
local friendsOf: { [Player]: { [Player]: boolean } } = {}
-- The user IDs that Roblox named as each player's friends.
local idsOf: { [Player]: { [number]: boolean } } = {}

local function show(player: Player)
	local count = 0
	for _ in friendsOf[player] or {} do
		count += 1
	end
	player:SetAttribute(FriendBonus.ATTRIBUTE, count)
end

-- The user IDs of a player's friends. Roblox hands them out in pages.
local function readFriends(player: Player): { [number]: boolean }
	local ids: { [number]: boolean } = {}
	local ok, problem = pcall(function()
		local pages = Players:GetFriendsAsync(player.UserId)
		while true do
			for _, friend in pages:GetCurrentPage() do
				ids[friend.Id] = true
			end
			if pages.IsFinished then
				break
			end
			pages:AdvanceToNextPageAsync()
		end
	end)
	if not ok then
		warn(`Could not read the friends of {player.UserId}: {problem}`)
	end
	return ids
end

local function add(player: Player)
	friendsOf[player] = {}
	local ids = readFriends(player)
	local own = friendsOf[player]
	-- They can leave while Roblox answers.
	if not own then
		return
	end
	idsOf[player] = ids
	for other, theirs in friendsOf do
		if ids[other.UserId] then
			own[other], theirs[player] = true, true
			show(other)
		end
	end
	show(player)
end

-- Whether two players here are Roblox friends, as far as it is known yet. It never waits for Roblox: until it has
-- answered for one of them, what it said about the other one counts.
function FriendsHere.are(a: Player, b: Player): boolean
	local own, ofA, ofB = friendsOf[a], idsOf[a], idsOf[b]
	return (own ~= nil and own[b] == true)
		or (ofA ~= nil and ofA[b.UserId] == true)
		or (ofB ~= nil and ofB[a.UserId] == true)
end

-- How many of the player's friends are here.
function FriendsHere.count(player: Player): number
	local count = player:GetAttribute(FriendBonus.ATTRIBUTE)
	return if type(count) == "number" then count else 0
end

function FriendsHere.start()
	Players.PlayerAdded:Connect(add)
	for _, player in Players:GetPlayers() do
		task.spawn(add, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		friendsOf[player], idsOf[player] = nil, nil
		for other, theirs in friendsOf do
			if theirs[player] then
				theirs[player] = nil
				show(other)
			end
		end
	end)
end

return FriendsHere
