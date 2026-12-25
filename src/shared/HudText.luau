--!strict
-- Turns the match state the server publishes into the words on the HUD.
local Achievements = require("./Achievements")
local Contracts = require("./Contracts")
local Crates = require("./Crates")
local FirstSteps = require("./FirstSteps")
local Levels = require("./Levels")
local MatchRewards = require("./MatchRewards")
local PilotRanks = require("./PilotRanks")
local Titles = require("./Titles")
local UiText = require("./UiText")

local HudText = {}
local AIRLOCK_TAKEN = "Airlock taken, use another"
-- The mouse steers a mech, so its pilot has to know how to reach a button.
local MOUSE_HINT = "Hold Left Alt to use the mouse"
-- A save that loads or stores this badly is worth a word: seconds of loading, and failed saves in a row. Claude's choice.
local SLOW_LOAD, FAILED_SAVES = 3, 2

-- How a line should look, so the HUD can color it: good and bad news, Scrap, quiet extras, prizes and the shield.
export type Tone = "Plain" | "Good" | "Warn" | "Bad" | "Scrap" | "Quiet" | "Prize" | "Shield"
-- One line of the HUD. With `bar`, a share from 0 to 1, the HUD draws a bar under the line, and `mark` is a share to
-- put a tick at.
export type Line = { text: string, tone: Tone, bar: number?, mark: number? }

-- What a player's own mech has done in the fight they are in. `powerLeft` goes from 0 to 1.
-- `shield` is the damage its shield can still take, and `shieldFull` what it can take when it is full.
export type Fighter = {
	score: number,
	dealt: number,
	powerLeft: number,
	shield: number,
	shieldFull: number,
	scrap: number,
	repairing: boolean,
}
-- `crates` holds the IDs of new crates, `feats` those of new achievements and `contracts` those of finished contracts.
-- `rank` is the ID of the pilot rank's title that this match reached.
-- `matchRewards` holds the match counts of the day's match rewards this match earned.
export type Earned = {
	scrap: number,
	xp: number,
	crates: { string },
	feats: { string },
	contracts: { string },
	matchRewards: { number },
	rank: string?,
	-- How much of the Scrap came from Overtime.
	overtime: number?,
	-- How much came from having friends on the server.
	friends: number?,
}
export type State = {
	phase: string,
	timeLeft: number,
	-- The players who wait for the next match, and the bots that would join them.
	players: number,
	bots: number,
	alive: number,
	-- Whether they are queued, or their squad stands ready in an airlock.
	isReady: boolean,
<<<<<<< HEAD
	-- Why they didn't go up with the last match, although they are queued.
	problem: string?,
=======
	-- Whether the break ends in a launch, because enough squads are ready, counting bots.
	isStarting: boolean?,
	-- The seconds until the launch if their squad got ready now. Nothing if a match couldn't start even then.
	waitIfReady: number?,
>>>>>>> feat/yard-screens
	-- Whether they stand in an airlock that another squad was in first, or at its door.
	airlockTaken: boolean?,
	-- Whether the hangar has a yard in place of airlocks.
	hasYard: boolean?,
	-- The highest Power allowed here, if the player's mech is above it. 0 otherwise.
	powerLimit: number,
	-- The names of the player's squadmates. Empty if they have none.
	mates: string,
	-- Empty when nobody won.
	winner: string,
	fighter: Fighter?,
	-- The damage their shield can still take in a practice arena. 0 without one, and outside of those.
	practiceShield: number,
	-- The ability part of their mech and the seconds until it works again. Nothing without one.
	ability: { label: string, wait: number }?,
	-- What the player took home from the match that just ended, if they were in it.
	earned: Earned?,
	-- The Scrap they have saved up.
	bank: number,
	-- Whether the mouse steers their view, so they need a key to click a button.
	holdsMouse: boolean?,
	-- All the XP they ever earned.
	xp: number,
	-- A weekly leaderboard reward they just got. Empty without one.
	news: string,
	-- How full the boost meter of their mech is, from 0 to 1. Nothing while they don't pilot one.
	boost: number?,
	-- Whether their squad won the match that just ended.
	won: boolean?,
	-- Whether the screen shows the level and the Scrap somewhere else, so the lines leave them out.
	showsLevel: boolean?,
	-- The next job for a new player, and how many they have done. Nothing once all are done.
	nextStep: { done: number, name: string, how: string, reward: string }?,
	-- Whether a card of its own shows what `HudText.tip` says, so the lines leave that out.
	showsTip: boolean?,
}

-- The card at the end of a match: a big title, who won, what the player took home and their level.
export type Results = {
	title: string,
	won: boolean,
	winner: string,
	scrap: number,
	xp: number,
	-- Crates, achievements, contracts, match rewards and levels, counted. Empty without any.
	extras: string,
	level: number,
	-- How far to the next level, from 0 to 1, and the XP as text. Nothing at the highest level.
	levelShare: number?,
	levelText: string,
}

-- Seconds as minutes and seconds, such as 2:05.
local function clock(seconds: number): string
	return string.format("%d:%02d", seconds // 60, seconds % 60)
end
HudText.clock = clock

-- The line about the player's save, if they need to know something. `loadingFor` is how many seconds their save has
-- been loading, or nothing once it is there. `saveFails` is how many saves in a row have failed.
function HudText.saveNotice(loadingFor: number?, saveFails: number): Line?
	if loadingFor then
		return if loadingFor >= SLOW_LOAD
			then { text = "Your mech and parts are still loading.", tone = "Plain" }
			else nil
	end
	return if saveFails >= FAILED_SAVES
		then { text = "The game is having trouble saving. It keeps trying.", tone = "Warn" }
		else nil
end

-- Adds text as lines. Text with line breaks in it becomes one line each.
local function add(lines: { Line }, text: string, tone: Tone?)
	local shown: Tone = tone or "Plain"
	for _, piece in string.split(text, "\n") do
		table.insert(lines, { text = piece, tone = shown })
	end
end

local function join(lines: { Line }): string
	local texts: { string } = {}
	for at, line in lines do
		texts[at] = line.text
	end
	return table.concat(texts, "\n")
end

-- The player's level and what the next one gives.
local function addProgress(lines: { Line }, xp: number, isShown: boolean)
	local level = Levels.at(xp)
	if level == Levels.HIGHEST then
		if not isShown then
			add(lines, `Level {level}`)
		end
		return
	end
	local start, goal = Levels.xpFor(level), Levels.xpFor(level + 1)
	local line: Line = {
		text = `Level {level}, {xp - start} of {goal - start} XP`,
		tone = "Plain",
		bar = (xp - start) / (goal - start),
	}
	if not isShown then
		table.insert(lines, line)
	end
	add(lines, `Next: {Levels.describe(level + 1)}`, "Quiet")
end

-- The rewards of every level reached with the latest XP.
local function addUnlocked(lines: { Line }, xp: number, earned: number)
	for level = Levels.at(xp - earned) + 1, Levels.at(xp) do
		add(lines, `Level {level}! You got {Levels.describe(level)}`, "Good")
	end
end

local function limitLine(state: State): string
	return `Take parts off: {UiText.number(state.powerLimit)} Power at most`
end

-- Whether the time left ends in a launch. With nobody ready, the break just runs out.
local function isCountingDown(state: State): boolean
	return state.phase == "Countdown" or (state.phase == "Break" and state.isStarting == true)
end

-- The first line while squads get ready.
local function headLine(state: State, time: string): string
	if isCountingDown(state) then
		-- Out of time and still here: the arena is looking for places for its lifts, which takes a few seconds.
		if state.timeLeft == 0 then
			return "Preparing the arena"
		end
		return if state.phase == "Countdown" then `Launching in {time}` else `Next match in {time}`
	elseif state.isReady then
		return "Waiting for more players"
	elseif state.powerLimit > 0 then
		return "Too much Power to fight"
	end
	return "Drive into an airlock to fight"
end

<<<<<<< HEAD
local function count(amount: number, one: string, many: string): string
	return `{amount} {if amount == 1 then one else many}`
end

local function lineUp(state: State): string
	return `{count(state.players, "player", "players")} and {count(state.bots, "bot", "bots")}`
end

-- The first line of the break. It only has a clock while somebody waits for a match.
local function nextMatch(state: State): string
	if state.players == 0 then
		return "No match starting yet"
	end
	-- Out of time and still here: the arena is looking for places for its lifts, which takes a few seconds.
	return if state.timeLeft == 0 then "Preparing the arena" else `Starts in {clock(state.timeLeft)}`
end

-- What a queued player reads, such as under the FIGHT button. Nothing while they aren't queued.
function HudText.queued(state: State): string?
	if not state.isReady then
		return nil
	elseif state.phase == "Break" then
		return `{nextMatch(state)}\n{lineUp(state)}`
	elseif state.phase == "Fight" then
		return `Queued. This match ends in {clock(state.timeLeft)} at most`
	end
	return "Queued for the next match"
end

local function addQueue(lines: { Line }, state: State)
	if state.players > 0 then
		add(lines, lineUp(state))
	end
	if state.isReady then
		add(lines, if state.hasYard then "You are queued" else "Your squad is ready", "Good")
	elseif state.airlockTaken then
		add(lines, AIRLOCK_TAKEN, "Warn")
	elseif not state.hasYard then
		add(lines, "Your squad is not ready", "Warn")
	elseif state.powerLimit == 0 then
		add(lines, "Press FIGHT to play", "Warn")
	end
	if state.problem then
		add(lines, state.problem, "Bad")
=======
local function addSquads(lines: { Line }, state: State)
	if state.isReady then
		-- Bots fill the empty places, so the count only matters in the rare case that they can't.
		if not isCountingDown(state) then
			add(lines, `{state.ready} of {state.needed} squads ready`)
		end
		add(lines, "Your squad is ready", "Good")
	elseif state.airlockTaken then
		add(lines, AIRLOCK_TAKEN, "Warn")
	elseif state.powerLimit == 0 then
		-- Someone who is too strong can't join like that. The line about Power says what to do.
		if isCountingDown(state) then
			add(lines, if state.hasYard then "Drive into the yard to join" else "Drive into an airlock to join", "Warn")
		elseif state.waitIfReady then
			add(lines, `Starts {state.waitIfReady} s after you're in`)
		end
>>>>>>> feat/yard-screens
	end
	if state.powerLimit > 0 then
		add(lines, limitLine(state), "Bad")
	end
	if state.mates ~= "" then
		add(lines, `Squad: you, {state.mates}`)
	end
	if state.news ~= "" then
		add(lines, state.news, "Prize")
	end
end

local function addStep(lines: { Line }, state: State)
	local step = state.nextStep
	if step and not state.showsTip then
		add(lines, `First steps {step.done}/{#FirstSteps.list}: {step.name} for {step.reward}`, "Prize")
	end
end

-- How worried the player should be about the Power they have left, from 0 to 1.
local function powerTone(powerLeft: number): Tone
	return if powerLeft > 0.6 then "Good" elseif powerLeft > 0.4 then "Warn" else "Bad"
end

-- The Power left as a whole percent, rounded up so it never shows the limit while the mech still works, and how
-- worried the player should be.
function HudText.power(powerLeft: number): (number, Tone)
	return math.ceil(powerLeft * 100 - 1e-6), powerTone(powerLeft)
end

local function describe(state: State): { Line }
	local lines: { Line } = {}
	local time = clock(state.timeLeft)
	if state.phase == "Break" then
<<<<<<< HEAD
		add(lines, nextMatch(state))
		addQueue(lines, state)
=======
		add(lines, headLine(state, time))
		addSquads(lines, state)
>>>>>>> feat/yard-screens
		addStep(lines, state)
		if not state.showsLevel then
			add(lines, `Your Scrap: {UiText.number(state.bank)}`, "Scrap")
		end
		if not state.showsTip then
			addProgress(lines, state.xp, state.showsLevel == true)
		end
<<<<<<< HEAD
		addProgress(lines, state.xp, state.showsLevel == true)
=======
	elseif state.phase == "Waiting" then
		add(lines, headLine(state, time))
		addSquads(lines, state)
		addStep(lines, state)
	elseif state.phase == "Countdown" then
		add(lines, headLine(state, time))
		addSquads(lines, state)
>>>>>>> feat/yard-screens
	elseif state.phase == "Launch" then
		add(lines, `Reaching the arena in {time}`)
	elseif state.phase == "Fight" then
		add(lines, `Time left {time}`)
		add(lines, `{state.alive} {if state.alive == 1 then "squad" else "squads"} alive`)
		local fighter = state.fighter
		if fighter then
			local power, tone = HudText.power(fighter.powerLeft)
			add(lines, `Score {UiText.number(fighter.score)}   Damage {UiText.number(fighter.dealt)}`)
			table.insert(lines, {
				text = `Power {power}%, explodes at 25%`,
				tone = tone,
				bar = fighter.powerLeft,
				mark = 0.25,
			})
			if fighter.shield > 0 then
				add(lines, `Shield {fighter.shield}`, "Shield")
			end
			add(lines, `Scrap {fighter.scrap}{if fighter.repairing then ", repairing" else ""}`, "Scrap")
		elseif state.isReady and state.hasYard then
			add(lines, "Queued for the next match", "Good")
		end
	elseif state.phase == "End" then
		add(lines, "Match over")
		add(lines, if state.winner == "" then "Nobody won" else `{state.winner} wins`, "Prize")
		local earned = state.earned
		if not earned then
			return lines
		end
		add(lines, `You earned {earned.scrap} Scrap and {earned.xp} XP`, "Scrap")
		for _, id in earned.crates do
			add(lines, `New crate: {Crates.list[id].name}`, "Prize")
		end
		for _, id in earned.feats do
			local item = Achievements.get(id)
			if item then
				add(lines, `{item.name}! You got {Achievements.describe(item)}`, "Good")
			end
		end
		for _, id in earned.contracts do
			local item = Contracts.get(id)
			if item then
				add(lines, `Contract done: {item.name}. You got a {Contracts.describe(item)}`, "Prize")
			end
		end
		for _, matches in earned.matchRewards do
			local reward = MatchRewards.at(matches)
			if reward then
				add(lines, `Match reward for {matches} today: {MatchRewards.describe(reward)}`, "Prize")
			end
		end
		local rank = HudText.rank(earned.rank or "")
		if rank then
			add(lines, rank, "Prize")
		end
		addUnlocked(lines, state.xp, earned.xp)
	end
	return lines
end

-- The boost meter shows only while it isn't full, so it stays out of the way until it matters.
local function addBoost(lines: { Line }, state: State)
	local left = state.boost
	if left and left < 0.999 then
		local tone: Tone = if left > 0 then "Plain" else "Warn"
		table.insert(lines, {
			text = if left > 0 then `Boost {math.floor(left * 100)}%` else "Boost empty",
			tone = tone,
			bar = left,
		})
	end
end

local function addAbility(lines: { Line }, state: State)
	local ability = state.ability
	if ability and ability.wait > 0 then
		add(lines, `{ability.label} in {ability.wait} s`, "Quiet")
	elseif ability then
		add(lines, `{ability.label} ready`, "Good")
	end
end

-- Everything the HUD says, one line at a time. The first line says what is happening and how long is left.
function HudText.lines(state: State): { Line }
	local lines = describe(state)
	if state.holdsMouse and state.phase ~= "Fight" then
		add(lines, MOUSE_HINT, "Quiet")
	end
	if state.practiceShield > 0 then
		add(lines, `Shield {state.practiceShield}`, "Shield")
	end
	addAbility(lines, state)
	addBoost(lines, state)
	return lines
end

-- What the HUD says during a new player's first fight: what is happening and how long is left, then the prompt. A pilot
-- on a keyboard also reads how to get to the buttons, such as the one that skips it.
function HudText.guideLines(state: State, prompt: string): { Line }
	local first: Line = describe(state)[1]
	-- The prompt says where to go, so the line above it doesn't send them to an airlock already.
	local isOpen = state.phase == "Break" or state.phase == "Waiting"
	if isOpen and not isCountingDown(state) then
		first.text, first.tone = "Next match waits for you", "Plain"
	end
	local lines: { Line } = { first }
	add(lines, prompt, "Prize")
	if state.airlockTaken and not state.isReady then
		add(lines, AIRLOCK_TAKEN, "Warn")
	end
	if state.holdsMouse then
		add(lines, MOUSE_HINT, "Quiet")
	end
	return lines
end

function HudText.format(state: State): string
	return join(HudText.lines(state))
end

-- What is happening and how long is left, for when there is little room.
function HudText.firstLine(text: string): string
	return string.split(text, "\n")[1]
end

local newThings: (state: State, earned: Earned) -> string

-- The match results in four lines. The crates, achievements, contracts and levels are only counted.
local function shortResults(state: State): { Line }
	local lines: { Line } = {}
	local shield = if state.practiceShield > 0 then `, shield {state.practiceShield}` else ""
	add(lines, `Match over{shield}`)
	add(lines, if state.winner == "" then "Nobody won" else `{state.winner} wins`, "Prize")
	local earned = state.earned
	if not earned then
		return lines
	end
	add(lines, `You earned {earned.scrap} Scrap and {earned.xp} XP`, "Scrap")
	local extras = newThings(state, earned)
	if extras ~= "" then
		add(lines, `New: {extras}`, "Good")
	end
	return lines
end

-- What the match brought besides Scrap and XP, counted, such as "1 crate, 2 levels". Empty without any.
newThings = function(state: State, earned: Earned): string
	local extras: { string } = {}
	if (earned.overtime or 0) > 0 then
		table.insert(extras, `Overtime (+{UiText.number(earned.overtime or 0)} Scrap)`)
	end
	if (earned.friends or 0) > 0 then
		table.insert(extras, `Friends (+{UiText.number(earned.friends or 0)} Scrap)`)
	end
	-- A rank comes once in days, so this one is named.
	local rank, title = PilotRanks.of(earned.rank or ""), Titles.byId[earned.rank or ""]
	if rank and title then
		table.insert(extras, `{title.name} rank (+{UiText.number(rank.scrap)} Scrap)`)
	end
	if #earned.crates > 0 then
		table.insert(extras, count(#earned.crates, "crate", "crates"))
	end
	if #earned.feats > 0 then
		table.insert(extras, count(#earned.feats, "award", "awards"))
	end
	if #earned.contracts > 0 then
		table.insert(extras, count(#earned.contracts, "contract done", "contracts done"))
	end
	if #earned.matchRewards > 0 then
		table.insert(extras, count(#earned.matchRewards, "match reward", "match rewards"))
	end
	local levels = Levels.at(state.xp) - Levels.at(state.xp - earned.xp)
	if levels > 0 then
		table.insert(extras, count(levels, "level", "levels"))
	end
	return table.concat(extras, ", ")
end

-- What a match gave besides Scrap and XP, by name, for the card after the player's mech is destroyed. It names two and
-- counts the rest. Empty without any.
function HudText.gains(earned: Earned): string
	local names: { string } = {}
	for _, matches in earned.matchRewards do
		local reward = MatchRewards.at(matches)
		if reward then
			table.insert(names, MatchRewards.describe(reward))
		end
	end
	for _, id in earned.contracts do
		local item = Contracts.get(id)
		if item then
			table.insert(names, Contracts.describe(item))
		end
	end
	for _, id in earned.crates do
		table.insert(names, Crates.list[id].name)
	end
	for _, id in earned.feats do
		local item = Achievements.get(id)
		if item then
			table.insert(names, Achievements.describe(item))
		end
	end
	local rank, title = PilotRanks.of(earned.rank or ""), Titles.byId[earned.rank or ""]
	if rank and title then
		table.insert(names, `{title.name} rank`)
	end
	local more = #names - 2
	return table.concat(names, ", ", 1, math.min(#names, 2)) .. (if more > 0 then ` and {more} more` else "")
end

-- The line for a new pilot rank, by the ID of its title. Nothing for "".
function HudText.rank(id: string): string?
	local rank, title = PilotRanks.of(id), Titles.byId[id]
	if not rank or not title then
		return nil
	end
	return `New pilot rank: {title.name}. You got {UiText.number(rank.scrap)} Scrap`
end

-- The player's level, how far to the next one from 0 to 1, and the XP as text. No share at the highest level.
function HudText.level(xp: number): (number, number?, string)
	local level = Levels.at(xp)
	if level == Levels.HIGHEST then
		return level, nil, "MAX"
	end
	local start, goal = Levels.xpFor(level), Levels.xpFor(level + 1)
	return level, (xp - start) / (goal - start), `{UiText.number(xp - start)} / {UiText.number(goal - start)}`
end

-- What the card at the right of the hangar says, as a title and a line: the next of a new player's first steps with how
-- to do it, or else what the next level gives. No title without either.
function HudText.tip(state: State): (string?, string)
	local isBetween = state.phase == "Break" or state.phase == "Waiting" or state.phase == "Countdown"
	local step, level = state.nextStep, Levels.at(state.xp)
	if not isBetween then
		return nil, ""
	elseif step then
		return step.name, `{step.how} for {step.reward}`
	elseif level < Levels.HIGHEST then
		return `Reach level {level + 1}`, `You get {Levels.describe(level + 1)}`
	end
	return nil, ""
end

-- The results card, once a match the player was in is over. Nothing otherwise.
function HudText.results(state: State): Results?
	local earned = state.earned
	if state.phase ~= "End" or not earned then
		return nil
	end
	local won = state.won == true
	local level = Levels.at(state.xp)
	-- The card shows the level beside this, so the highest one only says that there is no more.
	local share: number?, text = nil, "MAX"
	if level < Levels.HIGHEST then
		local start, goal = Levels.xpFor(level), Levels.xpFor(level + 1)
		share = (state.xp - start) / (goal - start)
		text = `{UiText.number(state.xp - start)} / {UiText.number(goal - start)} XP`
	end
	return {
		title = if won then "VICTORY!" elseif state.winner == "" then "MATCH OVER" else "DEFEAT",
		won = won,
		winner = if state.winner == "" then "Nobody won" else `{state.winner} wins`,
		scrap = earned.scrap,
		xp = earned.xp,
		extras = newThings(state, earned),
		level = level,
		levelShare = share,
		levelText = text,
	}
end

-- The winners of a squad match take too much room on a phone, so this only names the first.
function HudText.shortWinner(winner: string): string
	local names = string.split(winner, " + ")
	return if #names > 1 then `{names[1]}'s squad` else winner
end

-- For small screens: the first line, the Power limit and a weekly reward if they would show now, the practice shield
-- and the ability. Match results get four lines.
function HudText.compactLines(state: State): { Line }
	if state.phase == "End" then
		return shortResults(state)
	end
	local full = describe(state)
	local text = join(full)
	local lines: { Line } = { full[1] }
	if state.powerLimit > 0 and string.find(text, limitLine(state), 1, true) then
		add(lines, limitLine(state), "Bad")
	end
	if state.airlockTaken and not state.isReady then
		add(lines, AIRLOCK_TAKEN, "Warn")
	end
	if state.problem and string.find(text, state.problem, 1, true) then
		add(lines, state.problem, "Bad")
	end
	if state.news ~= "" and string.find(text, state.news, 1, true) then
		add(lines, state.news, "Prize")
	end
	if state.practiceShield > 0 then
		add(lines, `Shield {state.practiceShield}`, "Shield")
	end
	addAbility(lines, state)
	addBoost(lines, state)
	return lines
end

function HudText.compact(state: State): string
	return join(HudText.compactLines(state))
end

-- Whether the reward sound rings now for the contracts and achievements a match finished, and how many it has rung
-- for. Several at once ring once, and while a crate opens it waits.
function HudText.chime(earned: Earned?, heard: number, isOpening: boolean): (boolean, number)
	local done = if earned then #earned.feats + #earned.contracts else 0
	if done > heard and isOpening then
		return false, heard
	end
	return done > heard, done
end

return HudText
