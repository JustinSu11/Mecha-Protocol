--!strict
-- Account levels: how much XP each one takes and what it gives. Levels never end, and every one gives a crate. Justin
-- decided that on 2026-12-24, after how Overwatch does it. Players can see every reward ahead of time.
local Crates = require("./Crates")
local Parts = require("./Parts")
local Titles = require("./Titles")

local Levels = {}

-- The part of a save that levels change. `level` is the last level whose reward was given.
export type Progress = {
	xp: number,
	level: number,
	owned: { [string]: number },
	crates: { [string]: number },
	extras: { [string]: number },
}

-- Starting values. A decent fight pays about 200 XP. `Levels.matchXp` makes sure the first one is always enough.
local FIRST_COST = 200
-- How much more each level takes than the one before.
local COST_STEP = 50
-- From this level on every level takes the same, so the next one is never out of reach.
local STEADY_FROM = 41
-- Level 2 also gives this gun, so a new player's first match changes how they fight. Justin chose that on 2026-12-23.
Levels.FIRST_GUN = "JunkMachineGun"
local STEADY_COST = FIRST_COST + COST_STEP * (STEADY_FROM - 2)

-- All the XP it takes to reach a level from nothing.
function Levels.xpFor(level: number): number
	local climbed = math.min(level, STEADY_FROM) - 1
	local growing = FIRST_COST * climbed + COST_STEP * climbed * (climbed - 1) / 2
	return growing + STEADY_COST * math.max(level - STEADY_FROM, 0)
end

-- The XP a match really gives someone who has `held` so far. A first match always reaches level 2, however it went.
function Levels.matchXp(held: number, earned: number): number
	return math.max(earned, FIRST_COST - held)
end

function Levels.at(xp: number): number
	local steady = Levels.xpFor(STEADY_FROM)
	-- Worked out, because a player can be thousands of levels up.
	if xp >= steady then
		return STEADY_FROM + (xp - steady) // STEADY_COST
	end
	local level = 1
	while xp >= Levels.xpFor(level + 1) do
		level += 1
	end
	return level
end

-- The crate a level gives.
function Levels.crate(level: number): string
	if level % 50 == 0 then
		return "Doomsday"
	end
	return if level <= 10 then "Rustbox" elseif level <= 20 then "Lockbox" else "Warden"
end

-- What a level gives besides its crate, such as "title Salvager and a new border". Only level 2 and every tenth level do.
function Levels.extra(level: number): string?
	if level == 2 then
		return `a {Parts.list[Levels.FIRST_GUN].name}`
	end
	if level < 10 or level % 10 ~= 0 then
		return nil
	end
	local title = Titles.forLevel(level)
	-- After the last title, the border gets a star instead. See Borders.
	return if title then `title {title.name} and a new border` else "a new border star"
end

-- Gives every reward the player has reached and not had yet. Safe to run any number of times.
function Levels.claim(progress: Progress)
	local reached = Levels.at(progress.xp)
	while progress.level < reached do
		progress.level += 1
		local crate = Levels.crate(progress.level)
		progress.crates[crate] = (progress.crates[crate] or 0) + 1
		if progress.level == 2 then
			local gun = Levels.FIRST_GUN
			progress.owned[gun] = (progress.owned[gun] or 0) + 1
		end
	end
	-- By the level they have, not the ones just paid, so players who passed a title before it existed get it too.
	for _, title in Titles.list do
		if title.level and title.level <= progress.level then
			progress.extras[Titles.key(title.id)] = 1
		end
	end
end

-- A level's reward in words, such as "Lockbox, title Salvager and a new border". Nothing for level 1.
function Levels.describe(level: number): string
	if level < 2 then
		return ""
	end
	local name = Crates.list[Levels.crate(level)].name
	local extra = Levels.extra(level)
	return if extra then `{name}, {extra}` else name
end

return Levels
