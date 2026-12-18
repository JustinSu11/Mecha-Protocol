--!strict
-- Loads and saves every player. A save that failed to load is never written back.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Levels = require(ReplicatedStorage.Shared.Levels)
local SaveRecord = require(ReplicatedStorage.Shared.SaveRecord)

local PlayerData = {}

local AUTOSAVE_EVERY = 90
-- Long enough for the server a player just left to finish saving.
local TRIES = 8
local TRY_AGAIN_AFTER = 4

local saves: { [Player]: SaveRecord.Save } = {}
-- Players whose save may be written. In Studio without DataStore access, nobody is on this list.
local writable: { [Player]: boolean } = {}
-- JobId is empty in Studio.
local server = if game.JobId ~= "" then game.JobId else "studio"

local function keyOf(player: Player): string
	return `player_{player.UserId}`
end

local function load(store: DataStore, player: Player): SaveRecord.Save?
	for try = 1, TRIES do
		local status: string, record: SaveRecord.Record? = "busy", nil
		local ok, problem = pcall(function()
			store:UpdateAsync(keyOf(player), function(raw: unknown)
				status, record = SaveRecord.open(raw, server, os.time())
				-- Returning nothing leaves the stored save as it was.
				return record
			end)
		end)
		if ok and record then
			writable[player] = true
			return record.save
		end
		if not ok then
			warn(`Loading {player.UserId} failed: {problem}`)
			if RunService:IsStudio() then
				local _, starter = SaveRecord.open(nil, server, os.time())
				warn("Studio can't reach saves, so this is a temporary new one")
				return starter and starter.save
			end
		elseif status == "broken" then
			warn(`The save of {player.UserId} can't be read`)
			return nil
		end
		if try < TRIES and player.Parent then
			task.wait(TRY_AGAIN_AFTER)
		end
	end
	return nil
end

local function write(store: DataStore, player: Player, leaving: boolean)
	local save = saves[player]
	if not save or not writable[player] then
		return
	end
	local ok, problem = pcall(function()
		store:UpdateAsync(keyOf(player), function(raw: unknown)
			if not SaveRecord.isMine(raw, server) then
				return nil
			end
			local record: SaveRecord.Record =
				{ save = save, lock = if leaving then nil else { server = server, time = os.time() } }
			return record
		end)
	end)
	if not ok then
		warn(`Saving {player.UserId} failed: {problem}`)
	end
end

-- The player's save, or nothing while it is still loading. Change it in place and it gets saved.
function PlayerData.get(player: Player): SaveRecord.Save?
	return saves[player]
end

-- Shows the player what they have. The HUD reads these.
local function publish(player: Player, save: SaveRecord.Save)
	player:SetAttribute("Scrap", save.scrap)
	player:SetAttribute("XP", save.xp)
end

function PlayerData.earn(player: Player, scrap: number, xp: number)
	local save = saves[player]
	if save then
		save.scrap += scrap
		save.xp += xp
		Levels.claim(save)
		publish(player, save)
	end
end

-- Waits for the save. Returns nothing if the player left first.
function PlayerData.wait(player: Player): SaveRecord.Save?
	while not saves[player] and player.Parent do
		task.wait(0.1)
	end
	return saves[player]
end

function PlayerData.start()
	local found, store = pcall(function()
		return DataStoreService:GetDataStore("Players")
	end)
	local function join(player: Player)
		local save = if found then load(store, player) else nil
		if not found and RunService:IsStudio() then
			local _, starter = SaveRecord.open(nil, server, os.time())
			save = starter and starter.save
			warn("Studio can't reach saves, so this is a temporary new one")
		end
		if not save then
			player:Kick("Your save couldn't be loaded. Nothing was lost. Please join again in a minute.")
			return
		end
		-- Levels added since they last played may have rewards waiting.
		Levels.claim(save)
		saves[player] = save
		publish(player, save)
		if not player.Parent then
			-- They left while it was loading, so hand it back right away.
			write(store, player, true)
			saves[player] = nil
			writable[player] = nil
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		task.spawn(join, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		write(store, player, true)
		saves[player] = nil
		writable[player] = nil
	end)

	task.spawn(function()
		while true do
			task.wait(AUTOSAVE_EVERY)
			for player in table.clone(saves) do
				write(store, player, false)
			end
		end
	end)
	game:BindToClose(function()
		-- Save everyone at once, because the server only gets 30 seconds.
		local left = 0
		for player in table.clone(saves) do
			left += 1
			task.spawn(function()
				write(store, player, true)
				left -= 1
			end)
		end
		while left > 0 do
			task.wait()
		end
	end)
end

return PlayerData
