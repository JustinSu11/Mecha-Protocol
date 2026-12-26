--!strict
-- What the admin panel does. The remote in Remotes/Admin checks the sender and the request first.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local MessagingService = game:GetService("MessagingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TeleportService = game:GetService("TeleportService")
local AdminActions = require(ReplicatedStorage.Shared.AdminActions)
local Arenas = require(ReplicatedStorage.Shared.Arenas)
local Levels = require(ReplicatedStorage.Shared.Levels)
local Docks = require(script.Parent.Docks)
local Match = require(script.Parent.Match)
local MatchServers = require(script.Parent.MatchServers)
local MechHealth = require(script.Parent.MechHealth)
local MoveGuard = require(script.Parent.MoveGuard)
local PlayerData = require(script.Parent.PlayerData)

local AdminTools = {}

export type Result = { ok: boolean, message: string, data: unknown? }
export type Ban = { userId: number, name: string, reason: string, by: string, ends: number }
export type Seen = {
	userId: number,
	name: string,
	level: number,
	scrap: number,
	clone: number,
	status: string,
	left: number?,
}

-- Players who left are still listed this long, in seconds, so they can be banned from the panel.
local REMEMBER_LEFT = 3600
-- Where a ban list is kept, so the Bans tab can show who is banned. Roblox keeps the bans themselves.
local BAN_KEY = "list"
local MOST_BANS = 200
-- How far from the target a mech lands, in studs, so the two don't stand inside each other.
local BESIDE = 80
local TOPIC = "AdminAnnounce"

local announce = Instance.new("RemoteEvent")
announce.Name = "AdminAnnounce"
announce.Parent = ReplicatedStorage

local left: { [number]: Seen } = {}
local frozen: { [Player]: boolean } = {}
local hidden: { [Instance]: number } = {}

local function result(ok: boolean, message: string, data: unknown?): Result
	return { ok = ok, message = message, data = data }
end

local function find(userId: number): Player?
	return Players:GetPlayerByUserId(userId)
end

-- The mech the player pilots, or else their body.
local function bodyOf(player: Player): Model?
	local mech = Docks.piloted(player)
	if mech then
		return mech
	end
	local character = player.Character
	return if character and character.PrimaryPart then character else nil
end

local function move(model: Model, to: CFrame)
	local isMech = model.Parent ~= nil and model.Parent.Name == "Mechs"
	if isMech then
		MoveGuard.pause(model)
	end
	model:PivotTo(to)
	local root = model.PrimaryPart
	if root then
		root.AssemblyLinearVelocity = Vector3.zero
	end
	if isMech then
		MoveGuard.watch(model)
	end
end

local function statusOf(player: Player): string
	if Docks.piloted(player) and not Docks.isOutOfMatch(player) then
		return "Fighting"
	elseif Docks.piloted(player) then
		return "Piloting"
	end
	return "In the hangar"
end

local function seen(player: Player): Seen
	local save = PlayerData.get(player)
	return {
		userId = player.UserId,
		name = player.Name,
		level = if save then Levels.at(save.xp) else 0,
		scrap = if save then save.scrap else 0,
		clone = if save then save.deaths + 1 else 0,
		status = if save and not save.firstFightDone then "First fight" else statusOf(player),
	}
end

function AdminTools.players(): Result
	local list: { Seen } = {}
	for _, player in Players:GetPlayers() do
		table.insert(list, seen(player))
	end
	local now = os.time()
	for userId, entry in left do
		-- Someone who is back is listed with the players in this server.
		if now - (entry.left or 0) > REMEMBER_LEFT or find(userId) then
			left[userId] = nil
		else
			table.insert(list, entry)
		end
	end
	return result(true, "", list)
end

function AdminTools.give(userId: number, kind: AdminActions.GiveKind, id: string, count: number): Result
	local player = find(userId)
	if not player or not PlayerData.give(player, kind, id, count) then
		return result(false, "That player isn't here, or their save hasn't loaded")
	end
	local what = if kind == "Scrap" or kind == "XP" then `{count} {kind}` else `{count} {id}`
	return result(true, `Gave {player.Name} {what}`)
end

function AdminTools.heal(userId: number): Result
	local player = find(userId)
	local mech = player and Docks.piloted(player)
	if not player or not mech then
		return result(false, "That player isn't piloting a mech")
	end
	MechHealth.repair(mech)
	return result(true, `Healed {player.Name}'s mech`)
end

function AdminTools.god(userId: number, on: boolean): Result
	local player = find(userId)
	if not player then
		return result(false, "That player isn't here")
	end
	player:SetAttribute("AdminGod", if on then true else nil)
	return result(true, `God mode {if on then "on" else "off"} for {player.Name}`)
end

function AdminTools.freeze(userId: number, on: boolean): Result
	local player = find(userId)
	local body = player and bodyOf(player)
	local root = body and body.PrimaryPart
	if not player or not root then
		return result(false, "That player has no body or mech right now")
	end
	frozen[player] = if on then true else nil
	root.Anchored = on
	local mech = Docks.piloted(player)
	if mech and not on then
		-- Roblox forgets whose device moves something that was anchored.
		Docks.handOver(player, mech)
	end
	return result(true, `{if on then "Froze" else "Unfroze"} {player.Name}`)
end

-- Moves `from` next to `to`: Go to moves the admin, Bring moves the player.
function AdminTools.meet(admin: Player, userId: number, bring: boolean): Result
	local player = find(userId)
	local target = player and bodyOf(player)
	local own = bodyOf(admin)
	if not player or not target or not own then
		return result(false, "One of you has no body or mech right now")
	end
	local mover, place = if bring then target else own, if bring then own else target
	move(mover, place:GetPivot() * CFrame.new(BESIDE, 0, 0))
	return result(true, if bring then `Brought {player.Name}` else `Went to {player.Name}`)
end

function AdminTools.kick(userId: number, reason: string): Result
	local player = find(userId)
	if not player then
		return result(false, "That player isn't here")
	end
	player:Kick(`An admin removed you from this server: {reason}`)
	return result(true, `Kicked {player.Name}`)
end

local function banStore(): DataStore?
	local ok, store = pcall(function()
		return DataStoreService:GetDataStore("AdminBans")
	end)
	return if ok then store else nil
end

-- Changes the ban list. Returns the new one, or nothing if it couldn't be stored.
local function changeBans(change: ({ Ban }) -> { Ban }): { Ban }?
	local store = banStore()
	if not store then
		return nil
	end
	local stored: { Ban }? = nil
	local ok, problem = pcall(function()
		store:UpdateAsync(BAN_KEY, function(raw: unknown)
			local list = if type(raw) == "table" then raw :: { Ban } else {}
			stored = change(list)
			return stored
		end)
	end)
	if not ok then
		warn(`The ban list couldn't be stored: {problem}`)
		return nil
	end
	return stored
end

function AdminTools.bans(): Result
	local store = banStore()
	local ok, raw = pcall(function(): unknown
		return if store then store:GetAsync(BAN_KEY) else nil
	end)
	if not ok then
		return result(false, "The ban list couldn't be loaded")
	end
	local now = os.time()
	local list: { Ban } = {}
	for _, ban in if type(raw) == "table" then raw :: { Ban } else {} do
		if ban.ends < 0 or ban.ends > now then
			table.insert(list, ban)
		end
	end
	return result(true, "", list)
end

function AdminTools.ban(admin: Player, target: number | string, days: number, reason: string): Result
	local userId: number? = if type(target) == "number" then target else nil
	if type(target) == "string" then
		local found, id = pcall(function()
			return Players:GetUserIdFromNameAsync(target)
		end)
		userId = if found then id else nil
	end
	if not userId then
		return result(false, `There is no Roblox account called {target}`)
	end
	local id: number = userId
	if id == admin.UserId then
		return result(false, "You can't ban yourself")
	end
	local seconds = AdminActions.banSeconds(days)
	local ok, problem = pcall(function()
		Players:BanAsync({
			UserIds = { id },
			Duration = seconds,
			DisplayReason = reason,
			PrivateReason = `By {admin.Name}`,
			ExcludeAltAccounts = false,
			ApplyToUniverse = true,
		})
	end)
	if not ok then
		return result(false, `Roblox refused the ban: {problem}`)
	end
	local name = if type(target) == "string" then target else (if left[id] then left[id].name else tostring(id))
	local player = find(id)
	if player then
		name = player.Name
	end
	local ends = if seconds < 0 then -1 else os.time() + seconds
	changeBans(function(list)
		local kept: { Ban } = { { userId = id, name = name, reason = reason, by = admin.Name, ends = ends } }
		for _, ban in list do
			if ban.userId ~= id and #kept < MOST_BANS then
				table.insert(kept, ban)
			end
		end
		return kept
	end)
	return result(true, `Banned {name}`)
end

function AdminTools.unban(userId: number): Result
	local ok, problem = pcall(function()
		Players:UnbanAsync({ UserIds = { userId }, ApplyToUniverse = true })
	end)
	if not ok then
		return result(false, `Roblox refused: {problem}`)
	end
	changeBans(function(list)
		local kept: { Ban } = {}
		for _, ban in list do
			if ban.userId ~= userId then
				table.insert(kept, ban)
			end
		end
		return kept
	end)
	return result(true, "Unbanned")
end

function AdminTools.wipe(userId: number): Result
	local player = find(userId)
	if not player then
		return result(false, "Only players in this server can be wiped")
	end
	if not PlayerData.wipe(player, "An admin reset your save. Join again to start over.") then
		return result(false, "The new save couldn't be stored, so nothing changed")
	end
	return result(true, `Wiped {player.Name}'s save`)
end

function AdminTools.newPlayer(admin: Player): Result
	if PlayerData.isVisiting(admin) then
		return result(false, "You are a new player right now. Join again to get your own save back")
	end
	local message = "Join again to play one visit as a new player. Your own save is back the time after."
	if not PlayerData.visitAsNew(admin, message) then
		return result(false, "Your save couldn't be stored, so nothing changed")
	end
	return result(true, "")
end

function AdminTools.refill(admin: Player): Result
	return if PlayerData.refill(admin)
		then result(true, "Your tester kit is full again")
		else result(false, "Your save hasn't loaded")
end

-- How see-through a part or a decal is. Both have Transparency, but Luau needs to know which one it is.
local function seeThrough(item: Instance): number
	if item:IsA("BasePart") then
		return item.Transparency
	end
	return if item:IsA("Decal") then item.Transparency else 0
end

local function setSeeThrough(item: Instance, value: number)
	if item:IsA("BasePart") then
		item.Transparency = value
		return
	end
	if item:IsA("Decal") then
		item.Transparency = value
	end
end

function AdminTools.hide(admin: Player, on: boolean): Result
	local parts: { Instance } = {}
	for _, model in { admin.Character :: Instance?, Docks.piloted(admin) :: Instance? } do
		for _, item in if model then model:GetDescendants() else {} do
			if item:IsA("BasePart") or item:IsA("Decal") then
				table.insert(parts, item)
			end
		end
	end
	for _, item in parts do
		local was = seeThrough(item)
		local now: number? = nil
		if on and hidden[item] == nil then
			hidden[item] = was
			now = 1
		elseif not on and hidden[item] ~= nil then
			now = hidden[item]
			hidden[item] = nil
		end
		if now then
			setSeeThrough(item, now)
		end
	end
	admin:SetAttribute("AdminHidden", if on then true else nil)
	return result(true, if on then "Others can't see you" else "Others can see you again")
end

function AdminTools.announce(admin: Player, text: string, everywhere: boolean): Result
	if everywhere then
		local ok, problem = pcall(function()
			MessagingService:PublishAsync(TOPIC, { from = admin.Name, text = text })
		end)
		if not ok then
			return result(false, `Other servers couldn't be reached: {problem}`)
		end
		-- This server hears it through the subscription too.
		return result(true, "Sent to every server")
	end
	announce:FireAllClients(admin.Name, text)
	return result(true, "Sent")
end

function AdminTools.match(step: "start" | "skip" | "end"): Result
	Match.command(step)
	return result(true, if step == "end" then "Ending the fight" else "Starting, if anyone is queued")
end

function AdminTools.bots(squads: number): Result
	Match.setBots(squads)
	return result(true, AdminActions.botsLine(squads))
end

-- One step of the test of moving between servers, see client/MoveTest. "out" moves the admin to a new reserved server
-- of this place, "back" to a public one, and "arena" loads the middle of the arena for them.
function AdminTools.move(admin: Player, step: AdminActions.MoveStep): Result
	if step == "arena" then
		local yard = workspace:FindFirstChild("SoloYard")
		if not yard or not yard:IsA("Model") then
			return result(false, "There is no arena")
		end
		local loaded = pcall(function()
			admin:RequestStreamAroundAsync(Arenas.middle(yard), 30)
		end)
		return result(loaded, if loaded then "" else "The arena didn't load")
	end
	if RunService:IsStudio() then
		return result(false, "Only works in the published game")
	end
	local mech = Docks.piloted(admin)
	if mech and mech:GetAttribute("InMatch") == true then
		return result(false, "Not while your mech is in a match")
	end
	local moved, problem = pcall(function()
		local options: TeleportOptions? = nil
		if step == "out" then
			local reserved = Instance.new("TeleportOptions")
			reserved.ReservedServerId = HttpService:GenerateGUID(false)
			options = reserved
		end
		TeleportService:TeleportAsync(MatchServers.home(), { admin }, options)
	end)
	if moved then
		return result(true, "")
	end
	warn(`Test move failed: {problem}`)
	local flooded = string.find(tostring(problem), "Flood") ~= nil
	return result(false, "Roblox didn't start the move", { flooded = flooded })
end

function AdminTools.shutdown(): Result
	for _, player in Players:GetPlayers() do
		player:Kick("The server is restarting for an update. Join again in a moment.")
	end
	return result(true, "")
end

function AdminTools.start()
	Players.PlayerRemoving:Connect(function(player)
		frozen[player] = nil
		local entry = seen(player)
		entry.left = os.time()
		left[player.UserId] = entry
	end)
	task.spawn(function()
		local ok, problem = pcall(function()
			MessagingService:SubscribeAsync(TOPIC, function(message)
				local data = message.Data
				if type(data) == "table" and type(data.from) == "string" and type(data.text) == "string" then
					announce:FireAllClients(data.from, data.text)
				end
			end)
		end)
		if not ok then
			warn(`Announcements from other servers won't arrive: {problem}`)
		end
	end)
end

return AdminTools
