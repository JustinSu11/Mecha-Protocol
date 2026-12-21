--!strict
-- Knows which squad every player on this server is in.
local Players = game:GetService("Players")
local SquadRoster = require(script.Parent.SquadRoster)

local Squads = {}

local roster: SquadRoster.Roster<Player> = { size = 1, squadOf = {}, held = {} }
-- The friend each player came for, by invite or through Roblox's friends list.
local cameFor: { [Player]: Player } = {}
-- Those of them whose friend's squad was full when they arrived. They regroup at the next break.
local apart: { [Player]: boolean } = {}

-- Call before anyone gets a mech.
function Squads.start(size: number)
	roster = { size = size, squadOf = {}, held = {} }
	Players.PlayerAdded:Connect(function(player)
		Squads.of(player)
	end)
	for _, player in Players:GetPlayers() do
		Squads.of(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		SquadRoster.leave(roster, player)
		cameFor[player], apart[player] = nil, nil
	end)
end

-- The friend who invited this player, or whom they joined through Roblox's friends list, if that friend is here.
-- A cheating player could fake the invite, so it only counts between Roblox friends.
local function hostOf(player: Player): Player?
	local id = SquadRoster.inviter(player:GetJoinData().LaunchData) or player.FollowUserId
	local host = Players:GetPlayerByUserId(id)
	if not host or host == player then
		return nil
	end
	local asked, friends = pcall(function()
		return player:IsFriendsWithAsync(id)
	end)
	return if asked and friends then host else nil
end

-- How many took the elevator with this player, counting the player, those of them who are here already, and the friend
-- they came for. Asking Roblox about the friend takes a moment, and anyone can leave meanwhile.
-- A cheating player could fake this, but it only picks a squad.
local function partyOf(player: Player): (number, { Player }, Player?)
	local data: unknown = player:GetJoinData().TeleportData
	local ids: unknown = if type(data) == "table" then (data :: { [string]: unknown }).party else nil
	local count = 0
	-- The friend they came for goes first, so they join that squad if it has room.
	local here: { Player } = {}
	local host = hostOf(player)
	if host then
		table.insert(here, host)
	end
	if type(ids) ~= "table" then
		return count, here, host
	end
	for _, id in ids :: { [unknown]: unknown } do
		count += 1
		local member = if type(id) == "number" then Players:GetPlayerByUserId(id) else nil
		if member then
			table.insert(here, member)
		end
	end
	return count, here, host
end

-- Someone who just left is in no squad, which is 0.
function Squads.of(player: Player): number
	if not player.Parent then
		return roster.squadOf[player] or 0
	end
	local current = roster.squadOf[player]
	if current then
		return current
	end
	local seats, here, host = partyOf(player)
	-- They can be gone by now, or have a squad already from another call that was faster.
	local since = roster.squadOf[player]
	if since or not player.Parent then
		return since or 0
	end
	if host and not host.Parent then
		host = nil
	end
	cameFor[player] = host
	local squad = SquadRoster.join(roster, player, os.clock(), seats, here)
	if host and roster.size > 1 and roster.squadOf[host] ~= squad then
		apart[player] = true
	end
	return squad
end

-- The friend this player came for, by invite or through Roblox's friends list, if that friend was here.
function Squads.cameFor(player: Player): Player?
	return cameFor[player]
end

-- Brings friends together whose squad was full when one of them arrived: both move to a squad with room, and
-- friends who came for the same player earlier come along while there is room. Returns everyone who changed squads.
-- Only call it during a break, when nobody is in a match.
function Squads.regroup(): { Player }
	local moved: { Player } = {}
	for friend in apart do
		apart[friend] = nil
		local host = cameFor[friend]
		local squad = host and roster.squadOf[host]
		if not host or not squad or squad == roster.squadOf[friend] then
			continue
		end
		local group = { host, friend }
		for other, theirs in roster.squadOf do
			local together = cameFor[other] == host or cameFor[host] == other
			if theirs == squad and other ~= host and together and #group < roster.size then
				table.insert(group, other)
			end
		end
		SquadRoster.regroup(roster, group, os.clock())
		table.move(group, 1, #group, #moved + 1, moved)
	end
	return moved
end

-- Splits players who travel together into parties for a level with squads of `size`.
function Squads.parties(riders: { Player }, size: number): { { Player } }
	return SquadRoster.parties(roster, riders, size)
end

function Squads.count(): number
	return SquadRoster.count(roster)
end

-- The names of the player's squadmates, such as "Dana, Lee".
function Squads.mates(player: Player): string
	local names: { string } = {}
	local squad = roster.squadOf[player]
	for other, theirs in roster.squadOf do
		if theirs == squad and other ~= player then
			table.insert(names, other.DisplayName)
		end
	end
	table.sort(names)
	return table.concat(names, ", ")
end

return Squads
