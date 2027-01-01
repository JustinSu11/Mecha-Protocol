--!strict
-- Loads and saves every player. A save that failed to load is never written back.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local BestStat = require(ReplicatedStorage.Shared.BestStat)
local AdminActions = require(ReplicatedStorage.Shared.AdminActions)
local Contracts = require(ReplicatedStorage.Shared.Contracts)
local Looks = require(ReplicatedStorage.Shared.Looks)
local MatchRewards = require(ReplicatedStorage.Shared.MatchRewards)
local BlackMarket = require(ReplicatedStorage.Shared.BlackMarket)
local Crates = require(ReplicatedStorage.Shared.Crates)
local Emotes = require(ReplicatedStorage.Shared.Emotes)
local FirstBuild = require(ReplicatedStorage.Shared.FirstBuild)
local FirstSteps = require(ReplicatedStorage.Shared.FirstSteps)
local Fusing = require(ReplicatedStorage.Shared.Fusing)
local HeldParts = require(ReplicatedStorage.Shared.HeldParts)
local Levels = require(ReplicatedStorage.Shared.Levels)
local Outfit = require(ReplicatedStorage.Shared.Outfit)
local Overtime = require(ReplicatedStorage.Shared.Overtime)
local PartGoal = require(ReplicatedStorage.Shared.PartGoal)
local PartPrices = require(ReplicatedStorage.Shared.PartPrices)
local Parts = require(ReplicatedStorage.Shared.Parts)
local PilotRanks = require(ReplicatedStorage.Shared.PilotRanks)
local Products = require(ReplicatedStorage.Shared.Products)
local Purchases = require(ReplicatedStorage.Shared.Purchases)
local SaveRecord = require(ReplicatedStorage.Shared.SaveRecord)
local Settings = require(ReplicatedStorage.Shared.Settings)
local Season = require(ReplicatedStorage.Shared.Season)
local TesterKit = require(ReplicatedStorage.Shared.TesterKit)
local TimeRewards = require(ReplicatedStorage.Shared.TimeRewards)
local Titles = require(ReplicatedStorage.Shared.Titles)
local WeeklyRewards = require(ReplicatedStorage.Shared.WeeklyRewards)
local TrackingPlan = require(ReplicatedStorage.Shared.TrackingPlan)
local Admins = require(script.Parent.Admins)
local CrateDrops = require(script.Parent.CrateDrops)
local FreeRustbox = require(script.Parent.FreeRustbox)
local Tracking = require(script.Parent.Tracking)

local PlayerData = {}

local AUTOSAVE_EVERY = 90
-- In `extras`, marks a save whose admin asked to play one visit as a new player.
local NEW_PLAYER = "AdminNewPlayer"
-- Long enough for the server a player just left to finish saving.
local TRIES = 8
local TRY_AGAIN_AFTER = 4
-- A server that shuts down only gets 30 seconds for all of it.
local RELEASE_TRIES = 4
local RELEASE_AGAIN_AFTER = 3
-- Someone about to move to another server waits for this.
local HAND_OVER_TRIES = 3
local HAND_OVER_AGAIN_AFTER = 1
-- A server that crashed holds the save for up to five minutes.
local NOT_LOADED = "Your save couldn't be loaded, so nothing was changed. Please join again in five minutes."

local random = Random.new()
local saves: { [Player]: SaveRecord.Save } = {}
local playerStore: DataStore? = nil
-- Players whose save may be written. In Studio without DataStore access, nobody is on this list.
local writable: { [Player]: boolean } = {}
-- Admins who play one visit as a new player. Their save here is a temporary one and never writable. Also everyone whose
-- save is being wiped right now.
local visiting: { [Player]: boolean } = {}
-- Saves of people who left and that aren't stored yet, by user id. If they come back to this server, they go on with it.
-- Until then this server tries to store them again.
local unstored: { [number]: SaveRecord.Save } = {}
-- Players on their way to another server, whose save isn't theirs to change here: true once it is stored for that
-- server, false while it is on its way there or back.
local handed: { [Player]: boolean } = {}
-- Saves being handed over right now.
local handing: { [SaveRecord.Save]: boolean } = {}
-- The visit that joined last, by user id, until its save is handed back.
local newest: { [number]: Player } = {}
-- JobId is empty in Studio.
local server = if game.JobId ~= "" then game.JobId else "studio"
-- Players who had never played when they joined. Only they go through the onboarding funnel.
local newcomers: { [Player]: boolean } = {}
-- The level this server's players are in, such as Solo. Every tracked event carries it.
local place = "Unknown"

-- What a player holds of each tracked currency, and how far they are.
type Totals = {
	currencies: { [string]: number },
	level: number,
	season: number,
	seasonXp: number,
}

local function totals(save: SaveRecord.Save): Totals
	local crates, parts = 0, 0
	for _, count in save.crates do
		crates += count
	end
	for _, count in save.owned do
		parts += count
	end
	return {
		currencies = { Scrap = save.scrap, Crates = crates, Parts = parts },
		level = save.level,
		season = Season.level(save.season),
		seasonXp = save.season.xp,
	}
end

-- Reports what changed since `before`: each currency that went up or down, new account levels and season levels.
local function report(player: Player, save: SaveRecord.Save, before: Totals, transaction: string, item: string)
	local after = totals(save)
	for _, currency in TrackingPlan.currencies do
		local was, now = before.currencies[currency] or 0, after.currencies[currency] or 0
		if now > was then
			Tracking.economy(player, "Source", currency, now - was, now, transaction, item)
		elseif now < was then
			Tracking.economy(player, "Sink", currency, was - now, now, transaction, item)
		end
	end
	if after.level > before.level then
		Tracking.setFields(player, TrackingPlan.levelBand(after.level), place)
		for level = before.level + 1, after.level do
			Tracking.level(player, "Account", level)
		end
		if newcomers[player] and after.level >= 2 then
			Tracking.step(player, TrackingPlan.ONBOARDING, "Reached level 2")
		end
	end
	local session = `Season {save.season.number}`
	if save.season.number > 0 and after.seasonXp > before.seasonXp then
		Tracking.step(player, "Season", "Earned season XP", session)
	end
	if after.season > before.season then
		if after.season >= 5 then
			Tracking.step(player, "Season", "Season level 5", session)
		end
		if after.season >= 20 then
			Tracking.step(player, "Season", "Season level 20", session)
		end
		if after.season >= Season.LEVELS then
			Tracking.step(player, "Season", "Last season level", session)
		end
	end
end

-- Whether the player had never finished a match before this visit.
function PlayerData.isNewcomer(player: Player): boolean
	return newcomers[player] == true
end

-- Whether this is an admin's visit as a new player, or their save is being wiped. Nothing of it is stored, so nothing paid
-- for may be handed out in it.
function PlayerData.isVisiting(player: Player): boolean
	return visiting[player] == true
end

-- Whether the player's save has loaded, also while they are leaving.
function PlayerData.hasLoaded(player: Player): boolean
	return newcomers[player] ~= nil
end

-- Names the level this server runs, such as Solo, for the tracked events.
function PlayerData.setPlace(name: string)
	place = name
	-- A match's server only knows it once it has read who is coming, and a save can be there before.
	for player, save in saves do
		Tracking.setFields(player, TrackingPlan.levelBand(save.level), place)
	end
end

local function keyFor(userId: number): string
	return `player_{userId}`
end

local function keyOf(player: Player): string
	return keyFor(player.UserId)
end

local function load(store: DataStore, player: Player): SaveRecord.Save?
	for try = 1, TRIES do
		local status: string, record: SaveRecord.Record? = "busy", nil
		local isVisit = false
		local ok, problem = pcall(function()
			store:UpdateAsync(keyOf(player), function(raw: unknown)
				status, record = SaveRecord.open(raw, server, os.time())
				local newer = unstored[player.UserId]
				if record and newer and SaveRecord.isMine(raw, server) then
					record.save = newer
				elseif record then
					-- This server didn't have the lock anymore, so the stored save is the newer one. Forget the old one right here:
					-- if Roblox stores this but its answer gets lost, the next try finds the lock of this server again.
					unstored[player.UserId] = nil
				end
				isVisit = record ~= nil and record.save.extras[NEW_PLAYER] ~= nil
				if record and isVisit then
					-- This visit is played on a temporary save, so the real one is stored for good right here: without the
					-- mark and without the lock.
					record.save.extras[NEW_PLAYER] = nil
					record.lock = nil
				end
				-- Returning nothing leaves the stored save as it was.
				return record
			end)
		end)
		if ok and record then
			unstored[player.UserId] = nil
			if isVisit then
				local _, starter = SaveRecord.open(nil, server, os.time())
				visiting[player] = true
				return starter and starter.save
			end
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

-- Whether the same person is back on this server. Their new visit has the save then.
local function isBack(player: Player): boolean
	local now = Players:GetPlayerByUserId(player.UserId)
	return now ~= nil and now ~= player
end

-- Returns whether the save was stored, and whether Roblox failed, so trying again may help.
local function write(store: DataStore, player: Player, leaving: boolean): (boolean, boolean)
	local save = saves[player]
	if not save or not writable[player] then
		return false, false
	end
	-- Rewards, sales, purchases and admins all add up, and every one of them is stored from here.
	SaveRecord.clamp(save)
	local stored = false
	local ok, problem = pcall(function()
		store:UpdateAsync(keyOf(player), function(raw: unknown)
			-- Roblox may call this more than once, so only the last time counts.
			-- Someone who is already back has the save, and this would take away what they did since. A slow write of a
			-- visit that is over must not land either, because they may have come back and left again meanwhile.
			stored = SaveRecord.isMine(raw, server)
				and saves[player] == save
				and newest[player.UserId] == player
				and not isBack(player)
			if not stored then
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
	-- How many saves in a row have failed. The player's screen says so once saving keeps failing.
	local fails = player:GetAttribute("SaveFails")
	if not ok then
		player:SetAttribute("SaveFails", (if type(fails) == "number" then fails else 0) + 1)
	elseif stored then
		player:SetAttribute("SaveFails", nil)
	end
	return ok and stored, not ok
end

-- Pays out what someone who leaves still gets, before their save is stored for the last time.
local lastPay: ((Player) -> ())? = nil

-- Sets what runs right before the save of someone who leaves is stored. It must not wait.
function PlayerData.beforeLeaving(run: (Player) -> ())
	lastPay = run
end

-- Stores the save of someone who leaves and hands it back. Roblox sometimes fails once, and nobody saves it later.
local function release(store: DataStore, player: Player)
	if lastPay then
		local ok, problem = pcall(lastPay, player)
		if not ok then
			warn(`Paying {player.UserId}, who leaves, failed: {problem}`)
		end
	end
	-- A newer visit already read the store, so this one must not be kept to write later.
	-- A save that is being handed over is kept there already, and there is none here to put over it.
	if saves[player] and writable[player] and newest[player.UserId] == player then
		unstored[player.UserId] = saves[player]
	end
	for try = 1, RELEASE_TRIES do
		local stored, failed = write(store, player, true)
		if stored then
			unstored[player.UserId] = nil
		end
		if not failed or try == RELEASE_TRIES then
			return
		end
		task.wait(RELEASE_AGAIN_AFTER)
		if isBack(player) then
			return
		end
	end
end

-- Tries once more to store the save of someone who left. Returns false if Roblox failed, so it is still unsaved.
local function writeLeft(store: DataStore, userId: number): boolean
	local save = unstored[userId]
	if not save then
		return true
	end
	local finished = false
	local ok, problem = pcall(function()
		store:UpdateAsync(keyFor(userId), function(raw: unknown)
			finished = false
			-- Their new visit on this server has it by now.
			if unstored[userId] ~= save then
				return nil
			end
			-- Either it is written now, or it is stored already or another server has had it since, so this one is old.
			finished = true
			if not SaveRecord.isMine(raw, server) then
				return nil
			end
			-- A lock that ran out long ago is free for every other server. It still counts as this server's own, so if the
			-- answer to a hand-over gets lost and the player stays, their saves go on landing.
			local lock = if handing[save] then { server = server, time = 0 } else nil
			local record: SaveRecord.Record = { save = save, lock = lock }
			return record
		end)
	end)
	if not ok then
		warn(`Saving {userId}, who left, failed: {problem}`)
	elseif finished and unstored[userId] == save then
		unstored[userId] = nil
	end
	return ok
end

-- Call once a visit's save is handed back. A newer visit may have taken their place meanwhile.
local function forget(player: Player)
	if newest[player.UserId] == player then
		newest[player.UserId] = nil
	end
end

-- The player's save, or nothing while it is still loading. Change it in place and it gets saved.
function PlayerData.get(player: Player): SaveRecord.Save?
	return saves[player]
end

-- The save of any player, only to look at. Someone who isn't in this server gets read from the store, so it may be a few
-- minutes old, and that throws if the store can't be reached. Nothing if they never played.
function PlayerData.peek(userId: number): SaveRecord.Save?
	local player = Players:GetPlayerByUserId(userId)
	if player then
		return saves[player]
	end
	local store = assert(playerStore, "The saves can't be reached")
	return SaveRecord.peek((store:GetAsync(keyFor(userId))))
end

-- Puts the title the player wears into "Title", which the tag over their head shows. "WeeklyTitle" says whether they
-- hold the weekly leaderboard's title, as WeeklyPayout finds out.
local function showTitle(player: Player, save: SaveRecord.Save)
	local title = Titles.shown(save.extras, player:GetAttribute("WeeklyTitle") == true)
	player:SetAttribute("Title", if title then title.name else nil)
end

function PlayerData.showTitle(player: Player)
	local save = saves[player]
	if save then
		showTitle(player, save)
	end
end

-- Wears one of the player's titles, or "" to go back to the one shown by default. False if they don't have it.
function PlayerData.wearTitle(player: Player, id: string): boolean
	local save = saves[player]
	if not save or not Titles.wear(save.extras, id, player:GetAttribute("WeeklyTitle") == true) then
		return false
	end
	showTitle(player, save)
	return true
end

-- Wears one of the player's mech looks, or none with "". False if they don't have it.
function PlayerData.wearLook(player: Player, id: string): boolean
	local save = saves[player]
	if not save or not Looks.wear(save.extras, id) then
		return false
	end
	player:SetAttribute(Looks.WORN, save.extras[Looks.WORN])
	return true
end

-- Keeps the order of the player's emote wheel. The ids have passed Emotes.readOrder.
function PlayerData.orderEmotes(player: Player, ids: { string })
	local save = saves[player]
	if save then
		save.emotes = ids
		player:SetAttribute(Emotes.ORDER, table.concat(ids, ","))
	end
end

-- Keeps an outfit that has passed Outfit.read. Returns all of the player's, or nothing if they have no room left.
function PlayerData.keepOutfit(player: Player, text: string): { string }?
	local save = saves[player]
	if not save then
		return nil
	end
	-- Saving the same one again changes nothing, also with no room left.
	if not table.find(save.outfits, text) then
		if #save.outfits >= Outfit.MOST_SAVED then
			return nil
		end
		table.insert(save.outfits, text)
	end
	return save.outfits
end

-- Deletes one of the player's outfits. Returns the ones that are left.
function PlayerData.dropOutfit(player: Player, at: number): { string }
	local save = saves[player]
	if save and save.outfits[at] then
		table.remove(save.outfits, at)
	end
	return if save then save.outfits else {}
end

-- Their device reads its settings from these.
local function showSettings(player: Player, save: SaveRecord.Save)
	for _, setting in Settings.list do
		player:SetAttribute(`Setting{setting.id}`, Settings.get(save.settings, setting.id))
	end
end

function PlayerData.saveSettings(player: Player, values: Settings.Values)
	local save = saves[player]
	if save then
		save.settings = values
		showSettings(player, save)
	end
end

-- Shows the player what they have. The HUD and the crate screen read these.
local function publish(player: Player, save: SaveRecord.Save)
	-- Everything that gives or takes parts ends up here.
	PartGoal.settle(save)
	player:SetAttribute("PartGoal", save.goal)
	player:SetAttribute("Scrap", save.scrap)
	player:SetAttribute("XP", save.xp)
	for id in Crates.list do
		player:SetAttribute(`{id}Crates`, save.crates[id] or 0)
	end
	player:SetAttribute("ForbiddenWithin", (Crates.list.Kingpin.guarantee or 1) - save.kingpinDry)
	player:SetAttribute("ForbiddenMark", save.kingpinMark)
	for feat in Achievements.FEATS do
		player:SetAttribute(`Feat{feat}`, save.feats[feat] or 0)
	end
	-- The contract screen shows nothing done once the day is over.
	player:SetAttribute("ContractDay", save.daily.day)
	for _, tier in Contracts.tiers do
		for _, item in tier do
			player:SetAttribute(`Contract{item.id}`, save.daily.progress[item.id] or 0)
		end
	end
	player:SetAttribute("MatchesToday", save.daily.progress[MatchRewards.KEY] or 0)
	player:SetAttribute("SecondsToday", save.daily.progress[TimeRewards.KEY] or 0)
	player:SetAttribute("WardenFights", CrateDrops.fightsThisWeek(save.drops, os.time()))
	player:SetAttribute("WardenGoal", CrateDrops.FIGHTS_FOR_WARDEN)
	-- The builder shows the palettes and finishes they have.
	for key, count in save.extras do
		player:SetAttribute(key, count)
	end
	player:SetAttribute("Clone", save.deaths + 1)
	player:SetAttribute(Emotes.ORDER, table.concat(save.emotes, ","))
	showTitle(player, save)
	showSettings(player, save)
	-- The shop's Season tab shows the level, the bar to the next one and whether the premium track is open.
	player:SetAttribute("SeasonNumber", save.season.number)
	player:SetAttribute("SeasonLevel", Season.level(save.season))
	player:SetAttribute("SeasonXp", Season.intoLevel(save.season))
	player:SetAttribute("SeasonPass", save.season.passes > 0)
end

-- Gives the first steps the player has done since the last look. The alerts read the attribute, which has the IDs of all
-- the steps done on this visit, so two at once both show.
local function giveSteps(player: Player, save: SaveRecord.Save, beatTarget: boolean?)
	local before = totals(save)
	local new = FirstSteps.claim(save, beatTarget)
	if #new == 0 then
		return
	end
	local seen = player:GetAttribute("EarnedSteps")
	local ids = if type(seen) == "string" then { seen } else {}
	for _, step in new do
		table.insert(ids, step.id)
		Tracking.event(player, "FirstStep", 1, step.id)
	end
	report(player, save, before, "Onboarding", "First steps")
	publish(player, save)
	player:SetAttribute("EarnedSteps", table.concat(ids, " "))
end

-- Counts a finished fight toward crates. Returns the ones it gave.
function PlayerData.finishFight(player: Player): { string }
	local save = saves[player]
	if not save then
		return {}
	end
	local before = totals(save)
	local given = CrateDrops.finishFight(save.drops, os.time())
	for _, id in given do
		save.crates[id] = (save.crates[id] or 0) + 1
	end
	report(player, save, before, "Gameplay", "Match drop")
	publish(player, save)
	return given
end

-- Call when a pilot dies in a match. They wake up as the next clone.
function PlayerData.countDeath(player: Player)
	local save = saves[player]
	if save then
		save.deaths += 1
		publish(player, save)
		Tracking.event(player, "Died")
	end
end

-- Keeps the numbers from a match that are this player's best yet.
function PlayerData.recordBests(player: Player, mine: BestStat.Stats)
	local save = saves[player]
	if save then
		BestStat.keep(save.feats, mine)
	end
end

-- Counts a finished match toward achievements. Returns the IDs of the ones it completed.
function PlayerData.recordFeats(player: Player, match: Achievements.Match): { string }
	local save = saves[player]
	if not save then
		return {}
	end
	local before = totals(save)
	Achievements.count(save.feats, match)
	local new = Achievements.claim(save)
	report(player, save, before, "Gameplay", "Achievement")
	publish(player, save)
	giveSteps(player, save)
	return new
end

-- Counts today as a day played. Returns the ID of the title of the pilot rank it reached, or "".
function PlayerData.countDay(player: Player): string
	local save = saves[player]
	if not save then
		return ""
	end
	local before = totals(save)
	local rank = PilotRanks.count(save, os.time() // Contracts.DAY)
	report(player, save, before, "TimedReward", "Pilot rank")
	publish(player, save)
	return if rank then rank.title else ""
end

-- Counts a finished match toward today's contracts and gives the crates of the ones it finished. Returns their IDs.
function PlayerData.recordContracts(player: Player, match: Achievements.Match): { string }
	local save = saves[player]
	if not save then
		return {}
	end
	local before = totals(save)
	local ids: { string } = {}
	for _, item in Contracts.count(save.daily, os.time() // Contracts.DAY, match) do
		save.crates[item.crate] = (save.crates[item.crate] or 0) + 1
		table.insert(ids, item.id)
	end
	report(player, save, before, "TimedReward", "Contract")
	publish(player, save)
	return ids
end

-- Counts a finished match toward today's match rewards and gives the ones it earned. Returns their match counts.
function PlayerData.recordMatchRewards(player: Player, match: Achievements.Match): { number }
	local save = saves[player]
	if not save then
		return {}
	end
	local before = totals(save)
	local earned: { number } = {}
	for _, reward in MatchRewards.count(save.daily, os.time() // Contracts.DAY, match) do
		save.scrap += reward.scrap or 0
		if reward.crate then
			save.crates[reward.crate] = (save.crates[reward.crate] or 0) + 1
		end
		table.insert(earned, reward.matches)
	end
	report(player, save, before, "TimedReward", "Match reward")
	publish(player, save)
	return earned
end

-- Counts more time played today and gives the time rewards it earned. The Daily window and the alerts read the
-- attributes.
function PlayerData.recordTime(player: Player, seconds: number)
	local save = saves[player]
	if not save then
		return
	end
	local day = os.time() // Contracts.DAY
	local isNewDay = save.daily.day ~= day
	local before = totals(save)
	local earned = TimeRewards.count(save.daily, day, seconds)
	if isNewDay then
		-- Or the same reward as the last one of yesterday comes without an alert.
		player:SetAttribute("EarnedTimeReward", nil)
	end
	for _, reward in earned do
		save.scrap += reward.scrap or 0
		if reward.crate then
			save.crates[reward.crate] = (save.crates[reward.crate] or 0) + 1
		end
		player:SetAttribute("EarnedTimeReward", reward.minutes)
		Tracking.event(player, "TimeReward", 1, `{reward.minutes} min`)
	end
	if #earned > 0 or isNewDay then
		report(player, save, before, "TimedReward", "Time played")
		publish(player, save)
	else
		player:SetAttribute("SecondsToday", TimeRewards.played(save.daily, day))
	end
end

-- Settles one leaderboard week, with a reward if the player earned one. Returns false if it was settled before.
-- The week and the crates are in the same save, so one is never stored without the other.
function PlayerData.payWeek(player: Player, week: number, reward: WeeklyRewards.Reward?): boolean
	local save = saves[player]
	if not save or week <= save.paidWeek then
		return false
	end
	save.paidWeek = week
	if reward then
		local before = totals(save)
		save.crates[reward.crate] = (save.crates[reward.crate] or 0) + reward.count
		report(player, save, before, "TimedReward", "Weekly")
		publish(player, save)
	end
	return true
end

-- Ends the new player's first fight for good. Winning it brings their free Rustbox now, skipping it after a match.
function PlayerData.finishFirstFight(player: Player, won: boolean)
	local save = saves[player]
	if not save then
		return
	end
	local before = totals(save)
	if FreeRustbox.finishFight(save, won) then
		report(player, save, before, "Onboarding", "First fight")
		publish(player, save)
	end
	giveSteps(player, save, won)
end

-- Remembers that the player saved a mech, so the builder's tips for new players stay away from now on. Saving can also
-- finish a first step.
function PlayerData.markBuilt(player: Player)
	local save = saves[player]
	if save then
		save.extras[FirstBuild.DONE] = 1
		player:SetAttribute(FirstBuild.DONE, 1)
		giveSteps(player, save)
	end
end

-- Call after every match, also without damage. Returns the free Rustbox if the player skipped or ignored the first fight.
function PlayerData.finishFirstMatch(player: Player): { string }
	local save = saves[player]
	if not save then
		return {}
	end
	local before = totals(save)
	if not FreeRustbox.finishMatch(save) then
		return {}
	end
	report(player, save, before, "Onboarding", "First match")
	publish(player, save)
	return { "Rustbox" }
end

-- Maps each part that no saved build needs to how many the player could give up.
function PlayerData.spares(player: Player): { [string]: number }
	local found: { [string]: number } = {}
	local save = saves[player]
	if save then
		for id in save.owned do
			local spare = Fusing.spare(id, save.owned, save.builds)
			if spare > 0 then
				found[id] = spare
			end
		end
	end
	return found
end

-- Uses up ten parts to make one of the next grade. Returns what went wrong, or nothing if it worked.
function PlayerData.fuse(player: Player, target: string, used: { [string]: number }): string?
	local save = saves[player]
	if not save then
		return "Your save hasn't loaded"
	end
	local problem = Fusing.problem(target, used, save.owned, save.builds)
	if problem then
		return problem
	end
	local before = totals(save)
	for id, count in used do
		save.owned[id] -= count
	end
	save.owned[target] = (save.owned[target] or 0) + 1
	report(player, save, before, "Fusing", "Fuse")
	publish(player, save)
	Tracking.event(player, "PartsFused", 1, Parts.list[target] and `Grade {Parts.list[target].grade}` or nil)
	return nil
end

-- How many of a part the player has, and how many of those no saved build needs.
function PlayerData.countPart(player: Player, id: string): (number, number)
	local save = saves[player]
	if not save then
		return 0, 0
	end
	return save.owned[id] or 0, Fusing.spare(id, save.owned, save.builds)
end

-- Buys one part with Scrap. Returns false if it isn't sold for Scrap or costs too much.
function PlayerData.buyPart(player: Player, id: string): boolean
	local save = saves[player]
	local price = PartPrices.buy(id)
	if not save or not price or save.scrap < price then
		return false
	end
	local before = totals(save)
	save.scrap -= price
	save.owned[id] = (save.owned[id] or 0) + 1
	report(player, save, before, "Shop", "Part store")
	publish(player, save)
	return true
end

-- The Black Market offers a player already bought on `day`.
function PlayerData.boughtOffers(player: Player, day: number): { [string]: number }
	local save = saves[player]
	return if save and save.market.day == day then save.market.bought else {}
end

-- Buys a Black Market offer with Scrap, once for each player and day.
function PlayerData.buyOffer(player: Player, offer: BlackMarket.Offer, day: number): boolean
	local save = saves[player]
	if not save or save.scrap < offer.price or PlayerData.boughtOffers(player, day)[offer.id] then
		return false
	end
	if save.market.day ~= day then
		save.market = { day = day, bought = {} }
	end
	local before = totals(save)
	save.market.bought[offer.id] = 1
	save.scrap -= offer.price
	save.owned[offer.id] = (save.owned[offer.id] or 0) + 1
	report(player, save, before, "Shop", "Black Market")
	publish(player, save)
	return true
end

-- Sells one part that no saved build needs, never the last one.
function PlayerData.sellPart(player: Player, id: string): boolean
	local save = saves[player]
	local price = PartPrices.sell(id)
	if not save or not price then
		return false
	end
	if Fusing.extra(save.owned[id] or 0, Fusing.spare(id, save.owned, save.builds)) < 1 then
		return false
	end
	local before = totals(save)
	save.scrap += price
	save.owned[id] -= 1
	report(player, save, before, "Shop", "Sold part")
	publish(player, save)
	return true
end

-- Buys one crate with Scrap. Returns false if it isn't sold for Scrap or costs too much.
-- The caller checks first that the player may buy random items.
function PlayerData.buyCrate(player: Player, id: string): boolean
	local save = saves[player]
	local crate = Crates.list[id]
	local price = crate and crate.price
	if not save or not price or save.scrap < price then
		return false
	end
	local before = totals(save)
	save.scrap -= price
	save.crates[id] = (save.crates[id] or 0) + 1
	report(player, save, before, "Shop", "Scrap crate")
	publish(player, save)
	return true
end

-- Opens one crate, or as many as allowed at once, and adds their parts. Returns the parts of each crate with its main
-- one first, or nothing if there was no crate.
function PlayerData.openCrates(player: Player, id: string, choice: string, many: boolean): ({ string }?, number)
	local save = saves[player]
	local crate = Crates.list[id]
	local count = if save then save.crates[id] or 0 else 0
	if not save or not crate or count < 1 or not table.find(Crates.CHOICES, choice) then
		return nil, 0
	end
	local before = totals(save)
	local amount = if many then math.min(count, Crates.MOST_AT_ONCE) else 1
	local held = HeldParts.read(workspace:GetAttribute("HeldParts"))
	local dryBefore = if id == "Kingpin" then save.kingpinDry else 0
	local parts, dry = Crates.openMany(crate, choice, function()
		return random:NextNumber()
	end, amount, dryBefore, held, save.kingpinMark)
	if id == "Kingpin" then
		save.kingpinDry = dry
	end
	save.crates[id] = count - amount
	for _, part in parts do
		save.owned[part] = (save.owned[part] or 0) + 1
	end
	report(player, save, before, "Gameplay", id)
	Tracking.event(player, "CratesOpened", amount, id)
	publish(player, save)
	return parts, dryBefore
end

-- Marks the Forbidden part the player is chasing, or clears the mark with "". False if it can't be marked.
function PlayerData.markForbidden(player: Player, id: string): boolean
	local save = saves[player]
	if not save or (id ~= "" and not Crates.canMark(id, HeldParts.read(workspace:GetAttribute("HeldParts")))) then
		return false
	end
	save.kingpinMark = if id == "" then nil else id
	publish(player, save)
	return true
end

-- Picks the part the player works toward, or clears it with "". False if Scrap can't buy it.
function PlayerData.setPartGoal(player: Player, id: string): boolean
	local save = saves[player]
	if not save or not PartGoal.pick(save, id) then
		return false
	end
	publish(player, save)
	return true
end

-- Whether the player may buy a product right now.
function PlayerData.canBuy(player: Player, product: Products.Product): boolean
	local save = saves[player]
	return save ~= nil and not visiting[player] and Purchases.isAllowed(save, product, os.time())
end

-- Remembers who a gift is for, because Roblox only names the product when it reports the purchase. Call `store` after it.
function PlayerData.planGift(player: Player, product: number, receiver: number)
	local save = saves[player]
	if save then
		save.gifting[tostring(product)] = receiver
	end
end

function PlayerData.receiverOf(player: Player, product: number): number?
	local save = saves[player]
	return save and save.gifting[tostring(product)]
end

function PlayerData.hasPurchase(player: Player, purchase: string): boolean
	local save = saves[player]
	return save ~= nil and table.find(save.receipts, purchase) ~= nil
end

-- Notes that a gift was sent, so the buyer's purchase counts as handed out. Call `store` after it.
function PlayerData.noteGift(player: Player, purchase: string, product: number)
	local save = saves[player]
	if save then
		save.gifting[tostring(product)] = nil
		Purchases.note(save, purchase)
	end
end

-- Gives the player what they or a friend bought with Robux, once for each purchase. Call `store` after it.
function PlayerData.addPurchase(
	player: Player,
	purchase: string,
	product: Products.Product,
	isRestricted: boolean,
	number: number?
)
	local save = saves[player]
	local held = if save then totals(save) else nil
	if save and held and Purchases.add(save, purchase, product, os.time() // BlackMarket.DAY, isRestricted, number) then
		report(player, save, held, "IAP", product.kind)
		publish(player, save)
		-- The shop looks again at what the player has when this changes.
		local before = player:GetAttribute("Purchases")
		player:SetAttribute("Purchases", (if typeof(before) == "number" then before else 0) + 1)
	end
end

-- An admin gives a player something from the panel. The caller checked the admin and the request.
function PlayerData.give(player: Player, kind: AdminActions.GiveKind, id: string, count: number): boolean
	local save = saves[player]
	if not save then
		return false
	end
	if kind == "Part" then
		save.owned[id] = (save.owned[id] or 0) + count
	elseif kind == "Crate" then
		save.crates[id] = (save.crates[id] or 0) + count
	elseif kind == "Scrap" then
		save.scrap += count
	else
		save.xp += count
		Levels.claim(save)
	end
	publish(player, save)
	giveSteps(player, save)
	return true
end

-- Tops an admin's save up to the tester kit again.
function PlayerData.refill(player: Player): boolean
	local save = saves[player]
	if not save then
		return false
	end
	TesterKit.fill(save)
	publish(player, save)
	return true
end

-- Starts the player over with a new save, stores it and sends them out of the server. Returns whether it was stored.
function PlayerData.wipe(player: Player, message: string): boolean
	local _, starter = SaveRecord.open(nil, server, os.time())
	local old = saves[player]
	if not old or not starter then
		return false
	end
	-- A purchase or a gift that arrives while this is stored would be lost with one of the two saves. Roblox sends the
	-- purchase again, and the gift stays in its box.
	local wasVisiting = visiting[player]
	visiting[player] = true
	saves[player] = starter.save
	local stored = RunService:IsStudio() and not writable[player]
		or playerStore ~= nil and write(playerStore, player, true)
	if stored then
		-- Nothing is written again once they are gone, so the old save can't come back.
		writable[player] = nil
		player:Kick(message)
	else
		-- They stay and play on, so the next autosave has to write what they had.
		saves[player] = old
		visiting[player] = wasVisiting
	end
	return stored
end

-- Marks the player's save, so their next visit is played as a new player, and sends them out of the server. The save
-- itself stays as it is, and leaving hands it back as always. Returns false, and keeps them here, if it wasn't stored.
function PlayerData.visitAsNew(player: Player, message: string): boolean
	local save = saves[player]
	if not save or visiting[player] then
		return false
	end
	save.extras[NEW_PLAYER] = 1
	-- The lock stays until they are gone. If only the answer got lost, this server can still save over the mark.
	local stored = RunService:IsStudio() and not writable[player]
		or playerStore ~= nil and write(playerStore, player, false)
	if stored then
		player:Kick(message)
	else
		save.extras[NEW_PLAYER] = nil
	end
	return stored
end

-- Saves the player right now. Returns whether it worked.
function PlayerData.store(player: Player): boolean
	if RunService:IsStudio() and saves[player] and not writable[player] and not visiting[player] then
		-- A temporary save in Studio is never stored, and purchases there are only tests.
		return true
	end
	return playerStore ~= nil and write(playerStore, player, false)
end

-- Uses up one fight of Overtime, if the player has any. Returns the extra Scrap for a normal pay of `scrap`.
function PlayerData.useOvertime(player: Player, scrap: number): number
	local save = saves[player]
	return if save then Overtime.use(save.extras, scrap) else 0
end

-- `seasonOnly` is XP that counts for the season and not for the account level.
function PlayerData.earn(player: Player, scrap: number, xp: number, seasonOnly: number?)
	local save = saves[player]
	if save then
		local before = totals(save)
		save.scrap += scrap
		save.xp += xp
		report(player, save, before, "Gameplay", "Match pay")
		before = totals(save)
		Levels.claim(save)
		Season.earn(save, xp + (seasonOnly or 0), os.time() // BlackMarket.DAY)
		report(player, save, before, "Gameplay", "Level reward")
		publish(player, save)
		giveSteps(player, save)
	end
end

-- Stores the save for the next server and takes it away from this one. Call before moving a player to another server
-- of the game. Returns false, and leaves them playing on as before, if it wasn't surely stored.
function PlayerData.handOver(player: Player): boolean
	while handed[player] == false do
		task.wait(0.1)
	end
	if handed[player] then
		return true
	end
	local save, store = saves[player], playerStore
	-- A save that is marked for a visit as a new player is on its way out already.
	if
		not save
		or not store
		or not writable[player]
		or visiting[player]
		or save.extras[NEW_PLAYER]
		or not player.Parent
	then
		return false
	end
	local userId = player.UserId
	SaveRecord.clamp(save)
	-- From here on nothing can be earned or bought that the next server wouldn't know of, and no autosave that is still
	-- under way puts the lock back. Should they leave meanwhile, it is stored like the save of anyone who left.
	saves[player] = nil
	handed[player] = false
	unstored[userId] = save
	handing[save] = true
	for try = 1, HAND_OVER_TRIES do
		writeLeft(store, userId)
		if unstored[userId] ~= save or try == HAND_OVER_TRIES then
			break
		end
		task.wait(HAND_OVER_AGAIN_AFTER)
		if isBack(player) then
			break
		end
	end
	handing[save] = nil
	local stored = unstored[userId] ~= save
	if not player.Parent then
		handed[player] = nil
		forget(player)
	elseif stored then
		handed[player] = true
		writable[player] = nil
		player:SetAttribute("SaveFails", nil)
	else
		handed[player] = nil
		unstored[userId] = nil
		saves[player] = save
	end
	return stored
end

-- For a player whose move failed after their save was handed over: loads it again, so they play on here. Returns
-- whether they have their save.
function PlayerData.takeBack(player: Player): boolean
	while handed[player] == false do
		task.wait(0.1)
	end
	local store = playerStore
	if not handed[player] or not store then
		return saves[player] ~= nil
	end
	handed[player] = false
	local save = load(store, player)
	handed[player] = nil
	saves[player] = save
	if not player.Parent then
		-- As on joining: they left while it was loading, so hand it back.
		release(store, player)
		forget(player)
		saves[player] = nil
		writable[player] = nil
		return false
	end
	if not save then
		forget(player)
		player:Kick(NOT_LOADED)
		return false
	end
	publish(player, save)
	return true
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
	playerStore = if found then store else nil
	local function join(player: Player)
		newest[player.UserId] = player
		-- Testers in Studio get everything, and their real save is neither read nor written.
		local isTester = RunService:IsStudio() and workspace:GetAttribute("TesterKit") ~= false
		local save = if found and not isTester then load(store, player) else nil
		if isTester then
			local _, starter = SaveRecord.open(nil, server, os.time())
			save = starter and starter.save
			if save then
				TesterKit.fill(save)
			end
			warn(
				"Studio tester kit: every part, crate and color. It is never saved. Set Workspace TesterKit to false to stop"
			)
		elseif not found and RunService:IsStudio() then
			local _, starter = SaveRecord.open(nil, server, os.time())
			save = starter and starter.save
			warn("Studio can't reach saves, so this is a temporary new one")
		end
		if not save then
			player:Kick(NOT_LOADED)
			return
		end
		if not visiting[player] and not RunService:IsStudio() and Admins.isAdmin(player.UserId) then
			-- Admins test the live game, so their real save gets everything too. Not in Studio: there the TesterKit
			-- attribute decides, and false gives an admin a normal save too.
			TesterKit.fill(save)
		end
		-- Levels and titles added since they last played may be waiting.
		Levels.claim(save)
		Achievements.claim(save)
		saves[player] = save
		-- Someone who left before their first match is still new. Only matches give XP.
		newcomers[player] = save.xp == 0
		Tracking.setFields(player, TrackingPlan.levelBand(save.level), place)
		if newcomers[player] then
			Tracking.step(player, TrackingPlan.ONBOARDING, "Joined")
		end
		Tracking.step(player, "Daily", "Played today", `Day {os.time() // Contracts.DAY}`)
		publish(player, save)
		-- Someone who played before there were first steps gets the ones they have done already.
		giveSteps(player, save)
		if not player.Parent then
			-- They left while it was loading, so hand it back right away. Not if they have been back since: that visit
			-- has the save, and this one may be older.
			release(store, player)
			forget(player)
			saves[player] = nil
			writable[player] = nil
			visiting[player] = nil
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		task.spawn(join, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		local hadSave = saves[player] ~= nil or handed[player] == true
		if handed[player] then
			handed[player] = nil
		end
		release(store, player)
		-- Someone who left while their save loaded still needs their place for when it arrives.
		if hadSave then
			forget(player)
		end
		saves[player] = nil
		writable[player] = nil
		visiting[player] = nil
		-- The tracking still asks while the player leaves.
		task.defer(function()
			newcomers[player] = nil
		end)
	end)

	task.spawn(function()
		while true do
			task.wait(AUTOSAVE_EVERY)
			for player in table.clone(saves) do
				write(store, player, false)
			end
			for userId in table.clone(unstored) do
				writeLeft(store, userId)
			end
		end
	end)
	game:BindToClose(function()
		-- Save everyone at once, because the server only gets 30 seconds.
		local left = 0
		-- Also who left and isn't stored. Read before the releases below add the players who are still here.
		for userId in table.clone(unstored) do
			left += 1
			task.spawn(function()
				for try = 1, RELEASE_TRIES do
					if writeLeft(store, userId) or try == RELEASE_TRIES then
						break
					end
					task.wait(RELEASE_AGAIN_AFTER)
				end
				left -= 1
			end)
		end
		for player in table.clone(saves) do
			left += 1
			task.spawn(function()
				release(store, player)
				left -= 1
			end)
		end
		while left > 0 do
			task.wait()
		end
	end)
end

return PlayerData
