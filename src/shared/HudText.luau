--!strict
-- Turns the match state the server publishes into the words on the HUD.
local Achievements = require("./Achievements")
local BestStat = require("./BestStat")
local Contracts = require("./Contracts")
local Crates = require("./Crates")
local FirstSteps = require("./FirstSteps")
local Levels = require("./Levels")
local MatchRewards = require("./MatchRewards")
local PartGoal = require("./PartGoal")
local PartPrices = require("./PartPrices")
local Parts = require("./Parts")
local PilotRanks = require("./PilotRanks")
local Scoreboard = require("./Scoreboard")
local Teams = require("./Teams")
local Titles = require("./Titles")
local UiText = require("./UiText")

local HudText = {}
local AIRLOCK_TAKEN = "Airlock taken, use another"
-- The mouse steers a mech, so its pilot has to know how to reach a button.
local MOUSE_HINT = "Hold Left Alt to use the mouse"
-- A save that loads or stores this badly is worth a word: seconds of loading, and failed saves in a row. Claude's choice.
local SLOW_LOAD, FAILED_SAVES = 3, 2
-- After this many seconds of standing still, the player hears why.
local SLOW_WORLD = 0.5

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
	-- The number the results show big, see BestStat. Nothing when the player did nothing worth showing.
	best: { id: string, value: number, note: string }?,
	-- Their numbers in the match by the IDs of BestStat.
	stats: BestStat.Stats?,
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
	-- Why they didn't go up with the last match, although they are queued.
	problem: string?,
	-- Seconds until their match is made at the latest, while they are queued with the players of all servers.
	searchLeft: number?,
	-- Whether they stand in an airlock that another squad was in first, or at its door.
	airlockTaken: boolean?,
	-- Whether the hangar has a yard in place of airlocks.
	hasYard: boolean?,
	-- Whether they are on a test drive or try a part, which never takes them into a match.
	testing: boolean?,
	-- The highest Power allowed here, if the player's mech is above it. 0 otherwise.
	powerLimit: number,
	-- The names of the player's squadmates. Empty if they have none.
	mates: string,
	-- Empty when nobody won.
	winner: string,
	fighter: Fighter?,
	-- The damage their shield can still take in a practice arena. 0 without one, and outside of those.
	practiceShield: number,
	-- The ability part of their mech and the seconds until it works again. `on` is how many more seconds a cloak that is
	-- on now lasts. Nothing without a part.
	ability: { label: string, wait: number, on: number? }?,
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
	-- Whether their squad won the match that just ended.
	won: boolean?,
	-- Whether the screen shows the level and the Scrap somewhere else, so the lines leave them out.
	showsLevel: boolean?,
	-- The next job for a new player, and how many they have done. Nothing once all are done.
	nextStep: { done: number, name: string, how: string, yardHow: string?, reward: string }?,
	-- Whether a card of its own shows what `HudText.tip` says, so the lines leave that out.
	showsTip: boolean?,
	-- Every fighter of the match and the player's squad among them, for their squad's place.
	board: { Scoreboard.Row }?,
	squad: number?,
	-- Whether this match is two teams, which is what the squads on the board are then.
	teams: boolean?,
	-- Whether they sit in a spectator's seat.
	watching: boolean?,
	-- The part they work toward.
	goal: string?,
}

-- The part a player works toward, with its bar before the match and now.
export type Goal = {
	id: string,
	name: string,
	from: number,
	share: number,
	have: string,
	price: string,
	words: string,
}

-- The card at the end of a match: a title and the squad's place, the best stat big with three small numbers, the XP
-- and the Scrap the match gave, and what else it brought. See "The end of a match gets its own card" in DESIGN.md.
export type Results = {
	title: string,
	won: boolean,
	-- The squad's place, or who won. Empty when the place is the big thing and there is no winner to name.
	line: string,
	-- Someone who only watched gets the title, the winner and the scores, and nothing below.
	watched: boolean,
	-- Why the big number is there, such as "Your best yet". Nothing when the big thing is the place.
	note: string?,
	big: string,
	unit: string,
	small: { { value: string, label: string } },
	xp: number,
	level: number,
	-- How far to the next level before the match and now, from 0 to 1, and the XP as text.
	levelFrom: number,
	levelShare: number,
	levelText: string,
	-- What is under the level's bar, and the crate beside it: the next one, or the one a new level just gave.
	levelLine: string,
	crate: string,
	scrap: number,
	-- The part they work toward. Nothing without one.
	goal: Goal?,
	-- Crates, awards, contracts and match rewards, counted. Empty without any.
	news: string,
}

-- What stands where FIGHT AGAIN was. With an empty `title` they aren't queued, and `problem` says why the last press
-- failed.
export type Again = { problem: string?, clock: string?, title: string, sub: string }
-- Also under the bar of a test drive.
HudText.TEST_ENDS = "Your test drive ends when your match starts"

-- The line under the queue's clock. `isLeaving` is the last few seconds, when SHOP and the builder are closed already.
function HudText.meanwhile(isAway: boolean, isLeaving: boolean): string
	if isLeaving then
		return ""
	end
	return if isAway then HudText.TEST_ENDS else "You can build and shop while you wait"
end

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

-- The line for someone whose device waits for the world around them, and stands still that long. `pausedFor` is how many
-- seconds, or nothing while it doesn't wait.
function HudText.loadNotice(pausedFor: number?): Line?
	return if pausedFor and pausedFor >= SLOW_WORLD
		then { text = "The ground around you is still loading.", tone = "Plain" }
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
		add(lines, `Level {level}: {Levels.describe(level)}`, "Good")
	end
end

local function limitLine(state: State): string
	return `Take parts off: {UiText.number(state.powerLimit)} Power at most`
end

local function count(amount: number, one: string, many: string): string
	return `{amount} {if amount == 1 then one else many}`
end

-- In the queue of all servers this server's clock and players say nothing.
local TO_MATCH, FINDING, EVERYONE = "To the match", "Finding your match", "Players from all servers"

-- The countdown to the match of all servers. Nothing once its time is up, when it may still take a moment.
local function searchClock(left: number): string?
	local seconds = math.ceil(left)
	return if seconds > 0 then clock(seconds) else nil
end

local function lineUp(state: State): string
	return `{count(state.players, "player", "players")} and {count(state.bots, "bot", "bots")}`
end

-- The first line of the break. It only has a clock while somebody waits for a match.
local function nextMatch(state: State): string
	if state.searchLeft then
		local left = searchClock(state.searchLeft)
		return if left then `{TO_MATCH} in {left}` else FINDING
	elseif state.players == 0 then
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

-- With a yard the FIGHT plate says all of this, so the lines leave it out. It isn't said twice.
local function addQueue(lines: { Line }, state: State)
	if state.hasYard then
		if state.powerLimit > 0 then
			add(lines, limitLine(state), "Bad")
		end
		if state.news ~= "" then
			add(lines, state.news, "Prize")
		end
		return
	end
	if state.players > 0 then
		add(lines, lineUp(state))
	end
	if state.isReady then
		add(lines, "Your squad is ready", "Good")
	elseif state.airlockTaken then
		add(lines, AIRLOCK_TAKEN, "Warn")
	else
		add(lines, "Your squad is not ready", "Warn")
	end
	if state.testing then
		add(lines, HudText.TEST_ENDS, "Quiet")
	end
	if state.problem then
		add(lines, state.problem, "Bad")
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

-- What the FIGHT plate looks at to decide whether it shows. `lesson` is the step of a first fight the player is at,
-- and `covered` whether something else has the screen, such as a window or the builder.
export type FightFacts = {
	hasYard: boolean,
	loaded: boolean,
	lesson: string?,
	inMatch: boolean,
	covered: boolean,
}

-- The first fight's last step is to press FIGHT.
function HudText.showsFight(facts: FightFacts): boolean
	local isTaught = facts.lesson == nil or facts.lesson == "Airlock"
	return facts.hasYard and facts.loaded and isTaught and not facts.inMatch and not facts.covered
end

-- Whether the level, the Scrap and what the next level gives show in the hangar. `place` is whether there is room for
-- them now. Never before the save is there: a player of level 40 would read Level 1 and no Scrap.
function HudText.showsProgress(loaded: boolean, place: boolean): boolean
	return loaded and place
end

-- What the plate of a queued player says: the clock while it counts down to the match, a heading and a line.
export type Waiting = { clock: string?, title: string, detail: string? }

-- Nothing while they aren't queued.
function HudText.waiting(state: State): Waiting?
	if state.isReady and state.searchLeft then
		local left = searchClock(state.searchLeft)
		return { clock = left, title = if left then TO_MATCH else FINDING, detail = EVERYONE }
	end
	local words = HudText.queued(state)
	if not words then
		return nil
	end
	if state.phase ~= "Break" then
		-- "Queued. This match ends in 4:12 at most" is a heading and a line.
		local at = string.find(words, ". ", 1, true)
		return if at
			then { title = string.sub(words, 1, at - 1), detail = string.sub(words, at + 2) }
			else { title = words }
	end
	local pilots = `{count(state.players, "pilot", "pilots")}, {count(state.bots, "bot", "bots")}`
	if state.players == 0 then
		return { title = "Queued", detail = "No match starting yet" }
	elseif state.timeLeft == 0 then
		return { title = "Preparing the arena", detail = pilots }
	end
	return { clock = clock(state.timeLeft), title = TO_MATCH, detail = pilots }
end

-- What FIGHT on the builder's bar shows: whether they are queued, and the clock while it counts down to the match.
export type BarFight = { isQueued: boolean, clock: string? }

-- Nothing where the plate wouldn't show outside of the builder either.
function HudText.barFight(state: State, loaded: boolean, lesson: string?): BarFight?
	local facts: FightFacts =
		{ hasYard = state.hasYard == true, loaded = loaded, lesson = lesson, inMatch = false, covered = false }
	if not HudText.showsFight(facts) then
		return nil
	end
	local waiting = HudText.waiting(state)
	return { isQueued = waiting ~= nil, clock = if waiting then waiting.clock else nil }
end

-- Who goes into the match with them, from their squadmates' names. Nothing without any.
function HudText.comes(mates: string): string?
	if mates == "" then
		return nil
	end
	local names = string.split(mates, ", ")
	if #names == 1 then
		return `{names[1]} comes with you`
	end
	return `{table.concat(names, ", ", 1, #names - 1)} and {names[#names]} come with you`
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

-- What the HUD shows about a mech in a match, from the attributes the server puts on it. Nothing for other mechs.
function HudText.fighter(attributes: { [string]: unknown }): Fighter?
	if attributes.InMatch ~= true then
		return nil
	end
	local function number(name: string): number
		local value = attributes[name]
		return if typeof(value) == "number" then value else 0
	end
	return {
		score = number("Score"),
		dealt = number("Dealt"),
		powerLeft = number("PowerLeft"),
		shield = number("Shield"),
		shieldFull = number("ShieldFull"),
	}
end

-- The Power left as a whole percent, rounded up so it never shows the limit while the mech still works, and how
-- worried the player should be.
function HudText.power(powerLeft: number): (number, Tone)
	return math.ceil(powerLeft * 100 - 1e-6), powerTone(powerLeft)
end

-- How the two teams stand. Who fights has the mechs left at the top of the screen, so they read the score, which decides
-- once the time is up. Someone who only watches reads how many mechs each team has left.
local function teamsLine(state: State): string
	local own, board = state.squad, state.board or {}
	if own then
		local mine, theirs = 0, 0
		for _, row in board do
			if row.squad == own then
				mine += row.score
			else
				theirs += row.score
			end
		end
		return `Team score {UiText.number(mine)} to {UiText.number(theirs)}`
	end
	local texts: { string } = {}
	for _, team in Teams.IDS do
		table.insert(texts, `{Teams.name(team)} has {(Scoreboard.left(board, team))}`)
	end
	return `Mechs left: {table.concat(texts, ", ")}`
end

local function describe(state: State): { Line }
	local lines: { Line } = {}
	local time = clock(state.timeLeft)
	if state.phase == "Break" then
		add(lines, nextMatch(state))
		addQueue(lines, state)
		addStep(lines, state)
		if not state.showsLevel then
			add(lines, `Your Scrap: {UiText.number(state.bank)}`, "Scrap")
		end
		if not state.showsTip then
			addProgress(lines, state.xp, state.showsLevel == true)
		end
	elseif state.phase == "Launch" then
		add(lines, `Reaching the arena in {time}`)
	elseif state.phase == "Fight" then
		add(lines, `Time left {time}`)
		add(
			lines,
			if state.teams
				then teamsLine(state)
				else `{state.alive} {if state.alive == 1 then "squad" else "squads"} alive`
		)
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

local function addAbility(lines: { Line }, state: State)
	local ability = state.ability
	if ability and ability.on then
		add(lines, `Cloaked, {ability.on} s`, "Good")
	elseif ability and ability.wait > 0 then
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
	return lines
end

-- Whether a clock runs: a fight, or the time to one that somebody waits for.
local function hasClock(state: State): boolean
	return state.phase ~= "Break" or state.players > 0 or state.searchLeft ~= nil
end

-- What the HUD says during a new player's first fight, and whether its first line is the time: what is happening and how
-- long is left, then the prompt. While nobody waits for a match, the prompt is all they need. A pilot on a keyboard also
-- reads how to get to the buttons, such as the one that skips it.
function HudText.guideLines(state: State, prompt: string): ({ Line }, boolean)
	local hasTime = hasClock(state)
	local lines: { Line } = if hasTime then { describe(state)[1] } else {}
	add(lines, prompt, "Prize")
	if state.airlockTaken and not state.isReady then
		add(lines, AIRLOCK_TAKEN, "Warn")
	end
	if state.holdsMouse then
		add(lines, MOUSE_HINT, "Quiet")
	end
	return lines, hasTime
end

function HudText.format(state: State): string
	return join(HudText.lines(state))
end

-- What is happening and how long is left, for when there is little room.
function HudText.firstLine(text: string): string
	return string.split(text, "\n")[1]
end

local newThings: (state: State, earned: Earned, withLevels: boolean) -> string

-- The match results in four lines. Crates have their names, and achievements, contracts and levels are only counted.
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
	local extras = newThings(state, earned, true)
	if extras ~= "" then
		add(lines, `New: {extras}`, "Good")
	end
	return lines
end

-- What the match brought besides Scrap and XP, such as "Rustbox, 2 levels". Empty without any.
newThings = function(state: State, earned: Earned, withLevels: boolean): string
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
	local crates: { string }, amounts: { [string]: number } = {}, {}
	for _, id in earned.crates do
		if not amounts[id] then
			table.insert(crates, id)
		end
		amounts[id] = (amounts[id] or 0) + 1
	end
	for _, id in crates do
		table.insert(extras, Crates.list[id].name .. (if amounts[id] > 1 then ` x{amounts[id]}` else ""))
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
	if withLevels and levels > 0 then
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

-- The player's level, how far to the next one from 0 to 1, and the XP as text.
function HudText.level(xp: number): (number, number, string)
	local level = Levels.at(xp)
	local start, goal = Levels.xpFor(level), Levels.xpFor(level + 1)
	return level, (xp - start) / (goal - start), `{UiText.number(xp - start)} / {UiText.number(goal - start)}`
end

-- What the card at the right of the hangar says, as a title and a line: the next of a new player's first steps with how
-- to do it, or else what the next level gives. No title without either.
function HudText.tip(state: State): (string?, string)
	local isBetween = state.phase == "Break"
	local step, level = state.nextStep, Levels.at(state.xp)
	if not isBetween then
		return nil, ""
	elseif step then
		local how = if state.hasYard then step.yardHow or step.how else step.how
		return step.name, `{how} for {step.reward}`
	end
	return `Reach level {level + 1}`, `You get a {Levels.describe(level + 1)}`
end

-- The words under the big number, for each of BestStat's IDs.
local function unit(id: string, value: number): string
	local one = value == 1
	local units: { [string]: string } = {
		damage = "Damage",
		kills = if one then "Mech destroyed" else "Mechs destroyed",
		parts = if one then "Part shot off" else "Parts shot off",
		longest = "Studs, longest hit",
		repaired = "Health repaired",
		survived = "Survived",
	}
	return units[id] or ""
end

local function amount(id: string, value: number): string
	return if id == "survived" then clock(value) else UiText.number(value)
end

-- The three numbers under the big one, in this order, without the one that is big and without any 0.
local SMALL = {
	{ id = "kills", label = "Destroyed" },
	{ id = "parts", label = "Parts shot off" },
	{ id = "damage", label = "Damage" },
	{ id = "survived", label = "Alive" },
}

local function smallNumbers(stats: BestStat.Stats, big: string?): { { value: string, label: string } }
	local small: { { value: string, label: string } } = {}
	for _, each in SMALL do
		local value = stats[each.id] or 0
		if each.id ~= big and value > 0 and #small < 3 then
			table.insert(small, { value = amount(each.id, value), label = each.label })
		end
	end
	return small
end

-- The squad's place and how many squads there were. The winners are first. Behind them, squads that still stand come
-- before destroyed ones, because those can't win, and then the higher score. Nothing for a squad that isn't listed.
function HudText.place(board: { Scoreboard.Row }, own: number?, won: boolean): (number?, number)
	local squads = Scoreboard.squads(board)
	local mine: Scoreboard.Squad? = nil
	for _, squad in squads do
		if squad.squad == own then
			mine = squad
		end
	end
	if not mine then
		return nil, #squads
	elseif won then
		return 1, #squads
	end
	local place = 1
	for _, squad in squads do
		local isAhead = if squad.alive == mine.alive then squad.score > mine.score else squad.alive
		if isAhead then
			place += 1
		end
	end
	return place, #squads
end

-- The line under the level's bar and the crate beside it. A new level says what it gave, and of several the last one
-- with a title or a border. Otherwise it says what is left to the next crate.
local function levelNews(xp: number, earned: number): (string, string, boolean)
	local level, before = Levels.at(xp), Levels.at(xp - earned)
	if level > before then
		local told = level
		for reached = before + 1, level do
			if Levels.extra(reached) then
				told = reached
			end
		end
		return `Level up! {Levels.describe(told)}`, Levels.crate(told), true
	end
	local crate = Levels.crate(level + 1)
	return `{UiText.number(Levels.xpFor(level + 1) - xp)} XP to your {Crates.list[crate].name}`, crate, false
end

local function goalOf(state: State, scrap: number): Goal?
	local id = state.goal
	local price = if id then PartPrices.buy(id) else nil
	local progress = if id then PartGoal.progress(state.bank, id) else nil
	if not id or not price or not progress then
		return nil
	end
	return {
		id = id,
		name = Parts.list[id].name,
		from = math.clamp((state.bank - scrap) / price, 0, 1),
		share = progress.share,
		have = UiText.number(state.bank),
		price = UiText.number(price),
		words = PartGoal.words(progress.missing),
	}
end

-- Whether this player counts as someone who watched the match. A visitor is taken home from the seat as soon as the
-- fight ends, so during the results it goes by whether they watched the fight. `watched` is what this said last, and
-- `isWatching` whether they sit in a seat now.
function HudText.watched(watched: boolean, phase: string, isWatching: boolean): boolean
	return isWatching or (watched and phase == "End")
end

-- The results card, once a match is over: for a player who fought in it, and for one who watched it from a seat.
-- Nothing otherwise.
function HudText.results(state: State): Results?
	local earned = state.earned
	if state.phase ~= "End" or not (earned or state.watching) then
		return nil
	end
	local won = earned ~= nil and state.won == true
	-- One line beside the title, so a squad is named by its first pilot. Every name ran off the screen.
	local winner = if state.winner == "" then "Nobody won" else `{HudText.shortWinner(state.winner)} wins`
	local title = if won then "VICTORY" elseif state.winner == "" or not earned then "MATCH OVER" else "DEFEAT"
	local xp = state.xp
	local level = Levels.at(xp)
	local start, goal = Levels.xpFor(level), Levels.xpFor(level + 1)
	local results: Results = {
		title = title,
		won = won,
		line = winner,
		watched = earned == nil,
		note = nil,
		big = "",
		unit = "",
		small = {},
		xp = 0,
		level = level,
		levelFrom = 0,
		levelShare = (xp - start) / (goal - start),
		levelText = `{UiText.number(xp - start)} / {UiText.number(goal - start)} XP`,
		levelLine = "",
		crate = "",
		scrap = 0,
		goal = nil,
		news = "",
	}
	if not earned then
		return results
	end
	local levelLine, crate, isUp = levelNews(xp, earned.xp)
	results.xp, results.scrap = earned.xp, earned.scrap
	results.levelLine, results.crate = levelLine, crate
	results.levelFrom = if isUp then 0 else math.clamp((xp - earned.xp - start) / (goal - start), 0, 1)
	results.goal = goalOf(state, earned.scrap)
	results.news = newThings(state, earned, false)

	local board = state.board or {}
	local place, squads = HudText.place(board, state.squad, won)
	local members = 0
	for _, row in board do
		if row.squad == state.squad then
			members += 1
		end
	end
	local who = if state.teams then "Your team" elseif members == 1 then "You" else "Your squad"
	if won then
		results.line = `{who} won`
	elseif state.winner ~= "" and state.teams then
		-- Of two teams, the place says nothing that DEFEAT doesn't.
		results.line = "The enemy team won"
	elseif state.winner ~= "" and place then
		results.line = `{who} came {BestStat.ordinal(place)} of {squads}`
	end
	local best = earned.best
	if best then
		results.note, results.big, results.unit = best.note, amount(best.id, best.value), unit(best.id, best.value)
	elseif place then
		results.big = BestStat.ordinal(place)
		results.unit = `of {squads} {if state.teams then "teams" elseif members == 1 then "pilots" else "squads"}`
		-- The place is the big thing now, so the line under the title doesn't say it twice.
		results.line = if state.teams then results.line else winner
	end
	results.small = smallNumbers(earned.stats or {}, if best then best.id else nil)
	return results
end

-- What stands where FIGHT AGAIN was. `waited` is the seconds since they queued, and `problem` why the queue turned
-- them down.
function HudText.again(isQueued: boolean, problem: string?, waited: number, state: State): Again
	if not isQueued then
		return { problem = problem, clock = nil, title = "", sub = "" }
	end
	if state.searchLeft then
		local left = searchClock(state.searchLeft)
		return { problem = nil, clock = left, title = if left then TO_MATCH else FINDING, sub = EVERYONE }
	end
	-- Only the break has a clock that ends at the match.
	if state.phase == "Break" and state.timeLeft > 0 then
		return {
			problem = nil,
			clock = clock(state.timeLeft),
			title = TO_MATCH,
			sub = `{count(state.players, "pilot", "pilots")}, {count(state.bots, "bot", "bots")}`,
		}
	end
	return { problem = nil, clock = clock(waited), title = "Queued", sub = "for the next match" }
end

-- A squad's score over its bar. Seven digits ran into "YOUR SQUAD" on a phone.
function HudText.score(score: number): string
	return if score < 1e6 then UiText.number(score) else string.format("%.2fM", score // 1e4 / 100)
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
