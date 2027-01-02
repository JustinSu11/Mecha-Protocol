-- Runs the real match loop with the real clock, ready check, pay and scores. Roblox and the world are stand-ins.
-- One broken player or mech must never stop the others, or the next match.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local localMatches = require("./lib/localMatches")

-- What breaks: a step, and the name of the one player it breaks for, or `true` for everyone.
local broken: { [string]: string | boolean } = {}
local players: { any } = {}
local mechs: { [any]: any } = {}
local paid: { [any]: number } = {}
local bays: { [any]: boolean } = {}
local warnings: { string } = {}
local launches = 0
local published: any = nil
-- What the screens were told while the arena was being changed.
local duringRebuild: { any } = {}
-- For whom the hangar loads before they get back there.
local loaded: { [any]: boolean } = {}
-- The phase on the screens while the last survivor came back to the hangar.
local whenDocked: any = nil

local function breaks(step: string, player: any?)
	local who = broken[step]
	if who == true or (player and who == player.DisplayName) then
		error(`broken {step}`)
	end
end

local function object(extra: any?): any
	local values: { [string]: any } = {}
	local value = extra or {}
	value.SetAttribute = function(_, key, new)
		values[key] = new
	end
	value.GetAttribute = function(_, key)
		return values[key]
	end
	return value
end

local function noop() end
local modules: any = {}
local services = {
	ReplicatedStorage = {
		Shared = {
			Achievements = require("../src/shared/Achievements"),
			BestStat = require("../src/shared/BestStat"),
			Brackets = require("../src/shared/Brackets"),
			BuildRules = {},
			FriendBonus = require("../src/shared/FriendBonus"),
			Levels = require("../src/shared/Levels"),
			Rewards = require("../src/shared/Rewards"),
			Scoreboard = require("../src/shared/Scoreboard"),
			Teams = require("../src/shared/Teams"),
			GameConfig = require("../src/shared/GameConfig"),
		},
	},
	Players = {
		GetPlayers = function()
			return table.clone(players)
		end,
		PlayerRemoving = { Connect = noop },
	},
}
local environment = {
	game = {
		GetService = function(_, name)
			return services[name]
		end,
	},
	workspace = object(),
	script = { Parent = modules },
	require = function(module)
		return module
	end,
	warn = function(message)
		table.insert(warnings, message)
	end,
	task = {
		wait = function(seconds)
			coroutine.yield()
			return seconds
		end,
		spawn = function(run, ...)
			assert(coroutine.resume(coroutine.create(run), ...))
		end,
	},
	Instance = {
		new = function()
			published = object()
			return published
		end,
	},
}
local function load(name: string): any
	return luau.load(fs.readFile(`src/server/{name}.luau`), { environment = environment })()
end

modules.ArenaLaunch = {
	isInYard = function()
		return false
	end,
	isAboard = function(airlock, mech)
		return mech.at == airlock
	end,
	isAtDoor = function()
		return false
	end,
	isSearching = function()
		return false
	end,
	timeLeft = function()
		return nil
	end,
	launch = function()
		launches += 1
	end,
}
-- The closing circle has its own test.
modules.ArenaStorm = { start = noop, step = noop, stop = noop }
modules.ArenaRotation = {
	prepareBreak = function()
		if published then
			table.insert(duringRebuild, published:GetAttribute("Phase"))
		end
		breaks("arena")
	end,
}
modules.BotSquads = {
	list = function()
		return {}
	end,
	board = function()
		breaks("bots")
		return {}
	end,
	gather = noop,
	ready = function()
		return 0
	end,
	arrived = function()
		return 0
	end,
	start = noop,
	clear = noop,
	remove = noop,
}
modules.Docks = {
	piloted = function(player)
		local mech = mechs[player]
		return if mech and mech.Parent then mech else nil
	end,
	homeOf = function()
		return nil
	end,
	dock = function(player)
		whenDocked = published and published:GetAttribute("Phase")
		breaks("dock", player)
		mechs[player] = nil
		bays[player] = true
	end,
	handOver = function(player)
		breaks("handOver", player)
	end,
	bringHome = noop,
	load = function(player)
		loaded[player] = true
	end,
	refreshSquad = noop,
}
modules.Funnels = setmetatable({}, {
	__index = function()
		return noop
	end,
})
modules.MechHealth = { newFight = noop }
modules.MoveGuard = { pause = noop }
modules.Dome = {
	ceiling = function()
		return 1800
	end,
}
modules.ClanHall = { addScore = noop }
modules.Showcase = { record = noop }
modules.RandomItemPolicy = {
	allows = function()
		return true
	end,
}
modules.ServerBoosts = {
	apply = function(payout)
		return payout
	end,
}
modules.FriendsHere = {
	count = function()
		return 0
	end,
}
-- What runs before the save of someone who leaves is stored.
local beforeLeaving: (any) -> () = noop
modules.PlayerData = {
	beforeLeaving = function(run)
		beforeLeaving = run
	end,
	get = function()
		return { xp = 1000, feats = {}, builds = { {} }, selected = 1 }
	end,
	isVisiting = function()
		return false
	end,
	earn = function(player, scrap)
		breaks("earn", player)
		paid[player] = (paid[player] or 0) + scrap
	end,
	useOvertime = function()
		return 0
	end,
	recordBests = function() end,
	recordFeats = function()
		return {}
	end,
	recordContracts = function()
		return {}
	end,
	recordMatchRewards = function()
		return {}
	end,
	countDay = function()
		return ""
	end,
	finishFirstMatch = function()
		return {}
	end,
	finishFight = function()
		return {}
	end,
}
modules.TryDrive = {
	isOn = function(player: any)
		return player:GetAttribute("Trying") ~= nil
	end,
}
modules.Squads = {
	of = function(player)
		return player.UserId
	end,
	count = function()
		return #players
	end,
	mates = function(player)
		breaks("mates", player)
		return ""
	end,
	regroup = function()
		return {}
	end,
}
localMatches(modules)
modules.BotPlan = load("BotPlan")
modules.ReadyCheck = load("ReadyCheck")
modules.Standings = load("Standings")
modules.Queue = load("Queue")
modules.MatchClock = load("MatchClock")
modules.Fights = load("Fights")
modules.MatchPay = load("MatchPay")
local Match = load("Match")

local airlocks = {}
for index = 1, 4 do
	airlocks[index] = object({
		Name = `Airlock{index}`,
		IsA = function()
			return true
		end,
	})
end
local folder = {
	GetChildren = function()
		return airlocks
	end,
}
local ring = {
	FindFirstChild = function()
		return folder
	end,
}
local yard = object({
	FindFirstChild = function()
		return ring
	end,
})

for index, name in { "Ada", "Bea", "Cal" } do
	players[index] = object({ UserId = index, DisplayName = name, Parent = true })
end
local ada, bea, cal = players[1], players[2], players[3]

local server = coroutine.create(function()
	Match.run(yard, 2, "Solo")
end)
-- One update of the server, a quarter of a second.
local function tick()
	local ok, problem = coroutine.resume(server)
	assert(ok and coroutine.status(server) == "suspended", `The match loop stopped for good: {problem}`)
end
local function runUntil(phase: string)
	for _ = 1, 4000 do
		tick()
		if published:GetAttribute("Phase") == phase then
			return
		end
	end
	error(`The match never reached {phase}, it is stuck in {published:GetAttribute("Phase")}`)
end

-- Everyone drives into an airlock of their own and launches.
local function launch()
	table.clear(paid)
	table.clear(bays)
	table.clear(warnings)
	for index, player in players do
		local mech = object({ Parent = true, at = airlocks[index] })
		mech:SetAttribute("Power", 2000)
		mechs[player] = mech
	end
	Match.command("skip")
	runUntil("Launch")
end

-- A fight in which everyone deals damage, so everyone has pay coming.
local function fight()
	runUntil("Fight")
	for _, player in players do
		local mech = mechs[player]
		if mech then
			modules.Fights.record(mech, object(), 500, "Shot", 2000)
		end
	end
end

local function warned(text: string)
	local all = table.concat(warnings, "\n")
	assert(string.find(all, text, 1, true), `The log doesn't say {text}: {all}`)
	assert(string.find(all, "stack traceback", 1, true) or string.find(all, "matchLoop", 1, true), "No traceback")
end

tick()

-- Paying one player fails when they are destroyed. The others are paid at the end, and the next match runs.
broken = { earn = "Bea" }
launch()
fight()
mechs[bea].Parent = nil
tick()
tick()
warned("broken earn")
Match.command("end")
runUntil("End")
assert(paid[ada] and paid[cal], "The others weren't paid")
assert(bays[ada] and bays[cal], "The survivors are still in the arena")
runUntil("Break")

-- Paying one survivor fails at the end, whoever comes first.
for _, name in { "Ada", "Bea", "Cal" } do
	broken = { earn = name }
	launch()
	fight()
	Match.command("end")
	runUntil("End")
	for _, player in players do
		assert(player.DisplayName == name or paid[player], `{player.DisplayName} wasn't paid after {name}'s pay failed`)
	end
	runUntil("Break")
end

-- One mech can't be handed over at the start, or docked at the end. The others still fight and get home.
for _, step in { "handOver", "dock" } do
	broken = { [step] = "Bea" }
	launch()
	fight()
	assert(mechs[ada]:GetAttribute("Armed") and mechs[cal]:GetAttribute("Armed"), `A broken {step} disarmed the others`)
	Match.command("end")
	runUntil("End")
	assert(bays[ada] and bays[cal], `A broken {step} left others in the arena`)
	warned(`broken {step}`)
	runUntil("Break")
end

-- Someone who drops out in the middle of a fight gets what they earned until then: 100 for 500 damage and 250 for the kill,
-- as the design doc says, and no win bonus. The moment they lived adds next to nothing. The end of the match doesn't pay
-- them again.
broken = {}
launch()
beforeLeaving(cal)
assert(paid[cal] == nil, "Someone who left during the launch was paid")
fight()
beforeLeaving(cal)
beforeLeaving(cal)
local dropped = paid[cal]
assert(dropped >= 350 and dropped <= 360, `Someone who dropped out got {dropped} Scrap`)
cal.Parent, mechs[cal].Parent = nil, nil
table.remove(players, 3)
tick()
Match.command("end")
runUntil("End")
assert(paid[cal] == dropped and paid[ada] and paid[bea], `Paid {paid[cal]} after they left`)
local before = paid[ada]
beforeLeaving(ada)
runUntil("Break")
beforeLeaving(ada)
assert(paid[ada] == before, `Leaving after the match paid once more: {paid[ada]}`)
cal.Parent = true
table.insert(players, cal)

-- The hangar is far from an arena and not loaded on a survivor's device. Until 2026-12-25 it only started to load once they
-- were back, and Roblox put a box over the results meanwhile. It loads in the last seconds of the fight, not earlier.
broken = {}
launch()
fight()
for _ = 1, 40 do
	tick()
end
assert(next(loaded) == nil, "The hangar loads in the middle of a fight")
local ahead = 0
for _ = 1, 4000 do
	tick()
	if published:GetAttribute("Phase") == "End" then
		break
	end
	ahead += if loaded[ada] and loaded[bea] and loaded[cal] then 0.25 else 0
end
assert(ahead >= 2, `The hangar had {ahead} seconds to load for the survivors when the time ran out`)
runUntil("Break")
table.clear(loaded)
launch()
fight()
mechs[ada].Parent, mechs[bea].Parent = nil, nil
tick()
tick()
assert(loaded[cal], "The hangar doesn't load for the winner while they see the last mech explode")
runUntil("Break")

-- What the HUD shows about one player fails. The match goes on.
broken = { mates = "Ada" }
launch()
fight()
Match.command("end")
runUntil("End")
assert(cal:GetAttribute("Ready") == false, "The players after the broken one got no update")
runUntil("Break")

-- A launch that breaks halfway starts over and nobody stays locked in. So does a broken arena change.
broken = { bots = true }
launch()
tick()
runUntil("Break")
assert(bays[ada] and bays[bea] and bays[cal], "A failed launch left someone behind")
warned("broken bots")
broken = { arena = true }
launch()
fight()
Match.command("end")
runUntil("Break")

-- With everything fixed, the server still plays matches and pays everyone.
broken = {}
local before = launches
launch()
fight()
Match.command("end")
runUntil("End")
assert(launches == before + 1 and paid[ada] and paid[bea] and paid[cal], "The next match didn't work")
-- A paid survivor on foot while the fight still seems to run would get the card of a destroyed mech.
assert(whenDocked == "End", `The survivors come back while the screens still show {whenDocked}`)

-- Changing the arena takes a few seconds. The results close when their 10 seconds are up, not after it.
table.clear(duringRebuild)
launch()
fight()
Match.command("end")
runUntil("Break")
assert(duringRebuild[1] == "Break", `The screens still show {duringRebuild[1]} while the arena changes`)

print("ok: one broken player, mech or step never stops the match loop")
