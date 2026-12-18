--!strict
-- Turns the match state the server publishes into the words on the HUD.
local Achievements = require("./Achievements")
local Crates = require("./Crates")
local Levels = require("./Levels")

local HudText = {}

-- What a player's own mech has done in the fight they are in. `powerLeft` goes from 0 to 1.
-- `shield` is the damage its shield can still take.
export type Fighter = {
	score: number,
	dealt: number,
	powerLeft: number,
	shield: number,
	scrap: number,
	repairing: boolean,
}
-- `crates` holds the IDs of new crates, and `feats` those of new achievements.
export type Earned = { scrap: number, xp: number, crates: { string }, feats: { string } }
export type State = {
	phase: string,
	timeLeft: number,
	ready: number,
	needed: number,
	alive: number,
	isReady: boolean,
	-- The highest Power allowed here, if the player's mech is above it. 0 otherwise.
	powerLimit: number,
	-- The names of the player's squadmates. Empty if they have none.
	mates: string,
	-- Empty when nobody won.
	winner: string,
	fighter: Fighter?,
	-- The damage their shield can still take in a practice arena. 0 without one, and outside of those.
	practiceShield: number,
	-- What the player took home from the match that just ended, if they were in it.
	earned: Earned?,
	-- The Scrap they have saved up.
	bank: number,
	-- All the XP they ever earned.
	xp: number,
	-- A weekly leaderboard reward they just got. Empty without one.
	news: string,
}

local function clock(seconds: number): string
	return string.format("%d:%02d", seconds // 60, seconds % 60)
end

-- The player's level and what the next one gives.
local function progress(xp: number): string
	local level = Levels.at(xp)
	if level == Levels.HIGHEST then
		return `Level {level}`
	end
	local start, goal = Levels.xpFor(level), Levels.xpFor(level + 1)
	return `Level {level}, {xp - start} of {goal - start} XP\nNext: {Levels.describe(level + 1)}`
end

-- The rewards of every level reached with the latest XP.
local function unlocked(xp: number, earned: number): string
	local text = ""
	for level = Levels.at(xp - earned) + 1, Levels.at(xp) do
		text ..= `\nLevel {level}! You got {Levels.describe(level)}`
	end
	return text
end

local function limitLine(state: State): string
	return `Above the {state.powerLimit} Power limit`
end

local function describe(state: State): string
	local time = clock(state.timeLeft)
	local squads = `{state.ready} ready, {state.needed} needed\n`
		.. (if state.isReady then "Your squad is ready" else "Your squad is not ready")
	if state.powerLimit > 0 then
		squads ..= `\n{limitLine(state)}`
	end
	if state.mates ~= "" then
		squads ..= `\nSquad: you, {state.mates}`
	end
	if state.news ~= "" then
		squads ..= `\n{state.news}`
	end
	if state.phase == "Break" then
		return `Next match in {time}\n{squads}\nYour Scrap: {state.bank}\n{progress(state.xp)}`
	elseif state.phase == "Waiting" then
		return `Waiting for more squads\n{squads}`
	elseif state.phase == "Countdown" then
		return `Launching in {time}\n{squads}`
	elseif state.phase == "Launch" then
		return `Reaching the arena in {time}`
	elseif state.phase == "Fight" then
		local text = `Time left {time}\n{state.alive} {if state.alive == 1 then "squad" else "squads"} alive`
		local fighter = state.fighter
		if fighter then
			-- Rounded up, so it never shows the limit while the mech still works.
			local power = math.ceil(fighter.powerLeft * 100 - 1e-6)
			text ..= `\nScore {fighter.score}, damage {fighter.dealt}\nPower {power}%, explodes at 25%`
			if fighter.shield > 0 then
				text ..= `\nShield {fighter.shield}`
			end
			text ..= `\nScrap {fighter.scrap}{if fighter.repairing then ", repairing" else ""}`
		end
		return text
	elseif state.phase == "End" then
		local result = if state.winner == "" then "Nobody won" else `{state.winner} wins`
		local earned = state.earned
		if not earned then
			return `Match over\n{result}`
		end
		local text = `Match over\n{result}\nYou earned {earned.scrap} Scrap and {earned.xp} XP`
		for _, id in earned.crates do
			text ..= `\nNew crate: {Crates.list[id].name}`
		end
		for _, id in earned.feats do
			local item = Achievements.get(id)
			if item then
				text ..= `\n{item.name}! You got {Achievements.describe(item)}`
			end
		end
		return text .. unlocked(state.xp, earned.xp)
	end
	return ""
end

function HudText.format(state: State): string
	local text = describe(state)
	return if state.practiceShield > 0 then `{text}\nShield {state.practiceShield}` else text
end

-- What is happening and how long is left, for when there is little room.
function HudText.firstLine(text: string): string
	return string.split(text, "\n")[1]
end

local function count(amount: number, one: string, many: string): string
	return `{amount} {if amount == 1 then one else many}`
end

-- The match results in four lines. The crates, achievements and levels are only counted.
local function shortResults(state: State): string
	local shield = if state.practiceShield > 0 then `, shield {state.practiceShield}` else ""
	local text = `Match over{shield}\n{if state.winner == "" then "Nobody won" else `{state.winner} wins`}`
	local earned = state.earned
	if not earned then
		return text
	end
	text ..= `\nYou earned {earned.scrap} Scrap and {earned.xp} XP`
	local extras: { string } = {}
	if #earned.crates > 0 then
		table.insert(extras, count(#earned.crates, "crate", "crates"))
	end
	if #earned.feats > 0 then
		table.insert(extras, count(#earned.feats, "achievement", "achievements"))
	end
	local levels = Levels.at(state.xp) - Levels.at(state.xp - earned.xp)
	if levels > 0 then
		table.insert(extras, count(levels, "level", "levels"))
	end
	return if #extras > 0 then `{text}\nNew: {table.concat(extras, ", ")}` else text
end

-- The winners of a squad match take too much room on a phone, so this only names the first.
function HudText.shortWinner(winner: string): string
	local names = string.split(winner, " + ")
	return if #names > 1 then `{names[1]}'s squad` else winner
end

-- The first line, the Power limit and a weekly reward if they would show now, and the practice shield. Match results get four lines.
-- For small screens.
function HudText.compact(state: State): string
	if state.phase == "End" then
		return shortResults(state)
	end
	local full = describe(state)
	local text = HudText.firstLine(full)
	if state.powerLimit > 0 and string.find(full, limitLine(state), 1, true) then
		text ..= `\n{limitLine(state)}`
	end
	if state.news ~= "" and string.find(full, state.news, 1, true) then
		text ..= `\n{state.news}`
	end
	return if state.practiceShield > 0 then `{text}\nShield {state.practiceShield}` else text
end

return HudText
