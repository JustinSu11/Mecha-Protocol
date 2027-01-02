--!strict
-- Knows which squad every player on this server is in.
local Players = game:GetService("Players")
local SquadRoster = require(script.Parent.SquadRoster)

local Squads = {}

local roster: SquadRoster.Roster<Player> = { size = 1, squadOf = {}, held = {} }
-- The friend each player came for, by invite or through Roblox's friends list.
local cameFor: { [Player]: Player } = {}
-- Who each player teamed up with in the hangar.
local teamedWith: { [Player]: Player } = {}
-- Who still has to be brought to whom: friends whose host's squad was full when they arrived, and players who just
-- teamed up. They move when nobody is in a match.
local apart: { [Player]: Player } = {}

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
		cameFor[player], teamedWith[player], apart[player] = nil, nil, nil
		for _, hosts in { cameFor, teamedWith, apart } do
			for guest, host in hosts do
				if host == player then
					hosts[guest] = nil
				end
			end
		end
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

-- A list of two user ids for each pair that fights together by choice. It comes through the players' devices, so it only
-- counts if both of a pair bring it.
local function bringsBond(player: Player, a: number, b: number): boolean
	local data: unknown = player:GetJoinData().TeleportData
	local bonds: unknown = if type(data) == "table" then (data :: { [string]: unknown }).bonds else nil
	if type(bonds) ~= "table" then
		return false
	end
	for _, bond in bonds :: { [unknown]: unknown } do
		if type(bond) == "table" then
			local pair = bond :: { [unknown]: unknown }
			if pair[1] == a and pair[2] == b then
				return true
			end
		end
	end
	return false
end

-- Friends who teamed up on another server and came here together still fight together by choice.
local function rebond(player: Player)
	for other in roster.squadOf do
		if other == player or roster.squadOf[other] ~= roster.squadOf[player] then
			continue
		end
		for _, pair in { { player, other }, { other, player } } do
			local a, b = pair[1].UserId, pair[2].UserId
			if bringsBond(player, a, b) and bringsBond(other, a, b) then
				teamedWith[pair[1]] = pair[2]
			end
		end
	end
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
		apart[player] = host
	end
	rebond(player)
	return squad
end

-- Who counts as on this player's side: in a match their team, or only they themselves in Solo, and else their squad.
function Squads.side(player: Player): number
	local side = player:GetAttribute("Side")
	return if type(side) == "number" then side else Squads.of(player)
end

-- Whether two players are in the same squad. It never waits, so a player who has none yet is in nobody's.
function Squads.together(a: Player, b: Player): boolean
	local squad = roster.squadOf[a]
	return a ~= b and squad ~= nil and roster.squadOf[b] == squad
end

-- The friend this player came for, by invite or through Roblox's friends list, if that friend was here.
function Squads.cameFor(player: Player): Player?
	return cameFor[player]
end

-- Whether one of the two came for the other or teamed up with them, and they still fight together or are about to.
local function chose(a: Player, b: Player): boolean
	local waits = apart[a] == b or apart[b] == a
	local linked = waits or cameFor[a] == b or cameFor[b] == a or teamedWith[a] == b or teamedWith[b] == a
	return linked and (waits or roster.squadOf[a] == roster.squadOf[b])
end

-- Everyone who fights together with this player by choice, directly or through each other, not because the server put
-- them in one squad.
local function companyOf(player: Player): { Player }
	local group = { player }
	-- The group grows while the loop walks along it.
	local index = 1
	while index <= #group do
		for other in roster.squadOf do
			if not table.find(group, other) and chose(group[index], other) then
				table.insert(group, other)
			end
		end
		index += 1
	end
	table.remove(group, 1)
	return group
end

-- Those who fight together with this player by choice. They go to another server together.
function Squads.company(player: Player): { Player }
	return companyOf(player)
end

-- The pairs among these players that fight together by choice, for the server they move to, see `rebond`.
function Squads.bonds(players: { Player }): { { number } }
	local bonds: { { number } } = {}
	for index, a in players do
		for other = index + 1, #players do
			if chose(a, players[other]) then
				table.insert(bonds, { a.UserId, players[other].UserId })
			end
		end
	end
	return bonds
end

-- How many fight together with this player by choice, counting the player.
function Squads.chosen(player: Player): number
	return 1 + #companyOf(player)
end

-- Whether someone can still team up with this player.
function Squads.hasRoom(player: Player): boolean
	return SquadRoster.canHost(roster, player, companyOf(player), os.clock())
end

-- The guest joins the host's squad, once the caller knows that both want it. It happens at once between matches, and at
-- the next break during one. Returns whether it worked, and what to tell the guest if it didn't.
function Squads.team(host: Player, guest: Player): (boolean, string?)
	local squad = roster.squadOf[host]
	if host == guest or not squad or not roster.squadOf[guest] then
		return false, "That pilot is gone"
	elseif squad == roster.squadOf[guest] or apart[guest] == host or apart[host] == guest then
		return false, "You are in the same squad already"
	elseif not Squads.hasRoom(host) then
		return false, "That squad is full"
	end
	-- The guest leaves whoever they fought with before.
	cameFor[guest], teamedWith[guest], apart[guest] = nil, nil, nil
	for _, hosts in { cameFor, teamedWith, apart } do
		for other, theirs in hosts do
			if theirs == guest then
				hosts[other] = nil
			end
		end
	end
	teamedWith[guest] = host
	apart[guest] = host
	return true, nil
end

-- Brings everyone together who waits for it. Returns everyone who changed squads.
-- Only call it when nobody is in a match.
function Squads.regroup(): { Player }
	local moved: { Player } = {}
	for guest, host in table.clone(apart) do
		local group = SquadRoster.bring(roster, host, guest, companyOf(host), os.clock())
		table.move(group, 1, #group, #moved + 1, moved)
	end
	table.clear(apart)
	return moved
end

-- Splits players who travel together into parties for a level with squads of `size`.
function Squads.parties(riders: { Player }, size: number): { { Player } }
	return SquadRoster.parties(roster, riders, size)
end

-- How many pilots fit in one squad here: 1, 2 or 3.
function Squads.size(): number
	return roster.size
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
