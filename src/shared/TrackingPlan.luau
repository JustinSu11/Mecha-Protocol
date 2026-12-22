--!strict
-- Everything the game reports to Roblox's analytics: its funnels and their steps, the currencies, the kinds of
-- transaction, the custom events and the screens a client may report. The design doc lists the same under "Tracking".
-- Only the server sends anything. Clients can read this, which is fine, because it holds no secrets.
local TrackingPlan = {}

-- A funnel that a player goes through once (`recurring` false), or again each time, such as once per match.
export type Funnel = { recurring: boolean, steps: { string } }

-- Roblox's limits for one experience.
TrackingPlan.MAX_FUNNELS = 10
TrackingPlan.MAX_STEPS = 100
TrackingPlan.MAX_CUSTOM_EVENTS = 100
TrackingPlan.MAX_CURRENCIES = 5
TrackingPlan.MAX_TRANSACTION_TYPES = 20

-- Roblox has one onboarding funnel of its own, which this is. The others are named.
TrackingPlan.ONBOARDING = "Onboarding"

TrackingPlan.funnels = {
	Onboarding = {
		recurring = false,
		steps = {
			"Joined",
			"In mech",
			"Reached practice arena",
			"Hit the target",
			"Destroyed the target",
			"Repaired",
			"Opened the Rustbox",
			"Ready in an airlock",
			"First match launched",
			"First match finished",
			"Reached level 2",
		},
	},
	Match = {
		recurring = true,
		steps = { "In an airlock", "Launched", "Finished", "Dealt damage", "Destroyed a mech" },
	},
	Shop = {
		recurring = true,
		steps = { "Opened the shop", "Asked to buy", "Bought" },
	},
	RobuxPurchase = {
		recurring = true,
		steps = { "Purchase window opened", "Paid" },
	},
	Builder = {
		recurring = true,
		steps = { "Opened the builder", "Saved a build", "Took it into a match" },
	},
	Daily = {
		recurring = true,
		steps = { "Played today", "First match today", "First contract done", "All contracts done" },
	},
	Social = {
		recurring = true,
		steps = { "Opened invite", "Friend joined", "Played a match together" },
	},
	Season = {
		recurring = true,
		steps = { "Earned season XP", "Season level 5", "Season level 20", "Last season level" },
	},
} :: { [string]: Funnel }

TrackingPlan.currencies = { "Scrap", "Crates", "Parts" }

-- Roblox's own kinds, which its economy page knows. `Gift` and `Fusing` are this game's.
TrackingPlan.transactionTypes = {
	"IAP",
	"TimedReward",
	"Onboarding",
	"Shop",
	"Gameplay",
	"ContextualPurchase",
	"Gift",
	"Fusing",
}

-- Custom events. Each one says what its value counts, or that it is only counted.
TrackingPlan.events = {
	SessionEnd = "seconds in the game, with new, returning or unknown, how long, and the last place they went",
	NewcomerStep = "counted, with the step of the onboarding funnel a new player really did",
	PlayedWithFriend = "counted for each match a player starts with a friend they came for or who came for them",
	SkippedFirstFight = "counted, with the step they skipped at",
	SecondsToFirstMatch = "seconds from joining to the first launch",
	LeftMidMatch = "counted, with the match phase",
	MatchDamage = "damage dealt in a finished match",
	MatchKills = "mechs destroyed in a finished match",
	MatchScrap = "Scrap paid for a finished match",
	MatchResult = "counted, with Won or Lost",
	MatchRewardsDone = "counted when a player earns the last of the day's match rewards",
	FriendJoined = "counted for the player a friend came for, with Invite or Followed",
	Died = "counted",
	ScreenOpened = "counted, with the screen",
	CratesOpened = "crates opened at once, with the crate",
	PartsFused = "counted, with the grade made",
	GiftSent = "counted, with what was given",
	RobuxSpent = "Robux paid, with what was bought",
} :: { [string]: string }

-- The screens a client may say it opened. Anything else from a client is ignored.
TrackingPlan.screens = {
	"Shop",
	"Crates",
	"Black Market",
	"Featured",
	"Extras",
	"Season",
	"Inventory",
	"Achievements",
	"Daily",
	"Travel",
	"Invite",
	"Emotes",
	"ChangeEmotes",
	"Clan",
	"Stats",
	"PlayerMenu",
	"Titles",
	"Builder",
	"Tablet",
}

-- Where a player goes, as one path through the game. Roblox draws it as a flow chart of who went where next.
TrackingPlan.JOURNEY = "Session"

-- What each of the three custom fields holds, the same for every event, so charts can be split by them.
TrackingPlan.fields = { "Account level", "Squad size", "Detail" }

-- The number of a funnel's step, or nothing if the funnel doesn't have it.
function TrackingPlan.stepOf(funnel: string, step: string): number?
	local found = TrackingPlan.funnels[funnel]
	return if found then table.find(found.steps, step) else nil
end

-- The account levels grouped where bots thin out (see "Bots" in the design doc), so a chart has a few columns.
function TrackingPlan.levelBand(level: number): string
	if level < 5 then
		return "Level 1-4"
	elseif level < 10 then
		return "Level 5-9"
	elseif level < 15 then
		return "Level 10-14"
	elseif level < 25 then
		return "Level 15-24"
	end
	return "Level 25+"
end

-- The screens where something can be bought. Each visit to one starts the Shop funnel.
local SHOP_SCREENS = { "Shop", "Crates", "Black Market", "Featured", "Extras", "Season" }

function TrackingPlan.isShopScreen(name: string): boolean
	return table.find(SHOP_SCREENS, name) ~= nil
end

-- How long a visit was. The first two are Roblox's own groups for its first play bounce rate, so ours can explain it.
function TrackingPlan.stay(seconds: number): string
	if seconds <= 60 then
		return "0-60 s"
	elseif seconds <= 180 then
		return "61-180 s"
	elseif seconds <= 600 then
		return "3-10 min"
	elseif seconds <= 1800 then
		return "10-30 min"
	elseif seconds <= 3600 then
		return "30-60 min"
	end
	-- Roblox counts at most an hour a day for each player.
	return "Over 60 min"
end

-- Whether a name may go to Roblox. It refuses commas, quotes and line breaks in names.
function TrackingPlan.isSafeName(name: string): boolean
	return #name > 0 and #name <= 50 and not string.find(name, "[,\"'\n]") and string.sub(name, 1, 2) ~= "__"
end

return TrackingPlan
