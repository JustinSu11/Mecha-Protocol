-- Starting and joining clans against stand-in data stores that act like Roblox's: an update runs again when another
-- server saved first, and nothing inside it may wait for another store.
local Clans = require("../src/shared/Clans")
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local serde = require("@lune/serde")

local stores: { [string]: { [string]: any } } = {}
local updating = false
-- What another server saves in the middle of the next update of a store, by store name.
local rivals: { [string]: any } = {}
-- What goes wrong with the next updates of a store, by store name: "down" stores nothing and fails, "lost" stores it and
-- fails all the same, and "ok" works.
local trouble: { [string]: { string } } = {}
-- How many of the next reads of a store fail, by store name.
local unreadable: { [string]: number } = {}
-- What waits for its next try, and how long it wanted to wait.
local waiting: { thread } = {}
local pauses: { number } = {}

-- Seconds that passed since the test began.
local passed = 0
local function now(): number
	return os.time() + passed
end

local function copy(value: any): any
	return if type(value) == "table" then serde.decode("json", serde.encode("json", value)) else value
end

local function store(name: string)
	local data = stores[name] or {}
	stores[name] = data
	-- When each key was last stored.
	local stored: { [string]: number } = {}
	local function noWaiting()
		assert(not updating, "A store was used inside UpdateAsync")
	end
	return {
		GetAsync = function(_, key: string)
			noWaiting()
			if (unreadable[name] or 0) > 0 then
				unreadable[name] -= 1
				error("502: API Services rejected the request")
			end
			return copy(data[key]), { UpdatedTime = (stored[key] or 0) * 1000 }
		end,
		SetAsync = function(_, key: string, value: any)
			noWaiting()
			data[key], stored[key] = copy(value), now()
		end,
		RemoveAsync = function(_, key: string)
			noWaiting()
			data[key] = nil
		end,
		UpdateAsync = function(_, key: string, change: (any) -> any)
			noWaiting()
			local goes = table.remove(trouble[name] or {}, 1)
			if goes == "down" then
				error("502: API Services rejected the request")
			end
			updating = true
			local result = change(copy(data[key]))
			if rivals[name] ~= nil then
				data[key], stored[key], rivals[name] = rivals[name], now(), nil
				result = change(copy(data[key]))
			end
			updating = false
			if result ~= nil then
				data[key], stored[key] = copy(result), now()
			end
			if goes == "lost" then
				error("504: The answer took too long")
			end
		end,
	}
end

local players: { [number]: any } = {}
local function join(user: number): any
	local attributes: { [string]: any } = {}
	local player = {
		UserId = user,
		DisplayName = `Pilot{user}`,
		Parent = true,
		GetAttribute = function(_, name: string)
			return attributes[name]
		end,
		SetAttribute = function(_, name: string, value: any)
			attributes[name] = value
		end,
	}
	players[user] = player
	return player
end

local signal = { Connect = function() end }
local joined: any = nil
local ids = 0
local services = {
	DataStoreService = {
		GetDataStore = function(_, name: string)
			return store(name)
		end,
		GetOrderedDataStore = function(_, name: string)
			return {
				IncrementAsync = function(_, key: string, by: number)
					local board = stores[name] or {}
					stores[name] = board
					board[key] = (board[key] or 0) + by
				end,
			}
		end,
	},
	HttpService = {
		GenerateGUID = function()
			ids += 1
			return `clan{ids}`
		end,
	},
	MessagingService = { PublishAsync = function() end, SubscribeAsync = function() end },
	Players = {
		PlayerAdded = {
			Connect = function(_, run: any)
				joined = run
			end,
		},
		PlayerRemoving = signal,
		GetPlayers = function()
			return {}
		end,
		GetPlayerByUserId = function(_, user: number)
			return players[user]
		end,
	},
	ReplicatedStorage = { Shared = { Clans = Clans, Archive = {
		week = function()
			return 7
		end,
	} } },
	TextService = {
		FilterStringAsync = function(_, text: string)
			return {
				GetNonChatStringForBroadcastAsync = function()
					return text
				end,
			}
		end,
	},
}
local ClanHall = luau.load(fs.readFile("src/server/ClanHall.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return (services :: any)[name]
			end,
		},
		os = { time = now, clock = os.clock },
		Instance = {
			new = function()
				return { FireClient = function() end }
			end,
		},
		require = function(module: any)
			return module
		end,
		task = {
			spawn = function() end,
			wait = function(seconds: number)
				table.insert(pauses, seconds)
				table.insert(waiting, coroutine.running())
				coroutine.yield()
			end,
		},
		warn = function() end,
	},
})()
ClanHall.start()

-- Starting a clan needs a purchase, and uses it up.
local leader = join(1)
assert(ClanHall.found(leader, "Scrap Kings", "SK") == "NeedsPurchase", "A clan was started for free")
ClanHall.credit(1, "a")
ClanHall.credit(1, "a")
assert(leader:GetAttribute("ClanCredits") == 1, "One purchase gave two clans")
assert(ClanHall.found(leader, "Scrap Kings", "SK") == nil, "A paid clan didn't start")
assert(leader:GetAttribute("ClanTag") == "SK" and leader:GetAttribute("ClanCredits") == 0, "The leader has no tag")

-- No two clans share a tag, even when both ask at the same moment. The purchase stays for another try.
local second = join(2)
ClanHall.credit(2, "b")
rivals.ClanTags = "someone else"
assert(ClanHall.found(second, "Grim Reapers", "GRIM") == "That tag is taken", "Two clans got the same tag")
local poor = join(5)
assert(ClanHall.found(poor, "Late Comers", "GRIM") == "That tag is taken", "A pilot was asked to pay for a taken tag")
assert(stores.ClanTags.GRIM == "someone else", "The other clan lost its tag")
assert(ClanHall.found(second, "Bolt Brigade", "BOLT") == nil, "The purchase was lost with the taken tag")

-- A pilot who was removed while away still has a record that points at the clan. They can start their own.
local removed = join(3)
stores.ClanPilots.user_3 = { clan = "clan1", credits = { "c" }, spent = {} }
assert(ClanHall.found(removed, "Rust Hounds", "RUST") == nil, "A removed pilot couldn't start a clan")

-- A pilot whose clan couldn't be loaded shows none, but is still in it and can't join another.
leader:SetAttribute("ClanId", nil)
assert(ClanHall.invite(second, leader) == nil, "The invite didn't go out")
local id = second:GetAttribute("ClanId")
assert(ClanHall.answer(leader, id, true) == "Leave your clan first", "A pilot got into two clans")
assert(stores.Clans[id].roles["1"] == nil, "The second clan lists a pilot of another clan")

-- Someone without a clan joins by invite.
local member = join(4)
assert(ClanHall.invite(second, member) == nil and ClanHall.answer(member, id, true) == nil, "Joining failed")
assert(member:GetAttribute("ClanTag") == "BOLT", "The new member has no tag")

-- A fight counts for the pilot in the roster and for the clan on the board, and both agree.
ClanHall.addScore(second, 120)
ClanHall.addScore(member, 80)
ClanHall.addScore(member, 40)
local _, pilots, total = ClanHall.roster(second)
local scores: { [number]: number } = {}
for _, pilot in pilots do
	scores[pilot.user] = pilot.score
end
assert(scores[2] == 120 and scores[4] == 120, "The roster has the wrong scores")
assert(pilots[1].role == "Leader", "The leader isn't on top of the roster")
assert(total == 240 and stores.ClanBoard_7[id] == 240, "The board and the roster disagree")

-- A pilot removed on another server no longer scores for the clan, even before this server hears about it.
stores.Clans[id].roles["4"] = nil
ClanHall.addScore(member, 1000)
assert(stores.ClanBoard_7[id] == 240, "A removed pilot scored for the clan")

-- A paid clan stays when the data store saves the purchase's use and reports a failure all the same.
local unlucky = join(10)
ClanHall.credit(10, "d")
trouble.ClanPilots = { "lost" }
assert(pcall(ClanHall.found, unlucky, "Last Sparks", "SPRK"), "A clan that was stored counts as failed")
assert(unlucky:GetAttribute("ClanTag") == "SPRK", "The clan they paid for is gone")
assert(unlucky:GetAttribute("ClanCredits") == 0, "The used purchase still shows")
assert(stores.Clans[unlucky:GetAttribute("ClanId")] ~= nil and stores.ClanTags.SPRK ~= nil, "The clan was removed")

-- When nothing was saved, the tag is free again and the purchase is still there for the next try.
local again = join(11)
ClanHall.credit(11, "e")
trouble.ClanPilots = { "down" }
assert(not pcall(ClanHall.found, again, "Cold Welders", "COLD"), "A clan that wasn't stored counts as started")
assert(stores.ClanTags.COLD == nil, "The tag stayed taken")
assert(ClanHall.found(again, "Cold Welders", "COLD") == nil, "The purchase was lost")

-- Nobody can tell whether it was saved, and it was: the clan stays theirs, and they pay only once. Trying again shows it.
local dark = join(12)
ClanHall.credit(12, "f")
trouble.ClanPilots = { "lost", "down" }
assert(not pcall(ClanHall.found, dark, "Night Shift", "DARK"), "The failure wasn't reported")
local kept = stores.ClanPilots.user_12.clan
assert(kept and stores.Clans[kept] and stores.ClanTags.DARK == kept, "The clan they paid for was removed")
assert(ClanHall.found(dark, "Night Shift", "DARK") == "Leave your clan first", "Trying again doesn't find the clan")
assert(dark:GetAttribute("ClanTag") == "DARK" and dark:GetAttribute("ClanCredits") == 0, "The clan doesn't show")
local _, isNew = ClanHall.credit(12, "f")
assert(not isNew and #stores.ClanPilots.user_12.credits == 0, "The same purchase counted twice")

-- Nobody can tell, and it wasn't saved: they still have the purchase and can start a clan with it.
local faint = join(13)
ClanHall.credit(13, "g")
trouble.ClanPilots = { "down", "down" }
assert(not pcall(ClanHall.found, faint, "Dim Lamps", "DIM"), "The failure wasn't reported")
assert(#stores.ClanPilots.user_13.credits == 1, "The purchase was used up without a clan")
assert(ClanHall.found(faint, "Dim Lanterns", "DIM2") == nil, "The purchase can't be used anymore")
-- A clan that couldn't be loaded on joining is tried again, waiting longer each time, until it shows.
local function arrive(player: any)
	assert(coroutine.resume(coroutine.create(joined), player))
end
local function goOn()
	local thread = assert(table.remove(waiting, 1), "Nothing tries again")
	assert(coroutine.resume(thread))
end
local boss = join(20)
ClanHall.credit(20, "h")
assert(ClanHall.found(boss, "Ash Walkers", "ASH") == nil)
local ash = boss:GetAttribute("ClanId")
boss = join(20)
unreadable.ClanPilots = 3
arrive(boss)
for _ = 1, 3 do
	assert(boss:GetAttribute("ClanTag") == nil)
	goOn()
end
assert(boss:GetAttribute("ClanTag") == "ASH", "The clan never came back after a failed load")
assert(boss:GetAttribute("ClanCredits") == 0, "The purchases never loaded")
assert(pauses[1] > 0 and pauses[2] > pauses[1] and pauses[3] > pauses[2], "The tries don't wait longer")
assert(#waiting == 0, "It keeps trying after it worked")

-- Someone who left is not tried again.
local gone = join(21)
unreadable.ClanPilots = 1
arrive(gone)
gone.Parent = false
goOn()
assert(#waiting == 0, "It keeps trying for someone who left")

-- Asking to start a clan while the tag is missing shows the clan they are in.
boss:SetAttribute("ClanId", nil)
boss:SetAttribute("ClanTag", nil)
assert(ClanHall.found(boss, "Other Name", "OTHR") == "Leave your clan first")
assert(boss:GetAttribute("ClanTag") == "ASH", "The clan they are in still doesn't show")

-- A pilot removed on another server, without the message arriving, loses the tag with the first answer that says so.
local function recruit(user: number): any
	local pilot = join(user)
	assert(ClanHall.invite(boss, pilot) == nil and ClanHall.answer(pilot, ash, true) == nil, "Joining failed")
	return pilot
end
local function remove(user: number)
	stores.Clans[ash].roles[tostring(user)] = nil
end
local quitter = recruit(22)
remove(22)
assert(ClanHall.leave(quitter) == "Not in this clan" and quitter:GetAttribute("ClanTag") == nil, "Leave kept the tag")
local officer = recruit(23)
remove(23)
assert(ClanHall.manage(officer, "kick", 20) ~= nil and officer:GetAttribute("ClanTag") == nil, "Kick kept the tag")
local host = recruit(24)
remove(24)
assert(ClanHall.invite(host, join(25)) ~= nil and host:GetAttribute("ClanTag") == nil, "Invite kept the tag")
local fighter = recruit(26)
remove(26)
ClanHall.addScore(fighter, 50)
assert(fighter:GetAttribute("ClanTag") == nil, "A fight's score kept the tag")

-- They can be invited again, and join, without rejoining the game.
local back = recruit(27)
remove(27)
assert(ClanHall.invite(boss, back) == nil, "A removed pilot can't be invited back")
assert(ClanHall.answer(back, ash, true) == nil and back:GetAttribute("ClanTag") == "ASH", "They can't come back")

-- A clan closed on another server, without the message arriving. Whoever hears it is gone can start their own at once.
local first, third = recruit(28), recruit(29)
stores.Clans[ash], stores.ClanTags.ASH = nil, nil
assert(
	ClanHall.leave(first) == "That clan is gone" and first:GetAttribute("ClanTag") == nil,
	"A gone clan's tag stayed"
)
assert(ClanHall.disband(boss) == "That clan is gone" and boss:GetAttribute("ClanTag") == nil, "Close kept the tag")
ClanHall.credit(29, "i")
assert(ClanHall.found(third, "New Dawn", "DAWN") == nil, "A closed clan still stops them starting one")
assert(third:GetAttribute("ClanTag") == "DAWN")
-- The tag of the failed try isn't lost for everyone: it stays taken only as long as someone could still be starting it.
local other = join(14)
ClanHall.credit(14, "h")
assert(
	ClanHall.found(other, "Dim Bulbs", "DIM") == "That tag is taken",
	"Someone took a tag while its clan was starting"
)
passed += 3600
assert(ClanHall.found(other, "Dim Bulbs", "DIM") == nil, "A failed start keeps its tag forever")
local dims = 0
for _, clan in stores.Clans do
	dims += if clan.tag == "DIM" then 1 else 0
end
assert(dims == 1, `{dims} clans have the same tag`)
-- A clan with just its leader keeps its tag, and so does one with more pilots.
ClanHall.credit(13, "i")
assert(ClanHall.leave(faint) == nil)
assert(ClanHall.found(faint, "Bulb Thieves", "DIM") == "That tag is taken", "Someone took the tag of a clan of one")
assert(ClanHall.found(faint, "Clan Thieves", stores.Clans[id].tag) == "That tag is taken", "A clan's tag was taken")

print("clanHall: ok")
