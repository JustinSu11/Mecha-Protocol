--!strict
-- The season pass: how far a player is in the running season, and what each level of its two tracks gives.
local Season = {}

-- `number` is the season this progress belongs to, and 0 before the first one. `skips` counts bought levels, and
-- `passes` the premium passes the player holds, one for each season. `free` and `premium` are the last levels whose
-- rewards were given on each track.
export type State = { number: number, xp: number, skips: number, passes: number, free: number, premium: number }
-- `extra` is something for looks, as Products.key names it.
export type Reward = { scrap: number?, part: string?, count: number?, extra: string? }
-- `isReady` turns true once everything on the premium track exists. Nobody can buy the pass before that.
export type Theme = { name: string, isReady: boolean, premium: { [number]: Reward } }
-- The part of a save that a season changes.
export type Progress = {
	season: State,
	scrap: number,
	owned: { [string]: number },
	extras: { [string]: number },
}

Season.DAYS = 56
Season.LEVELS = 50
-- Three decent fights a level, so a player gets to the end with about 150 of them.
Season.XP_PER_LEVEL = 600
-- Everyone starts a season with this many levels done, because people finish a card more often when it is already started.
Season.HEAD_START = 2
-- The first day of season 1, in days since 1970 UTC. Without it, no season runs. Never change it once one did.
Season.START = nil :: number?

local FREE_SCRAP = 400
-- What the premium track gives on levels without anything made for the season. Twice the free track since the prices
-- doubled, so what a player pays for still buys as much.
local PREMIUM_SCRAP = 800
-- Every fifth level of the free track gives parts, and every other level gives Scrap.
local freeParts: { [number]: Reward } = {
	[5] = { part = "RiotRamPlate", count = 2 },
	[10] = { part = "MilitaryLeg", count = 2 },
	[15] = { part = "RiotMachineGun", count = 1 },
	[20] = { part = "MilitaryRailgun", count = 1 },
	[25] = { part = "RiotThruster", count = 2 },
	[30] = { part = "MilitaryShield", count = 1 },
	[35] = { part = "RiotBlade", count = 2 },
	[40] = { part = "MilitaryMissile", count = 1 },
	[45] = { part = "RiotRamPlate", count = 2 },
	[50] = { part = "SiegeCannon", count = 1 },
}

-- Titles the free track gives on top of its Scrap, on levels that don't give parts. The premium track has its own.
-- Justin decided on 2026-12-21 that both tracks give titles and that they differ. Which levels is Claude's choice.
local freeTitles: { [number]: string } =
	{ [8] = "TitleYardHand", [24] = "TitleCraneJockey", [48] = "TitleMechyardRegular" }

-- One theme for each season, in order. A season without one only has the free track. `premium` holds what was made for
-- the season, and the other levels give Scrap.
local themes: { Theme } = {
	{
		name = "Welcome to the Mechyard",
		isReady = false,
		premium = {
			[1] = { extra = "PaletteFreshWeld" },
			[5] = { extra = "TitleHotWelder" },
			[15] = { extra = "PaletteChromeWorks" },
			[20] = { extra = "TitleChromePolisher" },
			[25] = { extra = "PaletteBluedSteel" },
			[30] = { extra = "PaletteForemansGold" },
			[40] = { extra = "PaletteNightShift" },
			[45] = { extra = "TitleForeman" },
			[50] = { extra = "TitleYardBoss" },
		},
	},
}

Season.themes = themes

function Season.fresh(): State
	return { number = 0, xp = 0, skips = 0, passes = 0, free = 0, premium = 0 }
end

-- The season that runs on `day`, counted in days since 1970 UTC. Nothing before the first one.
function Season.on(day: number): number?
	local start = Season.START
	return if start and day >= start then (day - start) // Season.DAYS + 1 else nil
end

-- How many seconds the season that runs at `now` has left. `now` is in seconds, as given by os.time.
function Season.secondsLeft(now: number): number?
	local start, number = Season.START, Season.on(now // 86400)
	return if start and number then (start + number * Season.DAYS) * 86400 - now else nil
end

function Season.freeReward(level: number): Reward
	return freeParts[level] or { scrap = FREE_SCRAP, extra = freeTitles[level] }
end

-- Nothing for a season without a theme, which has no premium track.
function Season.premiumReward(number: number, level: number): Reward?
	local theme = themes[number]
	return if theme then theme.premium[level] or { scrap = PREMIUM_SCRAP } else nil
end

function Season.level(state: State): number
	return math.min(Season.LEVELS, state.xp // Season.XP_PER_LEVEL + state.skips)
end

-- How far into their current level the player is, in XP, out of XP_PER_LEVEL. Full at the last level.
function Season.intoLevel(state: State): number
	if Season.level(state) >= Season.LEVELS then
		return Season.XP_PER_LEVEL
	end
	return state.xp % Season.XP_PER_LEVEL
end

-- Starts the season of `day` if the player was last here in another one. Bought levels that didn't fit and passes that
-- weren't used carry over, because the player paid for them.
function Season.refresh(state: State, day: number)
	local number = Season.on(day)
	if not number or number == state.number then
		return
	end
	if state.number > 0 then
		state.skips = math.max(0, state.xp // Season.XP_PER_LEVEL + state.skips - Season.LEVELS)
		state.passes = math.max(0, state.passes - 1)
	end
	state.number, state.xp = number, Season.HEAD_START * Season.XP_PER_LEVEL
	state.free, state.premium = 0, 0
end

local function give(save: Progress, reward: Reward)
	save.scrap += reward.scrap or 0
	if reward.part then
		save.owned[reward.part] = (save.owned[reward.part] or 0) + (reward.count or 1)
	end
	if reward.extra then
		save.extras[reward.extra] = 1
	end
end

-- Gives every reward the player has reached and not had yet. Safe to run any number of times.
function Season.claim(save: Progress)
	local state = save.season
	local level = Season.level(state)
	while state.number > 0 and state.free < level do
		state.free += 1
		give(save, Season.freeReward(state.free))
	end
	while themes[state.number] and state.passes > 0 and state.premium < level do
		state.premium += 1
		local reward = Season.premiumReward(state.number, state.premium)
		if reward then
			give(save, reward)
		end
	end
end

-- Adds the XP of a match. It stops counting at the last level, so it never pushes bought levels into the next season.
function Season.earn(save: Progress, xp: number, day: number)
	local state = save.season
	Season.refresh(state, day)
	if not Season.on(day) then
		return
	end
	local most = math.max(state.xp, (Season.LEVELS - state.skips) * Season.XP_PER_LEVEL)
	state.xp = math.min(state.xp + xp, most)
	Season.claim(save)
end

-- Whether the pass and level skips are for sale on `day`.
function Season.isSold(day: number): boolean
	local number = Season.on(day)
	local theme = number and themes[number]
	return theme ~= nil and theme.isReady
end

return Season
