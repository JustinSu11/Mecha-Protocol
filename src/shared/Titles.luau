--!strict
-- Titles: words a player wears over their pilot's head. Justin decided on 2026-12-21 that the tag over a pilot is a
-- title earned as a cosmetic, and that the free and premium season tracks give different ones. See "Titles" in
-- docs/DESIGN.md. A player owns a title when their save's extras hold its key, and wears one at a time.
local PilotRanks = require("./PilotRanks")
local Season = require("./Season")
local WeeklyRewards = require("./WeeklyRewards")

local Titles = {}

-- `number` is stored in the save to say which title is worn, so it never changes once a title exists. `weekly` titles
-- aren't kept: a player holds one only while the leaderboard says so. `level` is the account level that gives one.
export type Title = { id: string, name: string, number: number, weekly: boolean?, level: number? }

local list: { Title } = {
	{ id = "TopOfTheHeap", name = "Top of the Heap", number = 1, weekly = true },
	-- Pilot ranks, for days played. They stand between the season's titles by how long they take, because the last title
	-- a player has is the one shown by default. The names are Claude's choice.
	-- Every tenth account level gives one too (Justin, 2026-12-24). Each stands before the first pilot rank that takes
	-- more days than its level does with 90 minutes of play a day. The names are Claude's choice.
	{ id = "JunkyardDog", name = "Junkyard Dog", number = 16, level = 10 },
	{ id = "FreshClone", name = "Fresh Clone", number = 9 },
	{ id = "Salvager", name = "Salvager", number = 17, level = 20 },
	{ id = "Deckhand", name = "Deckhand", number = 10 },
	-- Season 1, "Welcome to the Mechyard". The names are Claude's choice, after the season's theme.
	{ id = "YardHand", name = "Yard Hand", number = 2 },
	{ id = "StreetBrawler", name = "Street Brawler", number = 18, level = 30 },
	{ id = "RigPilot", name = "Rig Pilot", number = 11 },
	{ id = "CraneJockey", name = "Crane Jockey", number = 3 },
	{ id = "MechyardRegular", name = "Mechyard Regular", number = 4 },
	{ id = "RiotStarter", name = "Riot Starter", number = 19, level = 40 },
	{ id = "DrillSergeant", name = "Drill Sergeant", number = 20, level = 50 },
	{ id = "Veteran", name = "Veteran", number = 12 },
	{ id = "HotWelder", name = "Hot Welder", number = 5 },
	{ id = "ChromePolisher", name = "Chrome Polisher", number = 6 },
	{ id = "SiegeBreaker", name = "Siege Breaker", number = 21, level = 60 },
	{ id = "Warlord", name = "Warlord", number = 22, level = 70 },
	{ id = "ColossusRider", name = "Colossus Rider", number = 23, level = 80 },
	{ id = "CataclysmSurvivor", name = "Meltdown Survivor", number = 24, level = 90 },
	{ id = "ExtinctionProof", name = "Extinction Proof", number = 25, level = 100 },
	{ id = "OldHand", name = "Old Hand", number = 13 },
	{ id = "Foreman", name = "Foreman", number = 7 },
	{ id = "YardBoss", name = "Yard Master", number = 8 },
	{ id = "ScrapGod", name = "Scrap God", number = 26, level = 110 },
	{ id = "TheForbidden", name = "Walking Calamity", number = 27, level = 120 },
	{ id = "IronPilot", name = "Iron Pilot", number = 14 },
	{ id = "LivingLegend", name = "Living Legend", number = 15 },
}

Titles.list = list
-- The extras entry that holds the number of the worn title. 0 or missing wears the best one the player has.
Titles.WORN = "TitleWorn"

local byId: { [string]: Title } = {}
local byNumber: { [number]: Title } = {}
for _, title in list do
	byId[title.id] = title
	byNumber[title.number] = title
end
Titles.byId = byId

-- The title an account level gives, if it gives one.
function Titles.forLevel(level: number): Title?
	for _, title in list do
		if title.level == level then
			return title
		end
	end
	return nil
end

-- What a save calls a title the player owns, as Products.key and season rewards do.
function Titles.key(id: string): string
	return `Title{id}`
end

-- Whether the player may wear a title. `hasWeekly` is whether they hold the leaderboard's title this week.
function Titles.owns(extras: { [string]: number }, id: string, hasWeekly: boolean): boolean
	local title = byId[id]
	if not title then
		return false
	end
	return if title.weekly then hasWeekly else extras[Titles.key(id)] ~= nil
end

-- How a player earns a title, such as "Season 1 premium, level 50". `daysPlayed` shows how far they are to a pilot rank.
function Titles.source(id: string, daysPlayed: number?): string
	local title = byId[id]
	local rank = PilotRanks.of(id)
	if rank then
		local soFar = if daysPlayed and daysPlayed < rank.days then ` ({daysPlayed} so far)` else ""
		return `Play on {rank.days} days{soFar}`
	end
	if title and title.level then
		return `Reach level {title.level}`
	end
	if title and title.weekly then
		return `Weekly top {WeeklyRewards.TITLE_PLACES}`
	end
	local key = Titles.key(id)
	for level = 1, Season.LEVELS do
		if Season.freeReward(level).extra == key then
			return `Free season track, level {level}`
		end
	end
	for number, theme in Season.themes do
		for level, reward in theme.premium do
			if reward.extra == key then
				return `Season {number} premium, level {level}`
			end
		end
	end
	return ""
end

-- Every title for the menu: the ones the player has first, and the rarest first in both groups.
function Titles.sorted(extras: { [string]: number }, hasWeekly: boolean): { Title }
	local sorted: { Title } = {}
	for _, wanted in { true, false } do
		for at = #list, 1, -1 do
			if Titles.owns(extras, list[at].id, hasWeekly) == wanted then
				table.insert(sorted, list[at])
			end
		end
	end
	return sorted
end

-- Every title the player may wear, in the list's order.
function Titles.owned(extras: { [string]: number }, hasWeekly: boolean): { Title }
	local owned: { Title } = {}
	for _, title in list do
		if Titles.owns(extras, title.id, hasWeekly) then
			table.insert(owned, title)
		end
	end
	return owned
end

-- The title shown over the player's head. The one they picked, if they still have it. Otherwise the weekly title
-- while they hold it, then the last one in the list they have, which is the rarest.
function Titles.shown(extras: { [string]: number }, hasWeekly: boolean): Title?
	local picked = byNumber[extras[Titles.WORN] or 0]
	if picked and Titles.owns(extras, picked.id, hasWeekly) then
		return picked
	end
	local owned = Titles.owned(extras, hasWeekly)
	if hasWeekly then
		return byId.TopOfTheHeap
	end
	return owned[#owned]
end

-- Picks a title to wear, or goes back to the one `shown` picks with `id` "". Returns false if the player doesn't have it.
function Titles.wear(extras: { [string]: number }, id: string, hasWeekly: boolean): boolean
	if id == "" then
		extras[Titles.WORN] = nil
		return true
	end
	if not Titles.owns(extras, id, hasWeekly) then
		return false
	end
	extras[Titles.WORN] = byId[id].number
	return true
end

return Titles
