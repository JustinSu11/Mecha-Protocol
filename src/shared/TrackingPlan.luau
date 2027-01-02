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
		steps = { "Opened the shop", "Looked at an item", "Asked to buy", "Bought" },
	},
	-- The same again for one kind of item, because Roblox only splits a funnel by what its first step carried.
	ShopItem = {
		recurring = true,
		steps = { "Looked at it", "Pressed buy", "Bought it" },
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
	SessionEnd = "seconds in the game, with new, returning or unknown, and how long",
	LeftFrom = "counted at the end of a visit, with the last place they went and whether it was a bounce",
	NewcomerStep = "counted, with the step of the onboarding funnel a new player really did",
	PlayedWithFriend = "counted for each match a player starts with a friend they came for or who came for them",
	SkippedFirstFight = "counted, with the step they skipped at",
	SecondsToFirstMatch = "seconds from joining to the first launch",
	LeftMidMatch = "counted, with the match phase",
	MatchDamage = "damage dealt in a finished match, with the weapon that has the most Power on the mech and its tiers",
	WeaponOutlived = "percent of the other mechs that fell before this one, with the same weapon and tiers",
	PowerOutlived = "percent of the other mechs that fell before this one, with the mech's Power group",
	MatchKills = "mechs destroyed in a finished match",
	MatchScrap = "Scrap paid for a finished match",
	MatchResult = "counted, with Won or Lost and the movement part that has the most Power on the mech",
	MatchWait = "seconds from being ready in an airlock to the launch",
	MatchPlayers = "real players in the match a player launches with",
	SecondsInMatch = "seconds from the launch until the mech is destroyed or the match ends, with its Power group",
	AfterDeath = "counted once a match, with Watch, Practice or Hangar",
	TimeReward = "counted, with the minutes played today that earned it",
	FirstStep = "counted, with the starter job a player finished",
	BuildRefused = "counted once a match for each problem, with what was wrong with the build",
	ClanStep = "counted, with Founded, Invited, Joined or Left",
	SquadStep = "counted once a match, with Sign up, Invited or Teamed up",
	InputUsed = "counted once a visit for each input, with Touch, KeyboardAndMouse or Gamepad",
	CrateRules = "counted once a visit, with whether the player's country allows paid crates",
	MatchRewardsDone = "counted when a player earns the last of the day's match rewards",
	FriendJoined = "counted for the player a friend came for, with Invite or Followed",
	Died = "counted",
	ScreenOpened = "counted, with the screen",
	CratesOpened = "crates opened at once, with the crate",
	PartsFused = "counted, with the grade made",
	GiftSent = "counted, with what was given",
	RobuxSpent = "Robux paid, with what was bought",
	ShopFrom = "counted for each shop visit, with what opened it",
	ShopEnd = "counted at the end of a shop visit, with how far it got and on which tab",
	ServerMove = "counted, with Sent, Arrived or Failed and whether to a match or a hangar server",
	SecondsToArena = "seconds from leaving for a match's server until the lift is up in the arena",
} :: { [string]: string }

-- The most different details each event or funnel can send. Those that aren't here send none. Roblox puts everything after 8,000
-- different combinations of the three fields into "Other", so tests/tracking.luau adds these up.
TrackingPlan.mostDetails = {
	SessionEnd = 18,
	LeftFrom = 87,
	NewcomerStep = 11,
	SkippedFirstFight = 6,
	LeftMidMatch = 6,
	MatchDamage = 36,
	WeaponOutlived = 36,
	PowerOutlived = 4,
	SecondsInMatch = 4,
	MatchResult = 24,
	AfterDeath = 3,
	TimeReward = 6,
	FirstStep = 6,
	BuildRefused = 10,
	ClanStep = 4,
	SquadStep = 3,
	InputUsed = 3,
	CrateRules = 3,
	FriendJoined = 2,
	ScreenOpened = 23,
	CratesOpened = 10,
	PartsFused = 12,
	GiftSent = 14,
	RobuxSpent = 14,
	Shop = 6,
	ShopItem = 66,
	RobuxPurchase = 14,
	ShopFrom = 8,
	ShopEnd = 42,
	ServerMove = 6,
} :: { [string]: number }

-- What a client may say opened the shop. "Other" is for an opening that says nothing.
TrackingPlan.shopSources = {
	"Shop button",
	"Saved part card",
	"Starter card",
	"Level card",
	"Mech list",
	"Builder",
	"Try it",
	"Other",
}

-- How far a shop visit got, from the least to the most.
TrackingPlan.shopStages =
	{ "Tab only", "Looked", "Too little Scrap", "Refused", "Pressed buy", "Window closed", "Bought" }

-- What a client may say it is played with. These are Roblox's names.
TrackingPlan.inputs = { "Touch", "KeyboardAndMouse", "Gamepad" }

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
	"Borders",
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
	"Settings",
	"Outfit",
	"Feedback",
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

-- A weapon and its tier, in groups of four tiers. Every tier by itself would be too many details for Roblox's charts.
function TrackingPlan.weaponTiers(weapon: string, tier: number): string
	local first = (tier - 1) // 4 * 4 + 1
	return `{weapon} tier {first}-{first + 3}`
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

-- The same, only as fine as Roblox's bounce rate, for events that have more to say than how long.
function TrackingPlan.bounce(seconds: number): string
	return if seconds <= 180 then TrackingPlan.stay(seconds) else "Stayed"
end

-- What to look for in the problems that BuildRules, MechLayout and ColorLocks name, and what the chart calls them.
local PROBLEMS = {
	{ "you own", "Missing parts" },
	{ "attached to anything", "Loose parts" },
	{ "held by anything", "Loose parts" },
	{ "needs a movement part", "No movement part" },
	{ "needs a weapon", "No weapon" },
	{ "reaches the ground", "No contact with the ground" },
	{ "one ability part", "Two abilities" },
	{ "Too many parts", "Too many parts" },
	{ "Too big", "Too big" },
	{ "You don't have the", "Locked color or finish" },
}

-- The kind of problem a build has, without the names and numbers that would make every chart endless.
function TrackingPlan.buildProblem(problem: string): string
	for _, kind in PROBLEMS do
		if string.find(problem, kind[1], 1, true) then
			return kind[2]
		end
	end
	return "Something else"
end

-- Whether a name may go to Roblox. It refuses commas, quotes and line breaks in names.
function TrackingPlan.isSafeName(name: string): boolean
	return #name > 0 and #name <= 50 and not string.find(name, "[,\"'\n]") and string.sub(name, 1, 2) ~= "__"
end

return TrackingPlan
