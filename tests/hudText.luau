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
		isStarting = true,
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

<<<<<<< HEAD
local pause = show("Break", 12, false, 0)
local queue = "5 players and 11 bots\nPress FIGHT to play"
local progress = "Your Scrap: 340\nLevel 2, 100 of 250 XP\nNext: 2 x Bald Tire"
-- This map has airlocks, where a squad still gets ready by standing in one.
local squads = "5 players and 11 bots\nYour squad is not ready"
assert(pause == `Starts in 0:12\n{squads}\n{progress}`, pause)
local withLee = show("Break", 12, true, 3)
assert(string.find(withLee, "Your squad is ready\nSquad: you, Lee", 1, true), withLee)
assert(string.find(show("Break", 12, true, 4), "You finished #2", 1, true))
=======
local pause = show("Break", 155, false, 0)
local squads = "Drive into an airlock to join"
local waiting = "Waiting for more players\n5 of 8 squads ready\nYour squad is ready"
local progress = "Your Scrap: 340\nLevel 2, 100 of 250 XP\nNext: 2 x Bald Tire"
assert(pause == `Next match in 2:35\n{squads}\n{progress}`)
assert(show("Waiting", 0, true, 0) == waiting)
assert(show("Waiting", 0, true, 3) == `{waiting}\nSquad: you, Lee`)
assert(show("Waiting", 0, true, 4) == `{waiting}\nYou finished #2`)
>>>>>>> feat/yard-screens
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
<<<<<<< HEAD
assert(string.find(shutOut, "Starts in 0:09\n5 players and 11 bots\nAirlock taken, use another", 1, true), shutOut)
-- In a hangar with a yard the FIGHT button queues. The queued player reads the clock, and why they didn't go up.
local function inYard(isReady: boolean, powerLimit: number, players: number?, problem: string?): HudText.State
	return {
		phase = "Break",
		timeLeft = if players == 0 then 0 else 12,
		players = players or 4,
		bots = 12,
=======
assert(shutOut == "Launching in 0:09\nAirlock taken, use another", shutOut)
-- In a hangar with a yard, whoever isn't ready has to know how to join. A mech that is too powerful can't join that way.
local function inYard(isReady: boolean, powerLimit: number): string
	return HudText.format({
		phase = "Countdown",
		timeLeft = 9,
		ready = 5,
		needed = 4,
>>>>>>> feat/yard-screens
		alive = 0,
		isReady = isReady,
		hasYard = true,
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
<<<<<<< HEAD
local function said(state: HudText.State): string
	return HudText.format(state)
end
local waiting = said(inYard(false, 0))
assert(
	string.find(waiting, `Starts in 0:12\n{string.gsub(queue, "5 players and 11", "4 players and 12")}`, 1, true),
	waiting
)
assert(string.find(said(inYard(true, 0)), "You are queued", 1, true))
assert(
	not string.find(said(inYard(false, 2500)), "Press FIGHT", 1, true),
	"A mech that can't join is told to press FIGHT"
)
assert(string.find(said(inYard(false, 2500)), "Above the 2500 Power limit", 1, true))
assert(string.find(said(inYard(true, 0, 1, "Your mech isn't ready")), "Your mech isn't ready", 1, true))
-- With nobody queued there is no clock to read.
local nobody = said(inYard(false, 0, 0))
assert(HudText.firstLine(nobody) == "No match starting yet" and not string.find(nobody, "players", 1, true), nobody)

-- What a queued player reads.
local queued = inYard(true, 0)
assert(HudText.queued(queued) == "Starts in 0:12\n4 players and 12 bots")
queued.players, queued.bots = 1, 1
assert(HudText.queued(queued) == "Starts in 0:12\n1 player and 1 bot")
queued.phase, queued.timeLeft = "Fight", 130
assert(HudText.queued(queued) == "Queued. This match ends in 2:10 at most")
assert(string.find(said(queued), "Queued for the next match", 1, true))
queued.phase = "End"
assert(HudText.queued(queued) == "Queued for the next match")
assert(HudText.queued(inYard(false, 0)) == nil)
=======
assert(inYard(false, 0) == "Launching in 0:09\nDrive into the yard to join")
assert(inYard(true, 0) == "Launching in 0:09\nYour squad is ready")
assert(not string.find(inYard(false, 2500), "Drive into"), "A mech that can't join is told to drive into the yard")
-- Someone who is too strong can't join like that, so they read what to do instead.
local refused = "Take parts off: 2,500 Power at most"
assert(show("Countdown", 9, false, 6) == `Launching in 0:09\n{refused}`)
local practice = show("Waiting", 0, true, 5)
assert(practice == `{waiting}\nShield 162`)
assert(show("Countdown", 9, true, 0) == "Launching in 0:09\nYour squad is ready")
>>>>>>> feat/yard-screens
assert(show("Launch", 15, true, 0) == "Reaching the arena in 0:15")
assert(show("Fight", 360, true, 2) == "Time left 6:00\n2 squads alive")
assert(show("Fight", 60, true, 1) == "Time left 1:00\n1 squad alive")
local fighter: HudText.Fighter =
	{ score = 620, dealt = 120, powerLeft = 0.62, shield = 0, scrap = 12, repairing = false }
local fight = show("Fight", 60, true, 2, fighter)
assert(fight == "Time left 1:00\n2 squads alive\nScore 620   Damage 120\nPower 62%, explodes at 25%\nScrap 12")
fighter = { score = 0, dealt = 0, powerLeft = 0.251, shield = 75, scrap = 3, repairing = true }
fight = show("Fight", 60, true, 2, fighter)
assert(string.find(fight, "Power 26%,", 1, true), "It can't show 25% while the mech still works")
assert(string.find(fight, "explodes at 25%\nShield 75\nScrap 3, repairing", 1, true))
local finish = show("End", 5, true, 1)
local feat = "Last One Standing! You got Subwoofer"
local loot = `You earned 110 Scrap and 220 XP\nNew crate: Warden Crate\n{feat}\nLevel 2! You got Rivet Gun`
assert(finish == `Match over\nDana wins\n{loot}`)
assert(show("End", 5, false, 0) == "Match over\nNobody won")
assert(HudText.firstLine(pause) == "Starts in 0:12" and HudText.firstLine("") == "")
-- With everyone queued fast, the time is up before the arena has found places for the lifts (DESIGN.md: the launch waits
-- for them). A clock that stands at 0:00 for seconds looks stuck, so the line says what goes on.
assert(HudText.firstLine(show("Break", 0, true, 0)) == "Preparing the arena")
assert(HudText.firstLine(show("Break", 1, true, 0)) == "Starts in 0:01")
assert(HudText.firstLine(show("Fight", 0, true, 2)) == "Time left 0:00")

-- With nobody ready, nothing starts when the break runs out. Bots fill a match, so a new player reads what to do and
-- how long it then takes, not how many it waits for.
local nobody: HudText.State = {
	phase = "Break",
	timeLeft = 272,
	ready = 0,
	needed = 4,
	alive = 0,
	isReady = false,
	isStarting = false,
	waitIfReady = 10,
	powerLimit = 0,
	mates = "",
	winner = "",
	practiceShield = 0,
	bank = 10000000,
	xp = 0,
	news = "",
}
local call = "Drive into an airlock to fight\nStarts 10 s after you're in"
for _, phase in { "Break", "Waiting" } do
	nobody.phase = phase
	local said = HudText.format(nobody)
	assert(string.sub(said, 1, #call) == call, said)
	assert(not string.find(said, "4:32", 1, true) and not string.find(said, "needed", 1, true), said)
end
nobody.phase = "Break"
assert(string.find(HudText.format(nobody), "Your Scrap: 10,000,000", 1, true), "Big numbers need separators")
assert(HudText.compact(nobody) == "Drive into an airlock to fight")
-- Once ready, the real time shows.
nobody.isReady, nobody.isStarting, nobody.timeLeft = true, true, 10
assert(string.sub(HudText.format(nobody), 1, 38) == "Next match in 0:10\nYour squad is ready")
nobody.isReady, nobody.isStarting, nobody.powerLimit = false, false, 2500
local tooStrong = HudText.compact(nobody)
assert(tooStrong == "Too much Power to fight\nTake parts off: 2,500 Power at most", tooStrong)
-- The first fight's prompt sends them elsewhere, so the line above it doesn't send them to an airlock.
nobody.powerLimit = 0
local first = HudText.guideLines(nobody, "Walk")
assert(first[1].text == "Next match waits for you" and first[2].text == "Walk", first[1].text)

-- Small screens keep only what matters there. News that the full text leaves out stays out.
local small: HudText.State = {
	phase = "Break",
	timeLeft = 155,
	players = 5,
	bots = 11,
	alive = 0,
	isReady = false,
	isStarting = true,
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
<<<<<<< HEAD
assert(HudText.compact(small) == "Starts in 2:35\nAbove the 2500 Power limit\nYou finished #2")
=======
assert(HudText.compact(small) == `Next match in 2:35\n{refused}\nYou finished #2`)
>>>>>>> feat/yard-screens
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
	.. "New: 1 crate, 2 awards, 1 contract done, 1 match reward, 1 level"
assert(HudText.compact(small) == short)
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
assert(withFriends and string.find(withFriends.extras, "Friends (+160 Scrap)", 1, true), "The friend bonus isn't named")
assert(withOvertime and string.find(withOvertime.extras, "Overtime (+400 Scrap)", 1, true), "Overtime isn't named")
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
<<<<<<< HEAD
local waiting = HudText.lines(small)
assert(waiting[1].text == "Starts in 2:35" and waiting[1].tone == "Plain")
assert(find(waiting, "Your squad is not").tone == "Warn" and find(waiting, "Above the").tone == "Bad")
assert(find(waiting, "You finished").tone == "Prize" and find(waiting, "You got a Warden").tone == "Prize")
assert(find(waiting, "Your Scrap").tone == "Scrap" and find(waiting, "Next:").tone == "Quiet")
assert(find(waiting, "Level 2").bar == 0.4, "100 of 250 XP is two fifths of the bar")
=======
local listed = HudText.lines(small)
assert(listed[1].text == "Next match in 2:35" and listed[1].tone == "Plain")
assert(find(listed, "Take parts off").tone == "Bad")
assert(find(listed, "You finished").tone == "Prize" and find(listed, "You got a Warden").tone == "Prize")
assert(find(listed, "Your Scrap").tone == "Scrap" and find(listed, "Next:").tone == "Quiet")
assert(find(listed, "Level 2").bar == 0.4, "100 of 250 XP is two fifths of the bar")
>>>>>>> feat/yard-screens
-- Where the level and the Scrap have their own place at the top right, the lines leave them out, but not what comes next.
small.showsLevel = true
local beside = HudText.lines(small)
assert(#beside == #listed - 2 and find(beside, "Next:").tone == "Quiet")
for _, line in beside do
	assert(not string.find(line.text, "Your Scrap", 1, true) and not string.find(line.text, "Level", 1, true))
end
small.showsLevel = nil
local level, share, words = HudText.level(small.xp)
assert(level == 2 and share == 0.4 and words == "100 / 250")
small.isReady = true
assert(find(HudText.lines(small), "Your squad is").tone == "Good")
for _, line in listed do
	assert(not string.find(line.text, "\n", 1, true), "A line of the HUD had a line break in it")
end

small.phase = "Fight"
small.fighter = { score = 0, dealt = 0, powerLeft = 0.62, shield = 75, scrap = 3, repairing = false }
local fighting = HudText.lines(small)
local powerLine = find(fighting, "Power 62%")
assert(powerLine.bar == 0.62 and powerLine.mark == 0.25 and powerLine.tone == "Good")
assert(find(fighting, "Shield 75").tone == "Shield" and find(fighting, "Scrap 3").tone == "Scrap")
small.fighter = { score = 0, dealt = 0, powerLeft = 0.5, shield = 0, scrap = 3, repairing = false }
assert(find(HudText.lines(small), "Power 50%").tone == "Warn")
small.fighter = { score = 0, dealt = 0, powerLeft = 0.3, shield = 0, scrap = 3, repairing = false }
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
small.phase, small.ability = "Break", nil

-- A first fight shows its prompt under the time to the next match, because a player may ignore it and go fight.
small.phase, small.timeLeft = "Break", 155
local guided = HudText.guideLines(small, "Walk")
assert(#guided == 2 and guided[1].text == "Starts in 2:35" and guided[2].text == "Walk")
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
small.airlockTaken = nil
-- The Power panel never shows the 25% limit while the mech still runs: a hair above it shows 26%.
assert(select(1, HudText.power(0.2501)) == 26, "Power just above the limit rounds up")
assert(select(1, HudText.power(1)) == 100 and select(1, HudText.power(0.5)) == 50)
-- A save that loads slowly is said after about 3 seconds, and not once it is there.
assert(not HudText.saveNotice(1, 0), "A normal load needs no words")
local slow = HudText.saveNotice(4, 0)
assert(slow and slow.text == "Your mech and parts are still loading.")
assert(not HudText.saveNotice(nil, 0))
-- Lots of Power left is good news, and little is danger, like the Power line.
assert(select(2, HudText.power(0.9)) == "Good" and select(2, HudText.power(0.3)) == "Bad")
-- The results card: a win says so in big letters, and a loss names the winner.
do
	local base: HudText.State = {
		phase = "End",
		timeLeft = 10,
		players = 0,
		bots = 0,
		alive = 0,
		isReady = false,
		powerLimit = 0,
		mates = "",
		winner = "Kestrel",
		practiceShield = 0,
		earned = { scrap = 820, xp = 300, crates = { "Warlord" }, feats = {}, contracts = {}, matchRewards = {} },
		bank = 0,
		xp = 300,
		news = "",
		won = true,
	}
	local results = assert(HudText.results(base), "A finished match has a results card")
	assert(results.title == "VICTORY!" and results.won and results.scrap == 820 and results.xp == 300)
	assert(results.winner == "Kestrel wins" and string.sub(results.extras, 1, 7) == "1 crate", results.extras)
	-- The card names a new pilot rank and its Scrap: 30 days played make a Veteran, with 1,600 Scrap.
	assert(base.earned).rank = "Veteran"
	local ranked = assert(HudText.results(base)).extras
	assert(string.find(ranked, "Veteran", 1, true) and string.find(ranked, "1,600 Scrap", 1, true), ranked)
	-- The card shows "LEVEL 30" already, so at the highest level it isn't written a second time.
	local top = table.clone(base)
	top.xp = 100000000
	local most = assert(HudText.results(top))
	assert(most.levelShare == nil and not string.find(most.levelText, "Level", 1, true), most.levelText)
	base.won = false
	assert(assert(HudText.results(base)).title == "DEFEAT", "A loss isn't a victory")
	base.winner = ""
	assert(assert(HudText.results(base)).winner == "Nobody won")
	base.earned = nil
	assert(HudText.results(base) == nil, "No card for a player who wasn't in the match")
	base.phase = "Fight"
	assert(HudText.results(base) == nil, "No card during a fight")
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
		ready = 5,
		needed = 8,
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
local paint = { done = 2, name = "Paint your mech", how = "Paint it in the builder and save", reward = "300 Scrap" }
for _, phase in { "Break", "Waiting", "Countdown" } do
	local title, detail = tip(phase, paint)
	assert(title == "Paint your mech" and detail == "Paint it in the builder and save for 300 Scrap", detail)
	title, detail = tip(phase, nil)
	assert(title == "Reach level 3" and detail == "You get 2 x Bald Tire", detail)
end
assert(tip("Fight", paint) == nil, "The tip covers the view of a match")
print("ok: HUD text for every phase")
