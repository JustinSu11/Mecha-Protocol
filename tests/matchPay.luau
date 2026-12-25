--!strict
-- Plays matches with the real pay code. Players get paid when their mech is destroyed, and the win at the end.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Achievements = require("../src/shared/Achievements")
local BestStat = require("../src/shared/BestStat")
local FriendBonus = require("../src/shared/FriendBonus")
local Levels = require("../src/shared/Levels")
local Rewards = require("../src/shared/Rewards")

-- What a player's save got, added up over the match.
type Got = {
	scrap: number,
	xp: number,
	season: number,
	fights: number,
	wins: number,
	days: number,
	kills: number,
	damage: number,
}
local got: { [any]: Got } = {}
-- Each player's save keeps its feats here.
local feats: { [any]: { [string]: number } } = {}
local results: { string } = {}
-- Whose score went on which board, and who is an admin on a visit as a new player.
local boards: { string } = {}
local visitor: any = nil
local finished = 0
local boost = 1
local overtimeFights = 0
-- Who may not buy random items.
local restricted: any = nil
local friends = 0
-- The time in seconds, as the game reads it.
local now = 0
-- The XP every player starts the test with. Someone who has fought before has at least 200.
local held = 1000

local function newPlayer(name: string): any
	local values: { [string]: any } = {}
	local player = {
		UserId = name,
		SetAttribute = function(_, key, value)
			values[key] = value
		end,
		GetAttribute = function(_, key)
			return values[key]
		end,
	}
	got[player] = { scrap = 0, xp = 0, season = 0, fights = 0, wins = 0, days = 0, kills = 0, damage = 0 }
	return player
end

local function count(player: any, match: Achievements.Match)
	local counts: { [string]: number } = {}
	Achievements.count(counts, match)
	local save = got[player]
	save.fights += counts.Fights or 0
	save.wins += counts.Wins or 0
	save.kills += counts.Kills or 0
	save.damage += counts.Damage or 0
end

local modules = {
	ClanHall = {
		addScore = function(player)
			table.insert(boards, `clan {player.UserId}`)
		end,
	},
	Showcase = {
		record = function(player)
			table.insert(boards, `week {player.UserId}`)
		end,
	},
	ServerBoosts = {
		apply = function(payout)
			return { scrap = payout.scrap * boost, xp = payout.xp * boost }
		end,
	},
	FriendsHere = {
		count = function()
			return friends
		end,
	},
	Funnels = {
		result = function(player, won)
			table.insert(results, `{player.UserId} {won}`)
		end,
		finished = function()
			finished += 1
		end,
	},
	PlayerData = {
		isVisiting = function(player)
			return player == visitor
		end,
		get = function(player)
			feats[player] = feats[player] or {}
			return { xp = held + got[player].xp, feats = feats[player] }
		end,
		recordBests = function(player, mine)
			BestStat.keep(feats[player], mine)
		end,
		earn = function(player, scrap, xp, seasonOnly)
			got[player].scrap += scrap
			got[player].xp += xp
			got[player].season += xp + (seasonOnly or 0)
		end,
		useOvertime = function(_, scrap)
			if overtimeFights < 1 or scrap <= 0 then
				return 0
			end
			overtimeFights -= 1
			return scrap
		end,
		recordFeats = function(player, match)
			count(player, match)
			return if match.won then { "Wins1" } else { "FirstKill" }
		end,
		recordContracts = function()
			return {}
		end,
		recordMatchRewards = function()
			return {}
		end,
		countDay = function(player)
			got[player].days += 1
			return ""
		end,
		finishFirstMatch = function()
			return {}
		end,
		finishFight = function()
			return {}
		end,
	},
	RandomItemPolicy = {
		allows = function(player)
			return player ~= restricted
		end,
	},
	Fights = nil :: any,
}
local services = {
	ReplicatedStorage = {
		Shared = {
			FriendBonus = FriendBonus,
			BestStat = BestStat,
			Achievements = Achievements,
			Levels = Levels,
			Rewards = Rewards,
			BuildRules = {},
		},
	},
}
local function load(name: string): any
	return luau.load(fs.readFile(`src/server/{name}.luau`), {
		environment = {
			game = {
				GetService = function(_, service)
					return services[service]
				end,
			},
			task = {
				spawn = function(run)
					run()
				end,
			},
			script = { Parent = modules },
			os = {
				clock = function()
					return now
				end,
			},
			require = function(module)
				return module
			end,
		},
	})()
end
modules.Fights = load("Fights")
local MatchPay = load("MatchPay")
local Fights = modules.Fights

local function newMech(): any
	return {
		Parent = "Mechs",
		SetAttribute = function() end,
		GetAttribute = function()
			return 2000
		end,
	}
end
local target = newMech()

-- A match for one player, who fights for 4 minutes, deals 1,500 damage and destroys two equal mechs.
local function fight(name: string): (any, any)
	Fights.clear()
	local player, mech = newPlayer(name), newMech()
	MatchPay.begin({ player })
	Fights.begin(mech)
	for shot = 1, 10 do
		now += 24
		Fights.record(mech, target, 150, "Shot", if shot % 5 == 0 then 2000 else nil)
	end
	return player, mech
end
local function has(player: any, scrap: number, xp: number, wins: number, when: string)
	local save = got[player]
	assert(save.scrap == scrap and save.xp == xp, `{when}: got {save.scrap} Scrap and {save.xp} XP`)
	assert(
		player:GetAttribute("EarnedScrap") == scrap and player:GetAttribute("EarnedXP") == xp,
		`{when}: card is wrong`
	)
	assert(save.fights == 1 and save.days == 1, `{when}: counted {save.fights} matches and {save.days} days`)
	assert(save.wins == wins and save.kills == 2 and save.damage == 1500, `{when}: the feats are wrong`)
	assert(player:GetAttribute("Won") == (wins == 1), `{when}: the card says the wrong result`)
end

-- The design doc's example fight pays 1,600 Scrap and 200 XP, and 2,300 and 287 with the win.
local player, mech = fight("Out")
mech.Parent = nil
for _ = 1, 10 do
	MatchPay.out(player, mech, nil, true)
end
has(player, 1600, 200, 0, "Destroyed, before the match ends")
assert(results[1] == "Out false" and #results == 1 and finished == 1, "In Solo the result is clear right away")
MatchPay.finish(player, mech, nil, false, true)
has(player, 1600, 200, 0, "Destroyed, after the match ends")
assert(#results == 1 and finished == 1, "It reported the match twice")

-- Their squad wins without them.
player, mech = fight("Carried")
mech.Parent = nil
MatchPay.out(player, mech, nil, false)
has(player, 1600, 200, 0, "Out while the squad fights on")
assert(#results == 1, "Nobody knows yet who won")
MatchPay.finish(player, mech, nil, true, false)
has(player, 2300, 287, 1, "The squad won")
assert(results[2] == "Carried true" and #results == 2 and finished == 2)
assert(player:GetAttribute("EarnedFeats") == "FirstKill Wins1", "The card lost an achievement")

-- Someone who stays in to the end gets all of it at once.
player, mech = fight("Survivor")
MatchPay.finish(player, mech, nil, true, true)
has(player, 2300, 287, 1, "Won alive")

-- Living on without a fight counts for 30 seconds and no longer. Being hit counts as fighting, and so does healing a
-- squadmate, which pays like damage. Nothing counts anymore once the mech is gone.
player, mech = fight("Hiding")
now += 200
MatchPay.finish(player, mech, nil, false, true)
has(player, 1700, 212, 0, "Hid after the fight")
player, mech = fight("Hit")
now += 24
Fights.record(target, mech, 80, "Shot")
now += 24
Fights.mended(mech, 200)
mech.Parent = nil
MatchPay.out(player, mech, nil, true)
has(player, 1800, 225, 0, "Hit, then healed a squadmate")
now += 60
MatchPay.finish(player, mech, nil, false, true)
has(player, 1800, 225, 0, "Gone, while the others fought on")

-- Someone who leaves in the middle of the fight gets what they earned until then, without the win bonus.
player, mech = fight("Gone")
MatchPay.out(player, mech, nil, true)
has(player, 1600, 200, 0, "Left in the middle of the fight")

-- Someone who sits the next match out doesn't get the last match's card at its end.
MatchPay.begin({ player, newPlayer("Fighter") })
assert(player:GetAttribute("EarnedScrap") == nil and player:GetAttribute("Won") == nil, "The old card came back")

-- A shot in the air when the mech goes still pays, and boosts count once for each part of the pay.
boost = 2
player, mech = fight("Late")
mech.Parent = nil
MatchPay.out(player, mech, nil, true)
Fights.record(mech, target, 100, "Shot")
MatchPay.finish(player, mech, nil, false, true)
assert(got[player].scrap == 3240 and got[player].xp > 400, `The late shot paid {got[player].scrap}`)
boost = 1

-- Every level gives a crate and XP boosts cost Robux. So where paid random items aren't allowed, the boosted part of the
-- XP counts for the season only: a 2x fight worth 200 XP, and 287 with the win, gives 287 for the level, 574 for the
-- season. Scrap is boosted as for everyone.
boost = 2
for _, name in { "Allowed", "Restricted" } do
	player, mech = fight(name)
	restricted = if name == "Restricted" then player else nil
	mech.Parent = nil
	MatchPay.out(player, mech, nil, false)
	MatchPay.finish(player, mech, nil, true, false)
	local level = if name == "Restricted" then 287 else 574
	assert(got[player].xp == level, `{name}: {got[player].xp} XP for the level`)
	assert(player:GetAttribute("EarnedXP") == level, `{name}: the card says {player:GetAttribute("EarnedXP")} XP`)
	assert(got[player].season == 574 and got[player].scrap == 4600, `{name}: {got[player].season} for the season`)
end
boost, restricted = 1, nil

-- Overtime pays the whole normal Scrap a second time, the win too, and uses up one fight.
overtimeFights = 2
player, mech = fight("Overtime")
mech.Parent = nil
MatchPay.out(player, mech, nil, false)
assert(got[player].scrap == 3200 and overtimeFights == 1, `Overtime paid {got[player].scrap}`)
MatchPay.finish(player, mech, nil, true, false)
has(player, 4600, 287, 1, "Overtime with a win")
assert(player:GetAttribute("EarnedOvertime") == 2300 and overtimeFights == 1, "Overtime used up two fights")
overtimeFights = 0

-- Two friends on the server add 20% to the normal Scrap, the win too. Never to XP.
friends = 2
player, mech = fight("Friends")
mech.Parent = nil
MatchPay.out(player, mech, nil, false)
assert(got[player].scrap == 1920, `Two friends made it {got[player].scrap}`)
MatchPay.finish(player, mech, nil, true, false)
has(player, 2760, 287, 1, "Friends with a win")
assert(player:GetAttribute("EarnedFriends") == 460)
friends = 0

-- Standing still pays nothing, destroyed or not.
Fights.clear()
MatchPay.clear()
player, mech = newPlayer("Idle"), newMech()
Fights.begin(mech)
MatchPay.out(player, mech, nil, true)
MatchPay.finish(player, mech, nil, true, false)
assert(got[player].scrap == 0 and got[player].wins == 0 and got[player].days == 0, "Standing still paid")

-- A first match reaches level 2 at 200 XP, however badly it went, and the results card says so. It pays no Scrap for
-- standing still. The second match pays as always.
held = 0
Fights.clear()
MatchPay.clear()
player, mech = newPlayer("Newcomer"), newMech()
Fights.begin(mech)
mech.Parent = nil
MatchPay.out(player, mech, nil, true)
MatchPay.finish(player, mech, nil, false, true)
assert(got[player].xp == 200 and player:GetAttribute("EarnedXP") == 200, `A first match gave {got[player].xp} XP`)
assert(got[player].scrap == 0 and got[player].days == 0, "Standing still paid Scrap")
MatchPay.clear()
mech = newMech()
Fights.begin(mech)
now += 24
Fights.record(mech, target, 160, "Shot")
MatchPay.finish(player, mech, nil, false, true)
assert(got[player].xp == 214, `A weak second match made it {got[player].xp} XP`)

-- The score goes on the weekly boards. An admin's visit as a new player keeps nothing, so it stays off them.
for _, name in { "Ranked", "Visitor" } do
	player, mech = fight(name)
	visitor = if name == "Visitor" then player else nil
	MatchPay.finish(player, mech, {}, false, true)
end
assert(table.concat(boards, ", ") == "week Ranked, clan Ranked", `On the boards: {table.concat(boards, ", ")}`)

print("ok: pay at the moment a mech is destroyed, and the win at the end")

-- The results show each player one number in big. Whoever is out gets it at once, and again from the final numbers,
-- compared with their best from before this match.
do
	local function shown(player: any): string
		return `{player:GetAttribute("EarnedBestTitle")}, {player:GetAttribute("EarnedBestNote")}`
	end
	Fights.clear()
	MatchPay.clear()
	local first, second = newPlayer("First"), newPlayer("Second")
	local mine, theirs = newMech(), newMech()
	Fights.begin(mine)
	Fights.begin(theirs)
	Fights.record(mine, theirs, 700, "Shot", nil, 2, 120)
	mine.Parent = nil
	MatchPay.out(first, mine, nil, true)
	assert(shown(first) == "700 DAMAGE, Most in the match", `Out, it shows {shown(first)}`)
	assert(first:GetAttribute("EarnedBest") == "damage" and first:GetAttribute("EarnedBestValue") == 700)
	-- The small numbers beside it: no mech destroyed, no part broken off yet, 700 damage and no full second alive.
	local stats = first:GetAttribute("EarnedStats")
	assert(string.find(stats, "^0 %d+ 700 %d+$"), `The small numbers are {stats}`)
	-- The other one then does more of everything they did.
	Fights.record(theirs, mine, 900, "Shot", nil, 3, 600)
	MatchPay.finish(first, mine, nil, false, true)
	assert(shown(first) == "700 DAMAGE, Your best yet", `At the end it shows {shown(first)}`)
	MatchPay.finish(second, theirs, nil, true, true)
	assert(shown(second) == "600 STUD HIT, Most in the match", `The winner sees {shown(second)}`)
	assert(feats[first].BestDamage == 700 and feats[first].BestLongest == 120 and feats[first].BestParts == 2)
	-- The next match doesn't start with the last one's number.
	MatchPay.begin({ first })
	assert(first:GetAttribute("EarnedBestTitle") == nil and first:GetAttribute("EarnedBest") == nil, "It stayed")
	assert(first:GetAttribute("EarnedStats") == nil, "The last match's numbers stayed")
end

-- Someone who is out never lived longer than those still standing. Repairs count too.
do
	Fights.clear()
	local gone, standing = newMech(), newMech()
	Fights.begin(gone)
	Fights.begin(standing)
	Fights.mended(gone, 80.5)
	gone.Parent = nil
	local mine, others = Fights.stats(gone)
	assert(mine and mine.repaired == 80, "Repairs went uncounted")
	assert(#others == 1 and others[1].survived > mine.survived, "Someone who is out lived as long as the rest")
	assert(Fights.stats(newMech()) == nil, "A mech outside the fight has numbers")
	-- The last one standing outlived the one whose fall ended the match, although both round to the same second. So
	-- its time alive is the most in the match, not a tie.
	local winner, theirs = Fights.stats(standing)
	assert(winner and #theirs == 1, "The winner's numbers")
	assert(theirs[1].survived < winner.survived, "The last one standing only tied for living longest")
end
print("ok: the best stat follows the match to its end")

-- Someone who comes late doesn't see their last match's card, and nobody else loses anything.
do
	Fights.clear()
	MatchPay.clear()
	local early, late = newPlayer("Early"), newPlayer("Joiner")
	local wreck, own = newMech(), newMech()
	Fights.begin(wreck)
	wreck.Parent = nil
	MatchPay.out(early, wreck, nil, true)
	-- The one who comes late still has the card of their last match.
	Fights.begin(own)
	MatchPay.finish(late, own, nil, true, true)
	local scrap, paidSoFar = early:GetAttribute("EarnedScrap"), finished
	MatchPay.join(late)
	for _, name in { "EarnedScrap", "EarnedXP", "Won", "EarnedBest", "EarnedStats" } do
		assert(late:GetAttribute(name) == nil, `{name} of the last match stayed`)
	end
	assert(
		early:GetAttribute("EarnedScrap") == scrap and early:GetAttribute("EarnedStats") ~= nil,
		"Another lost theirs"
	)
	-- Who is out already isn't paid a second time, and who comes late gets paid as everyone.
	MatchPay.out(early, wreck, nil, true)
	assert(finished == paidSoFar, "Paid twice")
	local mech = newMech()
	Fights.begin(mech, true)
	MatchPay.finish(late, mech, nil, false, true)
	assert(finished == paidSoFar + 1 and late:GetAttribute("EarnedScrap") ~= nil, "A late player wasn't paid")
end
print("ok: a late player starts with an empty card")
