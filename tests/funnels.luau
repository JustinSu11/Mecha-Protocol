--!strict
-- Plays through what players do with the real Funnels.luau and looks at what goes to Roblox. Everything around it is a
-- stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local TrackingPlan = require("../src/shared/TrackingPlan")

local clock = 0
local sent: { string } = {}
local newcomer, loaded, size = true, true, 1
local places: { [any]: string } = {}
local hosts: { [any]: any } = {}
local joining: { (any) -> () }, leaving: { (any) -> () } = {}, {}

local function signal(list: { (any) -> () }): any
	return {
		Connect = function(_, run)
			table.insert(list, run)
		end,
	}
end

local sessions = 0
local save: { scrap: number }? = nil
local modules = {
	PlayerData = {
		isNewcomer = function()
			return newcomer
		end,
		hasLoaded = function()
			return loaded
		end,
		setPlace = function() end,
		-- No save in the first part, so the day's contracts stay out of it.
		get = function()
			return save
		end,
	},
	Squads = {
		of = function()
			return 1
		end,
		size = function()
			return size
		end,
		cameFor = function(player)
			return hosts[player]
		end,
	},
	Tracking = {
		newSession = function()
			sessions += 1
			return `s{sessions}`
		end,
		-- A step only goes out once for each session, as in the real Tracking.
		step = function(player, funnel, step, session, detail)
			local line = `{player} {funnel} {step} [{session or ""}] {detail or ""}`
			if not table.find(sent, line) then
				table.insert(sent, line)
			end
		end,
		event = function(player, name, value, detail)
			table.insert(sent, `{player} {name} {value or 1} {detail or ""}`)
		end,
		visit = function(player, place)
			places[player] = place
		end,
		placeOf = function(player)
			return places[player]
		end,
		start = function() end,
	},
}
local services = {
	Players = {
		PlayerAdded = signal(joining),
		PlayerRemoving = signal(leaving),
		GetPlayers = function()
			return {}
		end,
	},
	ReplicatedStorage = {
		Shared = {
			Achievements = {},
			Brackets = require("../src/shared/Brackets"),
			BuildRules = {},
			BuildSummary = require("../src/shared/BuildSummary"),
			Contracts = { DAY = 86400 },
			Crates = { list = { Rustbox = {} } },
			Looks = { list = { { id = "Overgrown" } } },
			Parts = {
				list = {
					SiegeCannon = { kind = "Weapon", grade = 8 },
					SiegeBlaster = { kind = "Weapon", grade = 8 },
					JunkTrack = { kind = "Movement", grade = 1 },
				},
			},
			FirstFight = {},
			MatchRewards = {},
			TrackingPlan = TrackingPlan,
		},
	},
}
local Funnels = luau.load(fs.readFile("src/server/Funnels.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = modules },
		require = function(module)
			return module
		end,
		os = {
			clock = function()
				return clock
			end,
			time = function()
				return 0
			end,
		},
	},
})()
Funnels.start("Solo")

local function count(text: string): number
	local found = 0
	for _, line in sent do
		if string.find(line, text, 1, true) then
			found += 1
		end
	end
	return found
end
local function join(player: any)
	for _, run in joining do
		run(player)
	end
end
local function leave(player: any)
	for _, run in leaving do
		run(player)
	end
end

-- Dana walks straight to an airlock. That is the only step they did, however often the server looks.
join("Dana")
Funnels.inAirlock("Dana")
Funnels.inAirlock("Dana")
assert(count("Dana NewcomerStep 1 Ready in an airlock") == 1, "A step is missing or came twice")
assert(count("Dana NewcomerStep") == 1, "It claims steps of the first fight that Dana walked past")

-- They leave after 45 seconds, from the airlock: what a first play bounce looks like.
clock = 45
places["Dana"] = "Airlock"
leave("Dana")
assert(count("Dana SessionEnd 45 New 0-60 s") == 1, table.concat(sent, "\n"))

assert(count("Dana LeftFrom 1 Airlock 0-60 s") == 1, "Nothing says where Dana gave up")

-- Someone who gives up while their save loads never saw the game.
join("Lee")
loaded = false
clock = 60
leave("Lee")
assert(count("Lee LeftFrom 1 Loading 0-60 s") == 1, "Giving up while loading looks like playing")
loaded, newcomer = true, false

-- In Solo two friends are in two squads. A match with both in it is a match together.
hosts["Kim"] = "Sam"
join("Sam")
join("Kim")
Funnels.screen("Sam", "Invite")
Funnels.launched({ Sam = 1 })
assert(count("PlayedWithFriend") == 0, "Sam went up alone")
Funnels.launched({ Sam = 1, Kim = 2 })
assert(count("Sam PlayedWithFriend") == 1 and count("Kim PlayedWithFriend") == 1)
assert(count("Sam Social Played a match together") == 1, "The Social funnel can't be finished in Solo")
-- In Duo only squadmates play together.
size = 2
Funnels.launched({ Sam = 1, Kim = 2 })
assert(count("PlayedWithFriend") == 2, "Friends in two squads of a Duo match are enemies")
Funnels.launched({ Sam = 1, Kim = 1 })
assert(count("PlayedWithFriend") == 4)

-- Ana is ready at 100 seconds, goes up with Bo at 130 and is out at 190.
size = 1
join("Ana")
join("Bo")
Funnels.newRound()
clock = 100
Funnels.inAirlock("Ana")
clock = 120
Funnels.inAirlock("Ana")
Funnels.inAirlock("Bo")
clock = 130
Funnels.launched({ Ana = 1, Bo = 2 })
assert(count("Ana MatchWait 30") == 1 and count("Bo MatchWait 10") == 1, "The wait starts when the player is ready")
assert(count("Ana MatchPlayers 2") == 1, "Two real players went up")
clock = 190
local build = {
	{ id = "JunkCube" },
	{ id = "JunkTrack" },
	{ id = "JunkMachineGun" },
	{ id = "SiegeCannon" },
	{ id = "JunkCannon" },
}
Funnels.finished("Ana", { power = 3000, damage = 0, kills = {}, won = false }, 50, build, 25)
Funnels.result("Ana", false, build)
assert(count("Ana SecondsInMatch 60 Contender") == 1, "3,000 Power is a Contender")
assert(count("Ana MatchDamage 0 Cannon tier 5-8") == 1, "Cannons are the main weapon, most of their Power at tier 6")
assert(count("Ana WeaponOutlived 25 Cannon tier 5-8") == 1)
assert(count("Ana PowerOutlived 25 Contender") == 1)
assert(count("Ana MatchResult 1 Lost Track") == 1)

-- Pressing the same thing again in one match counts once, and in the next match again.
Funnels.afterDeath("Ana", "Watch")
Funnels.afterDeath("Ana", "Watch")
Funnels.refusedBuild("Ana", { "A mech needs a weapon" })
assert(count("Ana AfterDeath 1 Watch") == 1 and count("Ana BuildRefused 1 No weapon") == 1)
Funnels.newRound()
Funnels.afterDeath("Ana", "Watch")
assert(count("Ana AfterDeath 1 Watch") == 2)
-- A wait never reaches back into the match before.
clock = 300
Funnels.inAirlock("Ana")
clock = 305
Funnels.launched({ Ana = 1 })
assert(count("Ana MatchWait 5") == 1)

-- The shop. Each run below says which steps and events a player's visit should have sent.
local function ended(who: string, how: string)
	local all = count(`{who} ShopEnd`)
	assert(all == 1, `{who} should have one shop visit, not {all}\n{table.concat(sent, "\n")}`)
	assert(count(`{who} ShopEnd 1 {how}`) == 1, `{who} should have ended at "{how}"\n{table.concat(sent, "\n")}`)
end

-- Max opens Featured and leaves. That is a look at a tab and at nothing on it.
Funnels.screen("Max", "Featured")
Funnels.closedShop("Max")
Funnels.closedShop("Max")
assert(count("Max Shop Opened the shop") == 1 and count("Max Shop Looked") == 0)
assert(count("Max ShopFrom 1 Other") == 1)
ended("Max", "Featured: Tab only")

-- Nia comes from the saved part card, looks at two cannons of one grade and flips to Crates and back. The kind counts
-- once, the tab counts once, and the item is never named.
Funnels.shopOpener("Nia", "Saved part card")
Funnels.screen("Nia", "Shop")
Funnels.item("Nia", "SiegeCannon")
Funnels.item("Nia", "SiegeBlaster")
Funnels.screen("Nia", "Crates")
Funnels.screen("Nia", "Shop")
Funnels.item("Nia", "SiegeCannon")
Funnels.item("Nia", "NoSuchPart")
assert(count("Nia ShopFrom 1 Saved part card") == 1 and count("Nia ShopFrom") == 1, "One visit has one way in")
assert(count("Nia Shop Opened the shop") == 2, "Going back to a tab is not another visit of it")
assert(count("Nia Shop Looked at an item") == 1)
assert(count("Nia ShopItem Looked at it") == 1 and count("] Weapon grade 8") == 1, table.concat(sent, "\n"))
assert(count("SiegeCannon") == 0 and count("SiegeBlaster") == 0, "600 parts would be too many to split a chart by")
Funnels.closedShop("Nia")
ended("Nia", "Shop: Looked")

-- Oz presses BUY with too little Scrap, and Pia is refused although they have enough. Quin buys.
save = { scrap = 10 }
Funnels.screen("Oz", "Shop")
Funnels.shopping("Oz", "SiegeCannon", false, 500)
assert(count("Oz Shop Asked to buy") == 1 and count("Oz ShopItem Pressed buy") == 1)
assert(count("Oz Shop Bought") == 0)
Funnels.closedShop("Oz")
ended("Oz", "Shop: Too little Scrap")
save = { scrap = 900 }
Funnels.screen("Pia", "Black Market")
Funnels.shopping("Pia", "SiegeCannon", false, 500)
Funnels.closedShop("Pia")
ended("Pia", "Black Market: Refused")
Funnels.screen("Quin", "Crates")
Funnels.shopping("Quin", "Rustbox", true, 500)
assert(count("Quin Shop Looked at an item") == 1, "Buying without a page still looked")
assert(count("Quin ShopItem Bought it") == 1 and count("] Rustbox") == 3)
Funnels.closedShop("Quin")
ended("Quin", "Crates: Bought")
Funnels.screen("Rae", "Featured")
Funnels.short("Rae", "SiegeCannon")
Funnels.closedShop("Rae")
ended("Rae", "Featured: Too little Scrap")

-- Sky closes Roblox's window. A payment for it later, from elsewhere, is not this visit's sale.
Funnels.screen("Sky", "Extras")
Funnels.prompted("Sky", 7, "StarterPack", "")
Funnels.closedWindow("Sky", 7)
assert(count("Sky RobuxPurchase Purchase window opened") == 1 and count("Sky Shop Asked to buy") == 1)
Funnels.paid("Sky", 7, "StarterPack", 99)
assert(count("Sky Shop Bought") == 0 and count("Sky RobuxSpent 99 StarterPack") == 1)
Funnels.closedShop("Sky")
ended("Sky", "Extras: Window closed")

-- Tam's window closes for a product this server never opened, which only a made-up event would do.
Funnels.screen("Tam", "Extras")
Funnels.closedWindow("Tam", 7)
Funnels.closedShop("Tam")
ended("Tam", "Extras: Tab only")

-- Uma pays after moving on to another tab. The sale counts for the tab and item it was opened from.
Funnels.screen("Uma", "Shop")
Funnels.prompted("Uma", 8, "Part", "SiegeCannon")
Funnels.screen("Uma", "Season")
Funnels.paid("Uma", 8, "Part", 50)
assert(count("Uma Shop Bought") == 1 and count("] Shop") > 0)
for _, line in sent do
	if string.find(line, "Uma Shop Bought", 1, true) then
		assert(string.find(line, "] Shop", 1, true), `The sale moved to another tab: {line}`)
	end
end
Funnels.closedShop("Uma")
ended("Uma", "Shop: Bought")

-- A purchase that arrives with no window of this server, such as from another server, and a card outside the shop
-- after the shop was closed, both leave the shop alone.
Funnels.screen("Val", "Extras")
Funnels.paid("Val", 9, "Clan", 80)
Funnels.closedShop("Val")
ended("Val", "Extras: Tab only")
Funnels.prompted("Val", 10, "Part", "SiegeCannon")
Funnels.paid("Val", 10, "Part", 50)
Funnels.shopping("Val", "JunkTrack", true, 5)
assert(count("Val Shop Asked to buy") == 0 and count("Val Shop Bought") == 0, "A closed visit took a later sale")
assert(count("Val RobuxPurchase Paid") == 1)

-- The server refuses a window, and the player leaves the game with the shop open.
join("Wes")
Funnels.screen("Wes", "Season")
Funnels.refused("Wes", "SeasonPass", "")
leave("Wes")
ended("Wes", "Season: Refused")

-- Past the limit of screens, nothing more goes out for the path, but the visit still follows.
Funnels.screen("Xan", "Shop", true)
assert(count("Xan ScreenOpened") == 0 and count("Xan Shop Opened the shop") == 1)

print("ok: what players do reaches Roblox as it happened")
