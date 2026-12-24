--!strict
-- Clans, shared by every server through data stores: starting one, invites, roles, and the weekly clan board.
-- A clan's record says who is in it. Each pilot's own record only points at their clan and keeps the clans they paid
-- for and haven't started yet, so a purchase is never lost if the name they wanted is taken.
-- Players carry their clan in attributes: ClanId, ClanName, ClanTag (shown over their head) and ClanRole.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local MessagingService = game:GetService("MessagingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local Archive = require(ReplicatedStorage.Shared.Archive)
local Clans = require(ReplicatedStorage.Shared.Clans)

local ClanHall = {}

-- A pilot's own record. `credits` are purchases of a new clan not used yet, `spent` the latest used ones.
type Record = { clan: string?, credits: { string }, spent: { string } }

local TOPIC = "Clans"
local BOARD_SIZE = 50
-- Clan records and the board are read again after this many seconds, to stay inside the data store limits.
local KEEP_FOR = 300
local KEEP_SPENT = 20
-- A clan that couldn't be loaded on joining is tried again after this many seconds, then twice as long each time, up to
-- the second number.
local LOAD_AGAIN_AFTER = 5
local LOAD_AGAIN_AT_MOST = 80
-- Starting a clan takes seconds. A tag that nobody's clan has after this many seconds was left by a failed start.
local UNFINISHED_AFTER = 600

local stores: { clans: DataStore, tags: DataStore, pilots: DataStore }? = nil
local cache: { [string]: { time: number, clan: Clans.Clan? } } = {}
local boards: { [number]: { time: number, rows: { Clans.BoardRow } } } = {}
local names: { [number]: string } = {}
-- Open invites, by the invited player.
local invites: { [Player]: { [string]: Clans.Invite } } = {}

local inviteEvent = Instance.new("RemoteEvent")
inviteEvent.Name = "ClanInvite"
inviteEvent.Parent = ReplicatedStorage

local function reach()
	return assert(stores, "The clan data stores couldn't be opened")
end

local function keyOf(user: number): string
	return `user_{user}`
end

local function readRecord(raw: unknown): Record
	local record: Record = { clan = nil, credits = {}, spent = {} }
	if type(raw) ~= "table" then
		return record
	end
	local data = raw :: { [string]: unknown }
	record.clan = if type(data.clan) == "string" then data.clan else nil
	for _, field in { "credits", "spent" } do
		local list = data[field]
		if type(list) == "table" then
			for _, id in list :: { unknown } do
				if type(id) == "string" then
					table.insert(if field == "credits" then record.credits else record.spent, id)
				end
			end
		end
	end
	return record
end

-- Changes a pilot's record. `change` returns the new record, or nothing to leave it alone.
local function updateRecord(user: number, change: (Record) -> Record?)
	reach().pilots:UpdateAsync(keyOf(user), function(raw: unknown)
		return change(readRecord(raw))
	end)
end

local function readClan(id: string, fresh: boolean?): Clans.Clan?
	local cached = cache[id]
	if not fresh and cached and os.clock() - cached.time < KEEP_FOR then
		return cached.clan
	end
	local raw = reach().clans:GetAsync(id)
	local clan = if Clans.isClan(raw) then raw :: Clans.Clan else nil
	cache[id] = { time = os.clock(), clan = clan }
	return clan
end

-- Changes a clan. `change` returns a problem to stop, or nothing to keep its change. Returns the problem, and the
-- clan as it is stored now, or nothing if it is gone.
local function updateClan(id: string, change: (Clans.Clan) -> string?): (string?, Clans.Clan?)
	local problem: string? = nil
	local seen: Clans.Clan? = nil
	reach().clans:UpdateAsync(id, function(raw: unknown)
		-- Roblox runs this again when another server saved first, so nothing may stay from the earlier try.
		problem, seen = nil, nil
		if not Clans.isClan(raw) then
			problem = "That clan is gone"
			return nil
		end
		local clan = raw :: Clans.Clan
		seen = clan
		problem = change(clan)
		if problem then
			return nil
		end
		return clan
	end)
	cache[id] = { time = os.clock(), clan = seen }
	return problem, seen
end

local function nameOf(user: number): string
	local player = Players:GetPlayerByUserId(user)
	if player then
		return player.DisplayName
	end
	if not names[user] then
		local ok, name = pcall(Players.GetNameFromUserIdAsync, Players, user)
		names[user] = if ok then name else `Pilot {user}`
	end
	return names[user]
end

-- Puts a player's clan, or none, on the player for the name tag and the clan window.
local function wear(player: Player, clan: Clans.Clan?)
	local role = if clan then Clans.roleOf(clan, player.UserId) else nil
	local shown = if clan and role then clan else nil
	player:SetAttribute("ClanId", if shown then shown.id else nil)
	player:SetAttribute("ClanName", if shown then shown.name else nil)
	player:SetAttribute("ClanTag", if shown then shown.tag else nil)
	player:SetAttribute("ClanRole", role)
end

-- Tells every server that a clan changed, so its pilots there see it.
local function announce(id: string)
	task.spawn(pcall, MessagingService.PublishAsync, MessagingService, TOPIC, id)
end

local function refreshHere(id: string)
	local clan = readClan(id, true)
	for _, player in Players:GetPlayers() do
		if player:GetAttribute("ClanId") == id then
			wear(player, clan)
		end
	end
end

-- The clan a pilot is really in, and what their record points at. A removed pilot's record can still point at the
-- clan. Reads the stores, because the player's attributes are empty when their clan couldn't be loaded, and out of date
-- when a message from another server got lost. So this also puts what it finds on the player.
local function clanOf(user: number): (Clans.Clan?, Record)
	local record = readRecord(reach().pilots:GetAsync(keyOf(user)))
	local clan = if record.clan then readClan(record.clan, true) else nil
	local mine = if clan and Clans.roleOf(clan, user) then clan else nil
	local player = Players:GetPlayerByUserId(user)
	if player then
		wear(player, mine)
	end
	return mine, record
end

local function filtered(text: string, user: number): string?
	local result = TextService:FilterStringAsync(text, user)
	local shown = result:GetNonChatStringForBroadcastAsync()
	return if shown == text then shown else nil
end

local function load(player: Player)
	local pause = LOAD_AGAIN_AFTER
	while player.Parent do
		local ok, problem = pcall(function()
			local raw = reach().pilots:GetAsync(keyOf(player.UserId))
			local record = readRecord(raw)
			local clan = if record.clan then readClan(record.clan, true) else nil
			if player.Parent then
				wear(player, clan)
				player:SetAttribute("ClanCredits", #record.credits)
			end
		end)
		if ok then
			return
		end
		warn(`Couldn't load the clan of {player.UserId}: {problem}`)
		task.wait(pause)
		pause = math.min(pause * 2, LOAD_AGAIN_AT_MOST)
	end
end

-- Notes a paid purchase of a new clan, once for each purchase. Returns whether it is stored, and whether it is new.
-- Throws when the data store can't be reached.
function ClanHall.credit(user: number, purchase: string): (boolean, boolean)
	local isNew = false
	updateRecord(user, function(record)
		isNew = false
		if table.find(record.credits, purchase) or table.find(record.spent, purchase) then
			return nil
		end
		isNew = true
		table.insert(record.credits, purchase)
		return record
	end)
	local player = Players:GetPlayerByUserId(user)
	if player and isNew then
		local before = player:GetAttribute("ClanCredits")
		player:SetAttribute("ClanCredits", (if typeof(before) == "number" then before else 0) + 1)
	end
	return true, isNew
end

-- Whether a tag is held by a clan nobody is in: the clan is gone, or its only pilot's record doesn't point at it, because
-- starting it failed and it couldn't be removed. `age` is how many seconds the tag has been taken.
local function isAbandoned(id: string, age: number): boolean
	if age < UNFINISHED_AFTER then
		return false
	end
	local clan = readClan(id, true)
	local leader = if clan then Clans.leader(clan) else nil
	if clan and Clans.size(clan) > (if leader then 1 else 0) then
		return false
	end
	return not leader or readRecord(reach().pilots:GetAsync(keyOf(leader))).clan ~= id
end

-- Starts a clan with a paid purchase. Returns a problem to show, or nothing if it worked.
function ClanHall.found(player: Player, rawName: string, rawTag: string): string?
	local name, tag = Clans.cleanName(rawName), Clans.cleanTag(rawTag)
	if not name then
		return Clans.NAME_RULE
	elseif not tag then
		return Clans.TAG_RULE
	elseif player:GetAttribute("ClanId") and clanOf(player.UserId) then
		return "Leave your clan first"
	elseif not filtered(name, player.UserId) then
		return "That name can't be used"
	elseif not filtered(tag, player.UserId) then
		return "That tag can't be used"
	end
	-- Read here, because nothing inside UpdateAsync may wait for another store.
	local current, before = clanOf(player.UserId)
	if current then
		-- They didn't know, so show it. It may be one that was stored although starting it looked failed.
		wear(player, current)
		player:SetAttribute("ClanCredits", #before.credits)
		return "Leave your clan first"
	end
	-- Before the purchase, so nobody pays for a tag they can't have.
	local owner, info = reach().tags:GetAsync(tag)
	if owner ~= nil and not isAbandoned(owner, os.time() - info.UpdatedTime / 1000) then
		return "That tag is taken"
	elseif #before.credits == 0 then
		return "NeedsPurchase"
	end
	local s = reach()
	local id = HttpService:GenerateGUID(false)
	local claimed = false
	s.tags:UpdateAsync(tag, function(old: unknown)
		claimed = false
		if old ~= owner then
			return nil
		end
		claimed = true
		return id
	end)
	if not claimed then
		return "That tag is taken"
	end
	if owner then
		pcall(s.clans.RemoveAsync, s.clans, owner)
	end
	local clan = Clans.new(id, name, tag, player.UserId, os.time())
	local problem: string? = nil
	local left = 0
	local recording = false
	local ok, failure = pcall(function()
		s.clans:SetAsync(id, clan)
		recording = true
		updateRecord(player.UserId, function(record)
			problem = nil
			if record.clan ~= before.clan then
				problem = "Leave your clan first"
				return nil
			elseif #record.credits == 0 then
				problem = "NeedsPurchase"
				return nil
			end
			table.insert(record.spent, table.remove(record.credits, 1) :: string)
			while #record.spent > KEEP_SPENT do
				table.remove(record.spent, 1)
			end
			record.clan = id
			left = #record.credits
			return record
		end)
	end)
	if not ok and recording then
		-- Roblox can store a write and still report that it failed, so look before anything is undone. Looked at with an
		-- update that changes nothing, because GetAsync may answer with what was there before.
		local landed = false
		local read = pcall(updateRecord, player.UserId, function(record: Record): Record?
			landed, left = record.clan == id, #record.credits
			return nil
		end)
		if not read then
			-- Nobody can tell, so nothing is undone: if the purchase was used the clan is theirs, and if not they still
			-- have the purchase.
			error(failure, 0)
		end
		ok = landed
	end
	if not ok or problem then
		-- Give the tag back, so it isn't held by a clan nobody is in.
		pcall(s.clans.RemoveAsync, s.clans, id)
		pcall(s.tags.RemoveAsync, s.tags, tag)
		if not ok then
			error(failure, 0)
		end
		return problem
	end
	cache[id] = { time = os.clock(), clan = clan }
	player:SetAttribute("ClanCredits", left)
	wear(player, clan)
	return nil
end

-- Invites a player in this server. Returns a problem, or nothing if the invite went out.
function ClanHall.invite(player: Player, target: Player): string?
	local id = player:GetAttribute("ClanId")
	if type(id) ~= "string" then
		return "You're not in a clan"
	elseif target == player then
		return "That's you"
	elseif target:GetAttribute("ClanId") and clanOf(target.UserId) then
		return `{target.DisplayName} is already in a clan`
	end
	local clan = readClan(id, true)
	wear(player, clan)
	if not clan then
		return "That clan is gone"
	end
	local problem = Clans.inviteProblem(clan, player.UserId)
	if problem then
		return problem
	end
	local invite: Clans.Invite = {
		clan = id,
		name = clan.name,
		tag = clan.tag,
		from = player.DisplayName,
		size = Clans.size(clan),
		expires = os.time() + Clans.INVITE_SECONDS,
	}
	local open = invites[target] or {}
	invites[target] = open
	open[id] = invite
	inviteEvent:FireClient(target, invite)
	return nil
end

-- The invites a player can still answer.
function ClanHall.invitesOf(player: Player): { Clans.Invite }
	local list: { Clans.Invite } = {}
	for _, invite in invites[player] or {} do
		if invite.expires > os.time() then
			table.insert(list, invite)
		end
	end
	return list
end

-- Accepts or turns down an invite. Returns a problem, or nothing if it worked.
function ClanHall.answer(player: Player, id: string, accept: boolean): string?
	local open = invites[player]
	local invite = open and open[id]
	if not open or not invite or invite.expires <= os.time() then
		return "That invite ran out"
	end
	open[id] = nil
	if not accept then
		return nil
	elseif clanOf(player.UserId) then
		return "Leave your clan first"
	end
	local problem, clan = updateClan(id, function(stored)
		return Clans.join(stored, player.UserId)
	end)
	if problem or not clan then
		return problem
	end
	local ok, failure = pcall(updateRecord, player.UserId, function(record: Record): Record?
		record.clan = id
		return record
	end)
	if not ok then
		-- Without the pointer the pilot wouldn't find the clan again, so take them out of it.
		pcall(updateClan, id, function(stored)
			return Clans.leave(stored, player.UserId)
		end)
		error(failure, 0)
	end
	table.clear(open)
	wear(player, clan)
	announce(id)
	return nil
end

local function clanIdOf(player: Player): string?
	local id = player:GetAttribute("ClanId")
	return if type(id) == "string" then id else nil
end

local function clearPointer(user: number, id: string)
	pcall(updateRecord, user, function(record: Record): Record?
		if record.clan ~= id then
			return nil
		end
		record.clan = nil
		return record
	end)
end

function ClanHall.leave(player: Player): string?
	local id = clanIdOf(player)
	if not id then
		return "You're not in a clan"
	end
	local problem, clan = updateClan(id, function(stored)
		return Clans.leave(stored, player.UserId)
	end)
	if problem then
		-- The clan may be gone or without them, and then their tag goes too.
		wear(player, clan)
		return problem
	end
	clearPointer(player.UserId, id)
	if clan and Clans.size(clan) == 0 then
		local s = reach()
		pcall(s.clans.RemoveAsync, s.clans, id)
		pcall(s.tags.RemoveAsync, s.tags, clan.tag)
	end
	wear(player, nil)
	announce(id)
	return nil
end

-- Kick, role change or hand-over by a player on someone in their clan.
function ClanHall.manage(player: Player, action: Clans.Action, user: number): string?
	local id = clanIdOf(player)
	if not id then
		return "You're not in a clan"
	end
	local problem, stored = updateClan(id, function(clan)
		if action == "kick" then
			return Clans.kick(clan, player.UserId, user)
		elseif action == "handover" then
			return Clans.handOver(clan, player.UserId, user)
		end
		return Clans.setRole(clan, player.UserId, user, if action == "officer" then "Officer" else "Member")
	end)
	if problem then
		wear(player, stored)
		return problem
	end
	if action == "kick" then
		clearPointer(user, id)
	end
	refreshHere(id)
	announce(id)
	return nil
end

-- The leader closes the clan for everyone.
function ClanHall.disband(player: Player): string?
	local id = clanIdOf(player)
	if not id then
		return "You're not in a clan"
	end
	local clan = readClan(id, true)
	wear(player, clan)
	if not clan then
		return "That clan is gone"
	end
	local problem = Clans.disbandProblem(clan, player.UserId)
	if problem then
		return problem
	end
	local s = reach()
	s.clans:RemoveAsync(id)
	pcall(s.tags.RemoveAsync, s.tags, clan.tag)
	cache[id] = { time = os.clock(), clan = nil }
	-- Pilots find out the clan is gone when they next join, or now through the message.
	for user in clan.roles do
		local number = tonumber(user)
		if number then
			clearPointer(number, id)
		end
	end
	refreshHere(id)
	announce(id)
	return nil
end

-- The player's clan, everyone in it and the clan's score this week, or no clan if they aren't in one.
function ClanHall.roster(player: Player): (Clans.Clan?, { Clans.Pilot }, number)
	local id = clanIdOf(player)
	local clan = if id then readClan(id) else nil
	local pilots: { Clans.Pilot } = {}
	if not clan then
		return nil, pilots, 0
	end
	local week = Archive.week(os.time())
	for user, role in clan.roles do
		local number = tonumber(user)
		if number then
			local online = Players:GetPlayerByUserId(number) ~= nil
			local score = Clans.scoreOf(clan, number, week)
			table.insert(pilots, { user = number, name = nameOf(number), role = role, online = online, score = score })
		end
	end
	local order: { [string]: number } = { Leader = 1, Officer = 2, Member = 3 }
	table.sort(pilots, function(a: Clans.Pilot, b: Clans.Pilot)
		if a.role ~= b.role then
			return order[a.role] < order[b.role]
		elseif a.score ~= b.score then
			return a.score > b.score
		end
		return a.name < b.name
	end)
	return clan, pilots, Clans.weekScore(clan, week)
end

-- Adds a fight's score to the player's clan: on its record for the roster, and on this week's clan board.
function ClanHall.addScore(player: Player, score: number)
	local id = clanIdOf(player)
	if not id or player.UserId <= 0 or score <= 0 then
		return
	end
	local week, points = Archive.week(os.time()), math.floor(score)
	-- The record goes first: it knows whether the pilot was removed on another server.
	local problem, clan = updateClan(id, function(stored)
		return Clans.addScore(stored, player.UserId, points, week)
	end)
	if problem then
		wear(player, clan)
	else
		DataStoreService:GetOrderedDataStore(`ClanBoard_{week}`):IncrementAsync(id, points)
	end
end

-- This week's top clans. Throws when the data store can't be reached.
function ClanHall.board(): { Clans.BoardRow }
	local week = Archive.week(os.time())
	local cached = boards[week]
	if cached and os.clock() - cached.time < KEEP_FOR then
		return cached.rows
	end
	local page = DataStoreService:GetOrderedDataStore(`ClanBoard_{week}`):GetSortedAsync(false, BOARD_SIZE)
	local rows: { Clans.BoardRow } = {}
	for _, item in page:GetCurrentPage() do
		local data = item :: { [string]: unknown }
		local id, score = data.key, data.value
		if type(id) ~= "string" or type(score) ~= "number" then
			continue
		end
		-- A closed clan leaves the board.
		local ok, clan = pcall(readClan, id, false)
		if ok and clan then
			table.insert(rows, {
				rank = #rows + 1,
				id = id,
				name = clan.name,
				tag = clan.tag,
				score = score,
				size = Clans.size(clan),
				leader = Clans.leader(clan),
			})
		end
	end
	boards[week] = { time = os.clock(), rows = rows }
	return rows
end

function ClanHall.start()
	local ok, problem = pcall(function()
		stores = {
			clans = DataStoreService:GetDataStore("Clans"),
			tags = DataStoreService:GetDataStore("ClanTags"),
			pilots = DataStoreService:GetDataStore("ClanPilots"),
		}
	end)
	if not ok then
		warn(`Clans can't reach their data stores: {problem}`)
		return
	end
	pcall(MessagingService.SubscribeAsync, MessagingService, TOPIC, function(message)
		if type(message.Data) == "string" then
			pcall(refreshHere, message.Data)
		end
	end)
	Players.PlayerAdded:Connect(load)
	Players.PlayerRemoving:Connect(function(player)
		invites[player] = nil
	end)
	for _, player in Players:GetPlayers() do
		task.spawn(load, player)
	end
end

return ClanHall
