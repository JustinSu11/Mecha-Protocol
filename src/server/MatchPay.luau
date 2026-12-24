--!strict
-- Pays players for a match and counts it toward everything a match counts for. Someone whose mech is destroyed gets
-- it right away, because they may leave before the match ends. If their squad wins without them, the rest follows.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local BestStat = require(ReplicatedStorage.Shared.BestStat)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local FriendBonus = require(ReplicatedStorage.Shared.FriendBonus)
local Levels = require(ReplicatedStorage.Shared.Levels)
local Rewards = require(ReplicatedStorage.Shared.Rewards)
local ClanHall = require(script.Parent.ClanHall)
local Fights = require(script.Parent.Fights)
local FriendsHere = require(script.Parent.FriendsHere)
local Funnels = require(script.Parent.Funnels)
local PlayerData = require(script.Parent.PlayerData)
local RandomItemPolicy = require(script.Parent.RandomItemPolicy)
local Scavenging = require(script.Parent.Scavenging)
local ServerBoosts = require(script.Parent.ServerBoosts)
local Showcase = require(script.Parent.Showcase)

local MatchPay = {}

-- What each player got for the match so far, before boosts.
local paid: { [Player]: Rewards.Payout } = {}
-- Each player's best numbers from before this match, so a second pick in it compares with the same ones.
local bests: { [Player]: BestStat.Stats } = {}

-- Forgets what a player got for the last match.
local function forget(player: Player)
	for _, name in { "Scrap", "Overtime", "Friends", "XP", "Crates", "Feats", "Contracts", "MatchRewards", "Rank" } do
		player:SetAttribute(`Earned{name}`, nil)
	end
	player:SetAttribute("Won", nil)
	for _, name in { "", "Value", "Title", "Note" } do
		player:SetAttribute(`EarnedBest{name}`, nil)
	end
	player:SetAttribute("EarnedStats", nil)
end

local function rank(player: Player, mech: Model, build: BuildRules.Build?)
	local score = Fights.rankedScore(mech)
	-- Nothing of an admin's visit as a new player is kept, so it doesn't count on the boards either.
	if score <= 0 or not build or PlayerData.isVisiting(player) then
		return
	end
	task.spawn(function()
		local ok, problem = pcall(Showcase.record, player, score, build)
		if not ok then
			warn(`The leaderboard missed {player.UserId}'s score: {problem}`)
		end
		ok, problem = pcall(ClanHall.addScore, player, score)
		if not ok then
			warn(`The clan board missed {player.UserId}'s score: {problem}`)
		end
	end)
end

-- Publishes the one number the results show big. Call it again when the numbers have changed.
local function highlight(player: Player, mech: Model)
	local mine, others = Fights.stats(mech)
	local save = PlayerData.get(player)
	if not mine or not save then
		return
	end
	-- The small numbers beside it on the results, in this order.
	player:SetAttribute("EarnedStats", `{mine.kills} {mine.parts} {mine.damage} {mine.survived}`)
	bests[player] = bests[player] or BestStat.bests(save.feats)
	local pick = BestStat.pick(mine, others, bests[player])
	player:SetAttribute("EarnedBest", if pick then pick.id else nil)
	player:SetAttribute("EarnedBestValue", if pick then pick.value else nil)
	player:SetAttribute("EarnedBestTitle", if pick then pick.title else nil)
	player:SetAttribute("EarnedBestNote", if pick then pick.note else nil)
	PlayerData.recordBests(player, mine)
end

-- Gives a player a match's Scrap and XP, and returns the XP that counted for their account level. `xp` has the boosts
-- in it and `unboosted` doesn't. Every level gives a crate and an XP boost costs Robux, so where paid random items
-- aren't allowed, what the boost added only counts for the season.
local function earn(player: Player, scrap: number, xp: number, unboosted: number): number
	local counts = if RandomItemPolicy.allows(player) then xp else unboosted
	PlayerData.earn(player, scrap, counts, xp - counts)
	return counts
end

-- Pays for the whole match. `won` is nothing while the player's squad can still win. `build` is what they launched with,
-- and `held` the Scrap from the arena that they take home.
local function pay(player: Player, mech: Model, build: BuildRules.Build?, won: boolean?, held: number)
	local isWin = won == true
	local normal = Fights.payout(mech, isWin)
	paid[player] = normal
	-- Server boosts, Overtime and friends on the server add to the normal pay, never to the Scrap still held from the arena.
	local payout = ServerBoosts.apply(normal)
	local overtime = PlayerData.useOvertime(player, normal.scrap)
	local friends = FriendBonus.scrap(normal.scrap, FriendsHere.count(player))
	local scrap = payout.scrap + overtime + friends + held
	local save = PlayerData.get(player)
	local before = if save then save.xp else nil
	local boosted = if before then Levels.matchXp(before, payout.xp) else payout.xp
	local unboosted = if before then Levels.matchXp(before, normal.xp) else normal.xp
	local xp = earn(player, scrap, boosted, unboosted)
	player:SetAttribute("EarnedScrap", scrap)
	player:SetAttribute("EarnedOvertime", overtime)
	player:SetAttribute("EarnedFriends", friends)
	player:SetAttribute("EarnedXP", xp)
	highlight(player, mech)
	-- Only for the results card. The server already paid the win out.
	player:SetAttribute("Won", isWin)
	local feats = Fights.feats(mech, isWin)
	local achieved = if feats then PlayerData.recordFeats(player, feats) else {}
	player:SetAttribute("EarnedFeats", table.concat(achieved, " "))
	local contracts = if feats then PlayerData.recordContracts(player, feats) else {}
	player:SetAttribute("EarnedContracts", table.concat(contracts, " "))
	local rewards = if feats then PlayerData.recordMatchRewards(player, feats) else {}
	player:SetAttribute("EarnedMatchRewards", table.concat(rewards, " "))
	-- As with crates, only a match with damage dealt counts as a day played.
	player:SetAttribute("EarnedRank", if Fights.dealtDamage(mech) then PlayerData.countDay(player) else "")
	Funnels.finished(player, feats, scrap, build)
	if won ~= nil then
		Funnels.result(player, won, build)
	end
	local crates = PlayerData.finishFirstMatch(player)
	if Fights.dealtDamage(mech) then
		for _, id in PlayerData.finishFight(player) do
			table.insert(crates, id)
		end
	end
	player:SetAttribute("EarnedCrates", table.concat(crates, " "))
	rank(player, mech, build)
end

local function earned(player: Player, name: string): number
	local value = player:GetAttribute(name)
	return if type(value) == "number" then value else 0
end

local function add(player: Player, name: string, more: { string })
	local before = player:GetAttribute(name)
	local list = if type(before) == "string" and before ~= "" then string.split(before, " ") else {}
	table.move(more, 1, #more, #list + 1, list)
	player:SetAttribute(name, table.concat(list, " "))
end

-- Pays someone who is out what the end of the match adds: the win, and what their last shots still hit.
-- An Overtime fight that was used up counts for this part too.
local function payRest(player: Player, mech: Model, before: Rewards.Payout, won: boolean)
	local normal = Rewards.rest(Fights.payout(mech, won), before)
	if normal.scrap > 0 or normal.xp > 0 then
		local rest = ServerBoosts.apply(normal)
		local overtime = if earned(player, "EarnedOvertime") > 0 then normal.scrap else 0
		local friends = FriendBonus.scrap(normal.scrap, FriendsHere.count(player))
		local scrap = rest.scrap + overtime + friends
		local xp = earn(player, scrap, rest.xp, normal.xp)
		player:SetAttribute("EarnedScrap", earned(player, "EarnedScrap") + scrap)
		player:SetAttribute("EarnedFriends", earned(player, "EarnedFriends") + friends)
		player:SetAttribute("EarnedOvertime", earned(player, "EarnedOvertime") + overtime)
		player:SetAttribute("EarnedXP", earned(player, "EarnedXP") + xp)
	end
	if not won then
		return
	end
	player:SetAttribute("Won", true)
	local feats: Achievements.Match? = Fights.feats(mech, true)
	if feats then
		feats.isCounted = true
		add(player, "EarnedFeats", PlayerData.recordFeats(player, feats))
		add(player, "EarnedContracts", PlayerData.recordContracts(player, feats))
	end
end

-- Call when a player's mech is destroyed, or when they leave the game in the middle of a match. The Scrap they hold stays in
-- the arena. `isAlone` is whether nobody who is left can win it for them. Safe to call on every tick.
function MatchPay.out(player: Player, mech: Model, build: BuildRules.Build?, isAlone: boolean)
	if not paid[player] then
		pay(player, mech, build, if isAlone then false else nil, 0)
	end
end

-- Call once for every fighter who is still here when the match ends. `wasAlone` is what `isAlone` was.
function MatchPay.finish(player: Player, mech: Model, build: BuildRules.Build?, won: boolean, wasAlone: boolean)
	local before = paid[player]
	if not before then
		pay(player, mech, build, won, Scavenging.held(mech))
		return
	end
	-- They are out, but their last shots and everyone else's numbers went on.
	highlight(player, mech)
	payRest(player, mech, before, won)
	if not wasAlone then
		Funnels.result(player, won, build)
	end
end

-- Forgets the last match.
function MatchPay.clear()
	table.clear(paid)
	table.clear(bests)
end

-- Call when a new match starts, with everyone on the server. Those who sit it out would see the last match's card at
-- its end otherwise.
function MatchPay.begin(players: { Player })
	MatchPay.clear()
	for _, player in players do
		forget(player)
	end
end

return MatchPay
