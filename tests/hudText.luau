--!strict
local HudText = require("../src/shared/HudText")

local function show(phase: string, timeLeft: number, isReady: boolean, alive: number, fighter: HudText.Fighter?): string
	return HudText.format({
		phase = phase,
		timeLeft = timeLeft,
		players = 5,
		bots = 11,
		alive = alive,
		isReady = isReady,
		powerLimit = if alive == 6 then 2500 else 0,
		mates = if alive == 3 then "Lee" else "",
		winner = if isReady then "Dana" else "",
		fighter = fighter,
		practiceShield = if alive == 5 then 162 else 0,
		earned = if isReady
			then { scrap = 110, xp = 220, crates = { "Warden" }, feats = { "Wins1" }, contracts = {}, matchRewards = {} }
			else nil,
		bank = 340,
		xp = 300,
		news = if alive == 4 then "You finished #2" else "",
	})
end

local pause = show("Break", 12, false, 0)
local queue = "5 players and 11 bots\nPress FIGHT to play"
local progress = "Your Scrap: 340\nLevel 2, 100 of 250 XP\nNext: Rustbox"
-- This map has airlocks, where a squad still gets ready by standing in one.
local squads = "5 players and 11 bots\nYour squad is not ready"
assert(pause == `Starts in 0:12\n{squads}\n{progress}`, pause)
local withLee = show("Break", 12, true, 3)
assert(string.find(withLee, "Your squad is ready\nSquad: you, Lee", 1, true), withLee)
assert(string.find(show("Break", 12, true, 4), "You finished #2", 1, true))
-- Someone who drives into an airlock after another squad has to know why it doesn't count.
local shutOut = HudText.format({
	phase = "Break",
	timeLeft = 9,
	players = 5,
	bots = 11,
	alive = 0,
	isReady = false,
	airlockTaken = true,
	powerLimit = 0,
	mates = "",
	winner = "",
	practiceShield = 0,
	bank = 0,
	xp = 0,
	news = "",
})
assert(string.find(shutOut, "Starts in 0:09\n5 players and 11 bots\nAirlock taken, use another", 1, true), shutOut)
-- In a hangar with a yard the FIGHT button queues. The queued player reads the clock, and why they didn't go up.
local function inYard(isReady: boolean, powerLimit: number, players: number?, problem: string?): HudText.State
	return {
		phase = "Break",
		timeLeft = if players == 0 then 0 else 12,
		players = players or 4,
		bots = 12,
		alive = 0,
		isReady = isReady,
		hasYard = true,
		testing = testing,
		powerLimit = powerLimit,
		problem = problem,
		mates = "",
		winner = "",
		practiceShield = 0,
		bank = 0,
		xp = 0,
		news = "",
	}
end
local function said(state: HudText.State): string
	return HudText.format(state)
end
-- The FIGHT plate says who waits and whether you are queued, so the top of the screen says none of it twice.
local function saysNoQueue(text: string)
	for _, words in { "players", "bots", "queued", "Queued", "Press FIGHT", "test drive", "ready" } do
		assert(not string.find(text, words, 1, true), `The hangar's lines still say "{words}":\n{text}`)
	end
end
local waiting = said(inYard(false, 0))
assert(HudText.firstLine(waiting) == "Starts in 0:12", waiting)
saysNoQueue(waiting)
local driving = inYard(true, 0)
driving.testing, driving.mates = true, "Danny"
saysNoQueue(said(driving))
assert(string.find(said(inYard(false, 2500)), "Take parts off: 2,500 Power at most", 1, true))
assert(not string.find(said(inYard(true, 0, 1, "Your mech isn't ready")), "isn't ready", 1, true))
-- With nobody queued there is no clock to read.
assert(HudText.firstLine(said(inYard(false, 0, 0))) == "No match starting yet")

-- What the plate of a queued player says, as in the frame "Queued": the clock, to the match, who is in.
local plate = assert(HudText.waiting(inYard(true, 0)))
assert(plate.clock == "0:12" and plate.title == "To the match" and plate.detail == "4 pilots, 12 bots")
local one = inYard(true, 0, 1)
one.bots = 1
assert(assert(HudText.waiting(one)).detail == "1 pilot, 1 bot")
local running = inYard(true, 0)
running.phase, running.timeLeft = "Fight", 130
plate = assert(HudText.waiting(running))
assert(plate.clock == nil and plate.title == "Queued" and plate.detail == "This match ends in 2:10 at most")
running.phase = "End"
assert(assert(HudText.waiting(running)).title == "Queued for the next match")
local none = inYard(true, 0)
none.timeLeft = 0
assert(assert(HudText.waiting(none)).clock == nil and assert(HudText.waiting(none)).title == "Preparing the arena")
assert(HudText.waiting(inYard(false, 0)) == nil)

-- FIGHT on the builder's bar: the word, or the clock of a queued player. Not on a map without a yard, and not in a first
-- fight before its last step.
local onBar = assert(HudText.barFight(inYard(false, 0), true, nil))
assert(not onBar.isQueued and onBar.clock == nil)
onBar = assert(HudText.barFight(inYard(true, 0), true, "Airlock"))
assert(onBar.isQueued and onBar.clock == "0:12")
running.phase = "Fight"
assert(
	assert(HudText.barFight(running, true, nil)).clock == nil,
	"The end of someone else's match looks like the start"
)
assert(HudText.barFight(inYard(false, 0), true, "Build") == nil, "A first fight is left for a match")
assert(HudText.barFight(inYard(false, 0), false, nil) == nil, "FIGHT shows before the save is there")
local old = inYard(false, 0)
old.hasYard = false
assert(HudText.barFight(old, true, nil) == nil, "A map without a yard has a FIGHT button")

-- Queued with the players of all servers, the clock counts down to when the match is made at the latest. This server's
-- own match says nothing about it.
local function searching(left: number): HudText.State
	local state = inYard(true, 0, 0)
	state.searchLeft = left
	return state
end
for _, phase in { "Break", "Fight", "End" } do
	local state = searching(17.2)
	state.phase, state.timeLeft = phase, 200
	local found = assert(HudText.waiting(state))
	assert(
		found.clock == "0:18" and found.title == "To the match" and found.detail == "Players from all servers",
		phase
	)
	local bar = assert(HudText.barFight(state, true, nil))
	assert(bar.isQueued and bar.clock == "0:18", phase)
	local after = HudText.again(true, nil, 90, state)
	assert(after.clock == "0:18" and after.title == "To the match" and after.sub == "Players from all servers", phase)
	state.searchLeft = 0
	found = assert(HudText.waiting(state))
	assert(found.clock == nil and found.title == "Finding your match", phase)
	assert(found.detail == "Players from all servers")
	bar = assert(HudText.barFight(state, true, nil))
	assert(bar.isQueued and bar.clock == nil, phase)
	after = HudText.again(true, nil, 90, state)
	assert(after.clock == nil and after.title == "Finding your match" and after.sub == "Players from all servers")
end
assert(assert(HudText.waiting(searching(-3))).clock == nil, "A clock below zero")
assert(HudText.firstLine(said(searching(12))) == "To the match in 0:12", said(searching(12)))
assert(HudText.firstLine(said(searching(0))) == "Finding your match")
local left = searching(12)
left.isReady = false
assert(HudText.waiting(left) == nil and HudText.again(false, nil, 0, left).title == "")

-- Who comes along.
assert(HudText.comes("") == nil)
assert(HudText.comes("Danny") == "Danny comes with you")
assert(HudText.comes("Danny, Kim") == "Danny and Kim come with you")
assert(HudText.comes("Ana, Danny, Kim") == "Ana, Danny and Kim come with you")

-- When the FIGHT plate shows: in a map with a yard, but not in a player's first fight before its last step, not while
-- they fight in a match, and not while something else has the screen.
-- A save that is still loading has no level and no Scrap to show yet.
assert(HudText.showsProgress(true, true))
assert(not HudText.showsProgress(false, true), "Level 1 and no Scrap show before the save is there")
assert(not HudText.showsProgress(true, false))

local function shows(change: (HudText.FightFacts) -> ()): boolean
	local facts: HudText.FightFacts = { hasYard = true, loaded = true, inMatch = false, covered = false }
	change(facts)
	return HudText.showsFight(facts)
end
assert(shows(function() end))
assert(shows(function(facts)
	facts.lesson = "Airlock"
end))
for _, lesson in { "Walk", "Aim", "Break", "Crate" } do
	assert(not shows(function(facts)
		facts.lesson = lesson
	end), `FIGHT shows during the step {lesson} of the first fight`)
end
for _, change in
	{
		function(facts: HudText.FightFacts)
			facts.hasYard = false
		end,
		function(facts: HudText.FightFacts)
			facts.loaded = false
		end,
		function(facts: HudText.FightFacts)
			facts.inMatch = true
		end,
		function(facts: HudText.FightFacts)
			facts.covered = true
		end,
	}
do
	assert(not shows(change))
end

-- What a queued player reads.
local queued = inYard(true, 0)
assert(HudText.queued(queued) == "Starts in 0:12\n4 players and 12 bots")
queued.players, queued.bots = 1, 1
assert(HudText.queued(queued) == "Starts in 0:12\n1 player and 1 bot")
queued.phase, queued.timeLeft = "Fight", 130
assert(HudText.queued(queued) == "Queued. This match ends in 2:10 at most")
queued.phase = "End"
assert(HudText.queued(queued) == "Queued for the next match")
assert(HudText.queued(inYard(false, 0)) == nil)
assert(show("Launch", 15, true, 0) == "Reaching the arena in 0:15")
assert(show("Fight", 360, true, 2) == "Time left 6:00\n2 squads alive")
assert(show("Fight", 60, true, 1) == "Time left 1:00\n1 squad alive")
local fighter: HudText.Fighter = { score = 620, dealt = 120, powerLeft = 0.62, shield = 0 }
local fight = show("Fight", 60, true, 2, fighter)
assert(fight == "Time left 1:00\n2 squads alive\nScore 620   Damage 120\nPower 62%, explodes at 25%")
fighter = { score = 0, dealt = 0, powerLeft = 0.251, shield = 75 }
fight = show("Fight", 60, true, 2, fighter)
assert(string.find(fight, "Power 26%,", 1, true), "It can't show 25% while the mech still works")
assert(string.find(fight, "explodes at 25%\nShield 75", 1, true))
local finish = show("End", 5, true, 1)
local feat = "Last One Standing! You got Subwoofer"
local loot = `You earned 110 Scrap and 220 XP\nNew crate: Warden Crate\n{feat}\nLevel 2: Rustbox, a Rivet Gun`
assert(finish == `Match over\nDana wins\n{loot}`)
assert(show("End", 5, false, 0) == "Match over\nNobody won")
assert(HudText.firstLine(pause) == "Starts in 0:12" and HudText.firstLine("") == "")
-- With everyone queued fast, the time is up before the arena has found places for the lifts (DESIGN.md: the launch waits
-- for them). A clock that stands at 0:00 for seconds looks stuck, so the line says what goes on.
assert(HudText.firstLine(show("Break", 0, true, 0)) == "Preparing the arena")
assert(HudText.firstLine(show("Break", 1, true, 0)) == "Starts in 0:01")
assert(HudText.firstLine(show("Fight", 0, true, 2)) == "Time left 0:00")

-- With nobody queued, a new player reads that nothing starts yet, and big numbers stay readable.
local nobody: HudText.State = {
	phase = "Break",
	timeLeft = 0,
	players = 0,
	bots = 0,
	alive = 0,
	isReady = false,
	powerLimit = 0,
	mates = "",
	winner = "",
	practiceShield = 0,
	bank = 10000000,
	xp = 0,
	news = "",
}
assert(string.find(HudText.format(nobody), "Your Scrap: 10,000,000", 1, true), "Big numbers need separators")
assert(HudText.compact(nobody) == "No match starting yet")

-- Small screens keep only what matters there. News that the full text leaves out stays out.
local small: HudText.State = {
	phase = "Break",
	timeLeft = 155,
	players = 5,
	bots = 11,
	alive = 0,
	isReady = false,
	powerLimit = 0,
	mates = "Lee",
	winner = "",
	fighter = nil,
	practiceShield = 450,
	earned = nil,
	bank = 340,
	xp = 300,
	news = "",
}
assert(HudText.compact(small) == "Starts in 2:35\nShield 450")
small.practiceShield, small.news = 0, "You finished #2"
assert(HudText.compact(small) == "Starts in 2:35\nYou finished #2")
small.powerLimit = 2500
assert(HudText.compact(small) == "Starts in 2:35\nTake parts off: 2,500 Power at most\nYou finished #2")
small.phase = "Launch"
assert(HudText.compact(small) == "Reaching the arena in 2:35", "The limit only matters while squads get ready")
assert(HudText.shortWinner("Dana + Lee + Kim") == "Dana's squad")
assert(HudText.shortWinner("Dana") == "Dana" and HudText.shortWinner("") == "")
small.phase = "End"
assert(HudText.compact(small) == "Match over\nNobody won")
small.winner, small.practiceShield = "Dana", 450
small.earned = {
	scrap = 1600,
	xp = 220,
	crates = { "Rustbox" },
	feats = { "Wins1", "Kills1" },
	contracts = { "Kills3" },
	matchRewards = { 5 },
}
local short = "Match over, shield 450\nDana wins\nYou earned 1600 Scrap and 220 XP\n"
	.. "New: Rustbox, 2 awards, 1 contract done, 1 match reward, 1 level"
-- The match results name a crate (docs/DESIGN.md, "The first fight" and "Contracts"). On 2026-12-25 they only counted it.
assert(HudText.compact(small) == short, HudText.compact(small))
small.earned.crates = { "Rustbox", "Rustbox" }
assert(string.find(HudText.compact(small), "New: Rustbox x2, 2 awards", 1, true), "Two crates of a kind aren't counted")
small.earned.crates = { "Rustbox" }
-- The card after the player's mech is destroyed names what they got.
assert(HudText.gains(small.earned) == "800 Scrap, Rustbox and 2 more", HudText.gains(small.earned))
local rewardLine = false
for _, line in HudText.lines(small) do
	rewardLine = rewardLine or (line.text == "Match reward for 5 today: 800 Scrap" and line.tone == "Prize")
end
assert(rewardLine, "The results name the match reward and what it gave")
small.earned = { scrap = 800, xp = 0, crates = {}, feats = {}, contracts = {}, matchRewards = {}, overtime = 400 }
local withOvertime = HudText.results(small)
small.earned.friends = 160
local withFriends = HudText.results(small)
assert(withFriends and string.find(withFriends.news, "Friends (+160 Scrap)", 1, true), "The friend bonus isn't named")
assert(withOvertime and string.find(withOvertime.news, "Overtime (+400 Scrap)", 1, true), "Overtime isn't named")
small.earned = { scrap = 800, xp = 0, crates = {}, feats = {}, contracts = {}, matchRewards = {} }
assert(HudText.gains(small.earned) == "")
assert(HudText.compact(small) == "Match over, shield 450\nDana wins\nYou earned 800 Scrap and 0 XP")

-- The HUD colors each line and draws bars from the same lines, so they have to say how they should look.
local function find(lines: { HudText.Line }, start: string): HudText.Line
	for _, line in lines do
		if string.sub(line.text, 1, #start) == start then
			return line
		end
	end
	error(`No line starts with "{start}"`)
end
small.phase, small.earned, small.winner, small.practiceShield, small.powerLimit = "Break", nil, "", 0, 2500
small.news = "You finished #2\nYou got a Warden Crate"
local waiting = HudText.lines(small)
assert(waiting[1].text == "Starts in 2:35" and waiting[1].tone == "Plain")
assert(find(waiting, "Your squad is not").tone == "Warn" and find(waiting, "Take parts off").tone == "Bad")
assert(find(waiting, "You finished").tone == "Prize" and find(waiting, "You got a Warden").tone == "Prize")
assert(find(waiting, "Your Scrap").tone == "Scrap" and find(waiting, "Next:").tone == "Quiet")
assert(find(waiting, "Level 2").bar == 0.4, "100 of 250 XP is two fifths of the bar")
-- Where the level and the Scrap have their own place at the top right, the lines leave them out, but not what comes next.
small.showsLevel = true
local beside = HudText.lines(small)
assert(#beside == #waiting - 2 and find(beside, "Next:").tone == "Quiet")
for _, line in beside do
	assert(not string.find(line.text, "Your Scrap", 1, true) and not string.find(line.text, "Level", 1, true))
end
small.showsLevel = nil
local level, share, words = HudText.level(small.xp)
assert(level == 2 and share == 0.4 and words == "100 / 250")
small.isReady = true
assert(find(HudText.lines(small), "Your squad is").tone == "Good")
for _, line in waiting do
	assert(not string.find(line.text, "\n", 1, true), "A line of the HUD had a line break in it")
end

small.phase = "Fight"
small.fighter = { score = 0, dealt = 0, powerLeft = 0.62, shield = 75 }
local fighting = HudText.lines(small)
local powerLine = find(fighting, "Power 62%")
assert(powerLine.bar == 0.62 and powerLine.mark == 0.25 and powerLine.tone == "Good")
assert(find(fighting, "Shield 75").tone == "Shield")
small.fighter = { score = 0, dealt = 0, powerLeft = 0.5, shield = 0 }
assert(find(HudText.lines(small), "Power 50%").tone == "Warn")
small.fighter = { score = 0, dealt = 0, powerLeft = 0.3, shield = 0 }
assert(find(HudText.lines(small), "Power 30%").tone == "Bad")

-- The lines and the plain text never disagree.
small.practiceShield = 450
local texts: { string } = {}
for at, line in HudText.lines(small) do
	texts[at] = line.text
end
assert(table.concat(texts, "\n") == HudText.format(small))
small.phase, small.fighter = "Break", nil
local few = HudText.compactLines(small)
assert(#few == 5 and few[2].tone == "Bad" and few[3].tone == "Prize" and few[5].tone == "Shield")
texts = {}
for at, line in few do
	texts[at] = line.text
end
assert(table.concat(texts, "\n") == HudText.compact(small))
assert(#HudText.lines({
	phase = "",
	timeLeft = 0,
	players = 0,
	bots = 0,
	alive = 0,
	isReady = false,
	powerLimit = 0,
	mates = "",
	winner = "",
	fighter = nil,
	practiceShield = 0,
	earned = nil,
	bank = 0,
	xp = 0,
	news = "",
}) == 0)

-- The ability counts down and then says that it is ready, in a fight and on a small screen. Match results leave it out.
small.phase, small.practiceShield, small.powerLimit, small.news = "Fight", 0, 0, ""
small.ability = { label = "Blink", wait = 7 }
assert(find(HudText.lines(small), "Blink").text == "Blink in 7 s")
small.ability = { label = "EMP", wait = 0 }
assert(find(HudText.lines(small), "EMP").text == "EMP ready")
assert(find(HudText.compactLines(small), "EMP").tone == "Good")
small.phase = "End"
assert(not string.find(HudText.compact(small), "EMP", 1, true))
-- A cloak that is on says how long it still lasts instead, also on a phone.
small.phase = "Fight"
small.ability = { label = "Cloak", wait = 0, on = 12 }
assert(find(HudText.lines(small), "Cloak").text == "Cloaked, 12 s")
assert(find(HudText.compactLines(small), "Cloak").text == "Cloaked, 12 s")
small.ability = { label = "Cloak", wait = 9 }
assert(find(HudText.lines(small), "Cloak").text == "Cloak in 9 s")
small.phase, small.ability = "Break", nil

-- A first fight shows its prompt under the time to the next match, because a player may ignore it and go fight.
small.phase, small.timeLeft = "Break", 155
local queuedPlayers = small.players
small.players = 1
local guided, hasTime = HudText.guideLines(small, "Walk")
assert(#guided == 2 and guided[1].text == "Starts in 2:35" and guided[2].text == "Walk" and hasTime)
-- While nobody waits for a match, "No match starting yet" stood over the first prompt of the game in much bigger letters.
small.players = 0
guided, hasTime = HudText.guideLines(small, "Walk")
assert(#guided == 1 and guided[1].text == "Walk" and not hasTime, "Something stands over a new player's first prompt")
small.players = 1
-- The mouse steers the mech, so without this line nobody on a keyboard can click SKIP.
small.holdsMouse = true
guided = HudText.guideLines(small, "Walk")
assert(#guided == 3 and string.find(guided[3].text, "Left Alt", 1, true), "Nothing says how to click SKIP")
small.holdsMouse = false
-- The guide's last step sends a new player into an airlock, so they have to learn why a taken one doesn't count.
small.airlockTaken, small.isReady = true, false
guided = HudText.guideLines(small, "Walk into an airlock")
assert(#guided == 3 and guided[2].text == "Walk into an airlock" and guided[3].text == "Airlock taken, use another")
assert(string.find(HudText.compact(small), "Airlock taken", 1, true), "A phone with little room has to say it too")
small.airlockTaken, small.players = nil, queuedPlayers
-- The Power panel never shows the 25% limit while the mech still runs: a hair above it shows 26%.
assert(select(1, HudText.power(0.2501)) == 26, "Power just above the limit rounds up")
assert(select(1, HudText.power(1)) == 100 and select(1, HudText.power(0.5)) == 50)
-- A save that loads slowly is said after about 3 seconds, and not once it is there.
assert(not HudText.saveNotice(1, 0), "A normal load needs no words")
local slow = HudText.saveNotice(4, 0)
assert(slow and slow.text == "Your mech and parts are still loading.")
assert(not HudText.saveNotice(nil, 0))
-- Roblox stops a mech until the ground around it has loaded. A blink of that needs no words, half a second does.
assert(not HudText.loadNotice(nil) and not HudText.loadNotice(0.3), "Every short stop gets a line")
local still = HudText.loadNotice(0.6)
assert(still and string.find(still.text, "loading", 1, true), "Nobody says why the mech stands still")
-- Lots of Power left is good news, and little is danger, like the Power line.
assert(select(2, HudText.power(0.9)) == "Good" and select(2, HudText.power(0.3)) == "Bad")
-- In Teams the mechs left are at the top of a fighter's screen, and the line has the score, which decides at the end.
do
	local state = inYard(false, 0)
	state.phase, state.timeLeft, state.teams, state.squad = "Fight", 90, true, 2002
	local function mech(team: number, alive: boolean)
		return { squad = team, id = 0, score = 600, dealt = 0, alive = alive, name = "b" }
	end
	state.board = { mech(2001, true), mech(2001, true), mech(2001, false), mech(2002, true), mech(2002, false) }
	local function second(): string
		return HudText.lines(state)[2].text
	end
	assert(second() == "Team score 1,200 to 1,800", second())
	state.squad = nil
	assert(second() == "Mechs left: Team 1 has 2, Team 2 has 1", second())
	-- The team's score is in the line above, so this one is the pilot's own. The numbers come from the frame of the fight.
	state.fighter = HudText.fighter({ InMatch = true, Score = 340, SquadScore = 2132, Dealt = 2300, PowerLeft = 1 })
	local own = HudText.lines(state)[3].text
	assert(own == "Score 340   Damage 2,300", own)
	assert(not HudText.fighter({ Score = 340 }), "A mech outside a match counts as a fighter")
end

-- The results card. Every number here comes from frames 04 and 05 or the design doc, not from the code.
do
	local Scoreboard = require("../src/shared/Scoreboard")
	-- A squad of two, "me" and a mate, and seven other squads. `scores` are those squads' scores, and `standing` says
	-- which of them still have a mech.
	local function board(scores: { number }, standing: { boolean }): { Scoreboard.Row }
		local rows: { Scoreboard.Row } = {
			{ squad = 1, id = 7, score = 200, dealt = 0, alive = false, name = "me" },
			{ squad = 1, id = 8, score = 100, dealt = 0, alive = false, name = "mate" },
		}
		for at, score in scores do
			local squad = at + 1
			table.insert(
				rows,
				{ squad = squad, id = 0, score = score, dealt = 0, alive = standing[at] == true, name = "b" }
			)
		end
		return rows
	end
	-- Four squads beat 300 points and three don't: the squad came 5th of 8.
	local fifth = board({ 900, 800, 700, 600, 50, 40, 30 }, { true })
	local base: HudText.State = {
		phase = "End",
		timeLeft = 8,
		players = 0,
		bots = 0,
		alive = 0,
		isReady = false,
		powerLimit = 0,
		mates = "",
		winner = "Kestrel",
		practiceShield = 0,
		earned = {
			scrap = 1240,
			xp = 300,
			crates = {},
			feats = {},
			contracts = {},
			matchRewards = {},
			best = { id = "damage", value = 2140, note = "Most in the match" },
			stats = { kills = 1, parts = 6, damage = 2140, survived = 192 },
		},
		bank = 7640,
		xp = 3260,
		news = "",
		won = false,
		board = fifth,
		squad = 1,
		goal = "RiotMissile",
	}
	local function results(): HudText.Results
		return assert(HudText.results(base), "A finished match has a results card")
	end
	local function small(of: HudText.Results): string
		local parts: { string } = {}
		for _, number in of.small do
			table.insert(parts, `{number.value} {number.label}`)
		end
		return table.concat(parts, ", ")
	end

	local lost = results()
	assert(lost.title == "DEFEAT" and not lost.won, "A loss isn't a victory")
	assert(lost.line == "Your squad came 5th of 8", lost.line)
	assert(lost.note == "Most in the match" and lost.big == "2,140" and lost.unit == "Damage")
	assert(small(lost) == "1 Destroyed, 6 Parts shot off, 3:12 Alive", small(lost))
	assert(lost.scrap == 1240 and lost.xp == 300 and lost.news == "")
	local goal = assert(lost.goal, "A goal shows its bar")
	assert(goal.name == "Ballista" or goal.name ~= "", goal.name)
	assert(goal.have == "7,640" and goal.price == "8,000", `{goal.have} / {goal.price}`)
	assert(goal.words == "360 Scrap to go, about 1 good fight", goal.words)
	assert(math.abs(goal.from - 6400 / 8000) < 1e-6 and math.abs(goal.share - 7640 / 8000) < 1e-6)

	-- A win, with the longest hit as the best stat.
	base.won, base.winner = true, "me + mate"
	local earned = assert(base.earned)
	earned.best = { id = "longest", value = 612, note = "Your best yet" }
	earned.stats = { kills = 3, parts = 9, damage = 1870, survived = 250 }
	local won = results()
	assert(won.title == "VICTORY" and won.won and won.line == "Your squad won", `{won.title} {won.line}`)
	assert(won.note == "Your best yet" and won.big == "612" and won.unit == "Studs, longest hit")
	assert(small(won) == "3 Destroyed, 9 Parts shot off, 1,870 Damage", small(won))

	-- Nothing done: the place is the big thing, with no note, no empty line and no zeros.
	base.won, base.winner, base.goal = false, "Kestrel", nil
	earned.best, earned.stats = nil, { kills = 0, parts = 0, damage = 0, survived = 45 }
	local nothing = results()
	assert(nothing.note == nil and nothing.big == "5th" and nothing.unit == "of 8 squads", nothing.big)
	assert(nothing.line == "Kestrel wins", nothing.line)
	assert(small(nothing) == "0:45 Alive", small(nothing))
	assert(nothing.goal == nil, "Without a goal the Scrap line stands alone")

	-- Level 2 takes 200 XP, and each level after it 50 more: level 9 begins at 3,000 and level 10 at 3,600.
	base.xp = 3400
	earned.xp = 100
	local mid = results()
	assert(mid.level == 9 and mid.levelText == "400 / 600 XP", `{mid.level} {mid.levelText}`)
	assert(mid.levelLine == "200 XP to your Rustbox" and mid.crate == "Rustbox", mid.levelLine)
	assert(math.abs(mid.levelFrom - 0.5) < 1e-6 and math.abs(mid.levelShare - 2 / 3) < 1e-6)
	-- A new level says what it gave, and its bar is all new.
	base.xp, earned.xp = 3020, 300
	local up = results()
	assert(up.levelLine == "Level up! Rustbox" and up.crate == "Rustbox" and up.levelFrom == 0, up.levelLine)
	-- Level 20 begins at 12,350. It gives a Lockbox, a title and a border.
	base.xp = 12400
	local tenth = results()
	assert(
		tenth.level == 20 and tenth.levelLine == "Level up! Lockbox, title Salvager and a new border",
		tenth.levelLine
	)
	assert(tenth.crate == "Lockbox" and not string.find(tenth.news, "level", 1, true), "The level is said twice")

	-- What else the match gave is counted. A crate and a new pilot rank are named: 30 days played make a Veteran.
	earned.crates, earned.rank, earned.matchRewards = { "Lockbox" }, "Veteran", { 5 }
	local news = results().news
	assert(string.find(news, "Lockbox", 1, true) and string.find(news, "1 match reward", 1, true), news)
	assert(string.find(news, "Veteran", 1, true) and string.find(news, "1,600 Scrap", 1, true), news)
	-- Levels never end, so however much XP someone has, the bar shows the way to the next one.
	base.xp = 100000000
	local most = results()
	assert(most.levelShare >= 0 and most.levelShare < 1 and string.find(most.levelText, " XP", 1, true), most.levelText)

	-- Alone in the squad, the line talks to one pilot. Nobody winning isn't a defeat.
	earned.best = { id = "damage", value = 10, note = "3rd of 16" }
	base.board = { { squad = 1, id = 7, score = 0, dealt = 0, alive = false, name = "me" } }
	for squad = 2, 16 do
		table.insert(
			base.board :: { Scoreboard.Row },
			{ squad = squad, id = 0, score = if squad <= 5 then 10 else 0, dealt = 0, alive = false, name = "b" }
		)
	end
	assert(results().line == "You came 5th of 16", results().line)
	base.winner = ""
	assert(results().title == "MATCH OVER" and results().line == "Nobody won")

	-- A squad that still stands comes before a destroyed one with more points, because that one can't win.
	local place, squads = HudText.place(board({ 900, 10 }, { false, true }), 1, false)
	assert(place == 3 and squads == 3, `Place {place} of {squads}`)

	-- A team wins or loses together, and has no place.
	base.teams, base.squad = true, 2001
	base.board = {
		{ squad = 2001, id = 7, score = 0, dealt = 0, alive = false, name = "me" },
		{ squad = 2002, id = 8, score = 5, dealt = 0, alive = true, name = "b" },
	}
	base.won, base.winner = true, "Team 1"
	assert(results().title == "VICTORY" and results().line == "Your team won", results().line)
	base.won, base.winner = false, "Team 2"
	assert(results().title == "DEFEAT" and results().line == "The enemy team won", results().line)
	base.teams = nil

	-- Someone who only watched sees the winner, and nothing of their own.
	base.earned, base.winner = nil, "Kestrel"
	assert(HudText.results(base) == nil, "No card for a player who wasn't in the match")
	base.watching = true
	local watched = results()
	assert(watched.watched and watched.title == "MATCH OVER" and watched.line == "Kestrel wins" and watched.big == "")
	-- A trio's three names don't fit beside the title, so the line names the squad by its first pilot.
	base.winner = "Dana + Lee + Kim"
	assert(results().line == "Dana's squad wins", results().line)
	base.winner = "Kestrel"
	base.phase = "Fight"
	assert(HudText.results(base) == nil, "No card during a fight")

	-- A visitor goes back to their dock when the fight ends, and still gets the winner and the scores.
	local isWatched = HudText.watched(false, "Fight", true)
	base.phase, base.watching = "End", HudText.watched(isWatched, "End", false)
	assert(results().watched, "A visitor who was taken home gets no card")
	assert(not HudText.watched(true, "Fight", false), "Someone who took the headset off still counts as watching")
	assert(not HudText.watched(true, "Break", false), "Watching carries over to the next match")
	assert(not HudText.watched(false, "End", false), "Someone who never watched gets a card")

	-- FIGHT AGAIN: not queued, refused, waiting for the results to end, and counting down to the match.
	base.phase, base.timeLeft, base.players, base.bots = "End", 8, 4, 12
	assert(HudText.again(false, nil, 0, base).clock == nil)
	assert(HudText.again(false, "Your save is still loading", 0, base).problem == "Your save is still loading")
	local waiting = HudText.again(true, nil, 3, base)
	assert(waiting.clock == "0:03" and waiting.title == "Queued" and waiting.problem == nil)
	base.phase, base.timeLeft = "Break", 12
	local going = HudText.again(true, nil, 3, base)
	assert(going.clock == "0:12" and going.title == "To the match" and going.sub == "4 pilots, 12 bots", going.sub)
end
-- The mouse steers a mech, so its pilot has to know how to click a button in the hangar. A fight has no buttons.
do
	local docked = table.clone(small)
	docked.phase, docked.holdsMouse = "Break", true
	assert(string.find(HudText.format(docked), "Left Alt", 1, true), "Nothing says how to get the cursor back")
	docked.phase = "Fight"
	assert(not string.find(HudText.format(docked), "Left Alt", 1, true), "The hint is in the way in a fight")
	docked.phase, docked.holdsMouse = "Break", false
	assert(not string.find(HudText.format(docked), "Left Alt", 1, true), "The hint shows with a free cursor")
end
-- A finished contract or achievement rings the reward sound once, several at once too, and never over a crate opening.
do
	local function match(feats: { string }, contracts: { string }): HudText.Earned
		return { scrap = 0, xp = 0, crates = {}, feats = feats, contracts = contracts, matchRewards = {} }
	end
	local rings, heard = HudText.chime(nil, 0, false)
	assert(not rings, "A sound before any match")
	rings, heard = HudText.chime(match({}, {}), heard, false)
	assert(not rings, "A sound for a match that finished nothing")
	local two = match({ "FirstKill" }, { "Damage" })
	rings, heard = HudText.chime(two, heard, false)
	assert(rings, "Finishing a contract and an achievement makes no sound")
	rings, heard = HudText.chime(two, heard, false)
	assert(not rings, "The sound plays again for the same ones")
	rings, heard = HudText.chime(match({ "FirstKill", "Wins1" }, { "Damage" }), heard, false)
	assert(rings, "The win finished one more, and it makes no sound")
	-- The next match starts, and finishes one while the player opens a crate.
	rings, heard = HudText.chime(nil, heard, false)
	rings, heard = HudText.chime(match({}, { "Damage" }), heard, true)
	assert(not rings, "The sound plays over the crate")
	rings, heard = HudText.chime(match({}, { "Damage" }), heard, false)
	assert(rings, "The sound is lost after the crate")
end

-- The card at the right of the hangar says what to do next, only between matches: the next first step, or else what the
-- next level gives.
local function tip(phase: string, step: any): (string?, string)
	return HudText.tip({
		phase = phase,
		timeLeft = 9,
		players = 5,
		bots = 11,
		alive = 0,
		isReady = false,
		powerLimit = 0,
		mates = "",
		winner = "",
		practiceShield = 0,
		bank = 340,
		xp = 300,
		news = "",
		nextStep = step,
	})
end
-- A hangar with a yard has no airlocks: the tip sends a new player to FIGHT.
do
	local FirstSteps = require("../src/shared/FirstSteps")
	local match = assert(FirstSteps.get("Match"))
	local step = { done = 1, name = match.name, how = match.how, yardHow = match.yardHow, reward = "500 Scrap" }
	local _, inYard = HudText.tip({
		phase = "Break",
		timeLeft = 9,
		players = 5,
		bots = 11,
		alive = 0,
		isReady = false,
		powerLimit = 0,
		mates = "",
		winner = "",
		practiceShield = 0,
		bank = 340,
		xp = 300,
		news = "",
		hasYard = true,
		nextStep = step,
	})
	assert(inYard == "Press FIGHT in the hangar for 500 Scrap", inYard)
end
local paint = { done = 2, name = "Paint your mech", how = "Paint it in the builder and save", reward = "300 Scrap" }
local title, detail = tip("Break", paint)
assert(title == "Paint your mech" and detail == "Paint it in the builder and save for 300 Scrap", detail)
title, detail = tip("Break", nil)
assert(title == "Reach level 3" and detail == "You get a Rustbox", detail)
assert(tip("Fight", paint) == nil, "The tip covers the view of a match")
-- In the last few seconds before the match SHOP and the builder are closed, so the queue doesn't offer them any more.
assert(string.find(HudText.meanwhile(false, false), "build and shop"))
assert(HudText.meanwhile(true, false) == HudText.TEST_ENDS)
assert(HudText.meanwhile(false, true) == "" and HudText.meanwhile(true, true) == "")
print("ok: HUD text for every phase")

-- A score of seven digits ran into "YOUR SQUAD" on a phone, so from a million it is short.
assert(HudText.score(999999) == "999,999" and HudText.score(2180) == "2,180" and HudText.score(0) == "0")
assert(HudText.score(1234567) == "1.23M")
