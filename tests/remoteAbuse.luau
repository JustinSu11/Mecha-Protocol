-- A cheater sends every remote whatever an executor can: wrong types, numbers that aren't numbers, huge texts and
-- tables, other players' things and destroyed ones, and a thousand calls in a second. Nothing may error, nothing may be
-- granted or changed, and nothing of it may be passed on. It loads every module in src/server/Remotes, also new ones.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local StandIns = require("./lib/standIns")

local Instance, Vector3, CFrame = roblox.Instance, roblox.Vector3, roblox.CFrame

local state = 20261224
local function random(most: number): number
	state = state * 48271 % 2147483647
	return state % most + 1
end

local problems: { string } = {}
local seen: { [string]: boolean } = {}
-- Lists each kind of problem once, with the first call that showed it.
local function report(kind: string, what: string)
	if not seen[kind] then
		seen[kind] = true
		table.insert(problems, `{kind}: {what}`)
	end
end

-- The stand-ins --------------------------------------------------------------------------------------------------------

local current = ""
local worked = 0

local function finite(number: number): boolean
	return number == number and math.abs(number) < math.huge
end

-- Whether a value could have been passed on by a remote that checks what it gets.
local function sane(value: any, depth: number): boolean
	local kind = typeof(value)
	if kind == "number" then
		return finite(value)
	elseif kind == "string" then
		return #value <= 200
	elseif kind == "Vector3" then
		return finite(value.X) and finite(value.Y) and finite(value.Z)
	elseif type(value) == "table" and not rawget(value, "isInstance") then
		local count = 0
		for key, inner in value do
			count += 1
			if count > 500 or depth > 4 or not sane(key, depth + 1) or not sane(inner, depth + 1) then
				return false
			end
		end
	end
	return true
end

-- A module that notes what the remotes ask of it. `answers` are functions that only look, and what they return.
-- Everything else does something in the game, and returns what `does` says.
local function watched(name: string, answers: { [string]: any }, does: { [string]: { any } }?): any
	return setmetatable({}, {
		__index = function(_, key: string)
			local answer = answers[key]
			if answer ~= nil then
				return answer
			end
			return function(...)
				worked += 1
				for index = 1, select("#", ...) do
					-- HangarStops only looks the name of a stop up, so its length doesn't matter.
					if name .. "." .. key ~= "HangarStops.go" and not sane((select(index, ...)), 0) then
						report(`{current} passes garbage to {name}.{key}`, `argument {index}`)
					end
				end
				local returns: { any } = does and does[key] or {}
				return table.unpack(returns)
			end
		end,
	})
end

local function yes()
	return true
end

local pilotMech: { [number]: any } = {}
local docked = true
local world = StandIns.server({
	["server/Abilities"] = watched("Abilities", {}),
	["server/AdminTools"] = watched("AdminTools", { start = function() end }),
	["server/Admins"] = {
		isAdmin = function()
			return false
		end,
		mayUsePanel = function()
			return false
		end,
	},
	["server/Alerts"] = watched("Alerts", {}),
	["server/ClanHall"] = watched("ClanHall", {}, { roster = { nil, {}, 0 }, invitesOf = { {} }, board = { {} } }),
	["server/Docks"] = watched("Docks", {
		isDocked = function()
			return docked
		end,
		isOutOfMatch = yes,
		piloted = function(player: any)
			return pilotMech[player.UserId]
		end,
	}),
	["server/Downtime"] = watched("Downtime", {}),
	["server/Elevator"] = watched("Elevator", {}),
	["server/FirstFight"] = watched("FirstFight", {}),
	["server/Funnels"] = watched("Funnels", {}),
	["server/HangarStops"] = watched("HangarStops", {
		start = function()
			return { "Shop" }
		end,
		company = function()
			return {}
		end,
	}),
	["server/Outfits"] = watched(
		"Outfits",
		{ start = function() end },
		{ of = { "", nil, {} }, wear = { true }, offer = { true }, share = { "ABCDEFGH" } }
	),
	["server/MatchFinder"] = watched("MatchFinder", {}, { home = { true }, leave = { true } }),
	["server/PilotFiles"] = watched("PilotFiles", { knows = yes }, { here = { {} }, of = { {} } }),
	["server/PlayTime"] = watched("PlayTime", {}),
	["server/Queue"] = watched("Queue", {}, { join = { true } }),
	["server/Showcase"] = watched("Showcase", { start = function() end, knows = yes }, {
		board = { {} },
		browse = { {} },
		uploads = { {} },
		copy = { {} },
	}),
	["server/Spectators"] = watched("Spectators", {}),
	["server/Spotters"] = watched("Spotters", { start = function() end }),
	["server/SquadFinder"] = watched(
		"SquadFinder",
		{ start = function() end, isOpen = yes },
		{ look = { true }, join = { true }, team = { true } }
	),
	["server/Squads"] = {
		size = function()
			return 2
		end,
		of = function(player: any)
			return player.UserId
		end,
	},
	["server/Tracking"] = StandIns.silent(),
	["server/TryDrive"] = watched("TryDrive", { forget = function() end }, { stop = { true } }),
	["server/Weapons"] = watched("Weapons", { onPunch = function() end, onSpill = function() end }, { fire = { {} } }),
})

local PlayerData = world.load("server/PlayerData")
world.load("server/RandomItemPolicy").start()
PlayerData.start()

local mechs = Instance.new("Folder")
mechs.Name = "Mechs"
local function mechOf(player: any): any
	return pilotMech[player.UserId]
end

local function join(userId: number): any
	local player = world.join(userId)
	world.pass(1)
	local save = assert(PlayerData.get(player), "Their save didn't load")
	-- Plenty to spend, so that a way to spend or gain it would show.
	save.scrap = 10 ^ 7
	save.crates.Rustbox, save.crates.Contraband = 50, 50
	save.extras.LookWorn = 0
	local mech = Instance.new("Model")
	mech.Name = "Mech"
	for index, id in { "JunkCube", "JunkCannon", "JunkRailgun" } do
		local block = Instance.new("Part")
		block.Name = id
		block.Size = Vector3.new(10, 10, 10)
		block:SetAttribute("Index", index)
		block.Parent = mech
	end
	mech:SetAttribute("Kinds", "Cannon Railgun")
	mech:SetAttribute("CanCrouch", true)
	mech.Parent = mechs
	pilotMech[userId] = mech
	return player
end

local cheater, victim = join(1), join(2)

local names: { string } = {}
for _, file in fs.readDir("src/server/Remotes") do
	local name = string.match(file, "^(.+)%.luau$")
	if name then
		table.insert(names, name)
	end
end
table.sort(names)

-- Which remotes each module made.
local remotes: { { name: string, remote: any } } = {}
local known: { [any]: boolean } = {}
for _, name in names do
	local module = world.load(`server/Remotes/{name}`)
	module.start(if name == "QuickTravel" then Instance.new("Model") else mechOf)
	for made, remote in world.made do
		local takes = remote.OnServerInvoke or #remote.OnServerEvent.handlers > 0
		if takes and not known[remote] then
			known[remote] = true
			table.insert(remotes, { name = made, remote = remote })
		end
	end
end
table.sort(remotes, function(a, b)
	return a.name < b.name
end)
assert(#remotes >= #names - 1, `Only {#remotes} remotes for {#names} modules`)
-- From here on only the clock moves. Nothing else happens by itself.
world.stopLoops()

-- What gets sent -------------------------------------------------------------------------------------------------------

local huge = {}
for index = 1, 20000 do
	huge[index] = index
end
local cyclic: any = {}
cyclic.self = cyclic
local parts = {}
for index = 1, 2000 do
	parts[index] = { id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = 1 }
end
local destroyed = Instance.new("Part")
destroyed:Destroy()
local nan, inf = 0 / 0, math.huge

local garbage: { any } = {
	true,
	false,
	0,
	1,
	-1,
	2,
	0.5,
	100,
	nan,
	inf,
	-inf,
	1e308,
	-1e308,
	2 ^ 53,
	"",
	"x",
	"\0",
	"__index",
	string.rep("a", 1000000),
	{},
	{ 1 },
	{ nan },
	{ x = inf },
	{ { id = "x" } },
	{ { id = "JunkCube", cell = { x = nan, y = 0, z = 0 }, face = 1 } },
	{ { id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = inf } },
	huge,
	cyclic,
	parts,
	pilotMech[victim.UserId]:FindFirstChild("JunkCannon"),
	pilotMech[victim.UserId],
	Instance.new("Folder"),
	destroyed,
	victim,
	cheater,
	Vector3.new(1, 2, 3),
	Vector3.new(nan, nan, nan),
	Vector3.new(inf, 0, 0),
	CFrame.new(),
}
-- Every word the remotes themselves know, to get past their first check.
local words: { string } = {}
local had: { [string]: boolean } = {}
for _, name in names do
	for word in string.gmatch(fs.readFile(`src/server/Remotes/{name}.luau`), '"(%a+)"') do
		if not had[word] then
			had[word] = true
			table.insert(words, word)
		end
	end
end
table.sort(words)
local NOTHING = {}
table.insert(garbage, NOTHING)

local function anything(): any
	local value = if random(3) == 1 then words[random(#words)] else garbage[random(#garbage)]
	return if value == NOTHING then nil else value
end

local function describe(args: { [number]: any }, count: number): string
	local told = {}
	for index = 1, count do
		local value = args[index]
		told[index] = if type(value) == "string" then string.format("%q", string.sub(value, 1, 20)) else tostring(value)
	end
	return `({table.concat(told, ", ")})`
end

-- Calls a remote as the engine does: an error in it stops only that call.
local function call(name: string, remote: any, args: { [number]: any }, count: number): any
	local answer: any = nil
	local handlers = if remote.OnServerInvoke then { remote.OnServerInvoke } else remote.OnServerEvent.handlers
	for _, handler in handlers do
		local thread = coroutine.create(function()
			answer = handler(cheater, table.unpack(args, 1, count))
		end)
		local from = os.clock()
		local ok, problem = coroutine.resume(thread)
		if not ok then
			report(`{name} errors`, `{describe(args, count)}: {problem}`)
		end
		if os.clock() - from > 0.5 then
			report(`{name} is slow`, `{describe(args, count)} took {os.clock() - from} seconds`)
		end
	end
	for _, problem in world.errors do
		report(`{name} errors later`, `{describe(args, count)}: {problem}`)
	end
	for _, problem in world.warnings do
		report(`{name} fails inside`, `{describe(args, count)}: {problem}`)
	end
	table.clear(world.errors)
	table.clear(world.warnings)
	return answer
end

-- What a remote must never change: both saves, and another player's mech.
local function same(a: any, b: any): boolean
	if type(a) ~= "table" or type(b) ~= "table" then
		return a == b
	end
	for key, value in a do
		if not same(value, b[key]) then
			return false
		end
	end
	for key in b do
		if a[key] == nil then
			return false
		end
	end
	return true
end
local function snapshot(): { any }
	local list: { any } = { pilotMech[victim.UserId]:GetAttributes() }
	for _, player in { cheater, victim } do
		table.insert(list, serde.decode("json", serde.encode("json", assert(PlayerData.get(player)))))
	end
	return list
end

for _, entry in remotes do
	local name, remote = entry.name, entry.remote
	current = name
	local before = snapshot()
	local function send(args: { [number]: any }, count: number)
		-- Long enough after the last one that every limit has passed.
		world.now += 100
		call(name, remote, args, count)
		world.pass(0)
	end
	send({}, 0)
	for _, value in garbage do
		if value ~= NOTHING then
			send({ value }, 1)
		end
	end
	for _, word in words do
		send({ word }, 1)
		for _ = 1, 4 do
			send({ word, anything(), anything(), anything() }, 4)
		end
	end
	for _ = 1, 400 do
		local count = random(5)
		send({ anything(), anything(), anything(), anything(), anything() }, count)
	end
	-- Everyone has two mechs, so some garbage names the cheater's own other one, which is theirs to pick.
	if name == "SelectMech" then
		local mine = assert(PlayerData.get(cheater))
		assert(mine.builds[mine.selected], "SelectMech picked a mech they don't have")
		before[2].selected = mine.selected
	end
	if not same(before, snapshot()) then
		report(`{name} changes a save or another player's mech`, "after garbage")
	end
end

-- A thousand calls in a second -----------------------------------------------------------------------------------------

local block = pilotMech[victim.UserId]:FindFirstChild("JunkCannon")
-- One call each that the game's own screens could make.
local REAL: { [string]: { any } } = {
	Ability = {},
	Active = {},
	Admin = { { action = "players" } },
	BlackMarket = {},
	BuyCrate = { "Rustbox" },
	BuyProduct = { 3750277211 },
	Clan = { "info" },
	Crouch = { true },
	Downtime = { "Watch" },
	Fight = { true },
	Fire = { Vector3.new(1, 2, 3), 1, block, Vector3.new(0, 0, 0) },
	FuseParts = { "SalvageCannon", { JunkCannon = 10 } },
	LeaveMech = {},
	ListMechs = {},
	LoadBuild = {},
	MarkForbidden = { "" },
	OpenCrate = { "Rustbox", "Weapon", true },
	OrderEmotes = { {} },
	Outfit = { "open" },
	PickWeapon = { "Railgun" },
	QuickTravel = { "Shop" },
	SaveBuild = { {} },
	SaveSchemes = { {} },
	SaveSettings = { {} },
	ScreenOpened = { "Shop" },
	InputUsed = { "Touch" },
	SelectMech = { 1 },
	SetPartGoal = { "JunkCannon" },
	Skate = {},
	SkipFirstFight = {},
	SpareParts = {},
	Spot = { Vector3.new(1, 2, 3), Vector3.new(0, 0, -1) },
	SquadInvite = { "invite", 2 },
	SquadSign = { "look" },
	Stats = { "here" },
	Tablet = { "board" },
	Thrust = { Vector3.new(0, 0, -1) },
	TestDrive = { true },
	TradePart = { "buy", "JunkCannon" },
	TryPart = { "SalvageCannon" },
	Watch = { 1 },
	WearLook = { "" },
	WearTitle = { "" },
}
-- Remotes that may do something every time, and why.
local ALWAYS: { [string]: string } = {
	Active = "it only notes the time, so sending it often gains nothing",
	SkipFirstFight = "it only does something during the player's own first fight, which FirstFight checks",
}
-- No remote may do more than this in a second. Holding the trigger sends 10, the most any screen does.
local MOST_A_SECOND = 25

-- Remotes whose answer is a lot of data, so sending it counts too.
local SENDS = { ListMechs = true, LoadBuild = true, SpareParts = true }

for _, entry in remotes do
	local name, remote = entry.name, entry.remote
	local args = REAL[name]
	if not args then
		report(`{name} is new`, "add a real call for it to this test")
		continue
	end
	current = name
	world.now += 100
	world.pass(0)
	local save = assert(PlayerData.get(cheater))
	local mech = pilotMech[cheater.UserId]
	-- Getting out only does something while their mech is out of the dock.
	docked = name ~= "LeaveMech"
	if name == "SaveBuild" then
		args = { StandIns.copy(save.builds[save.selected]) }
	end
	-- A real call in which one number is none. The garbage above only hits these by luck.
	for index, value in args do
		if type(value) == "number" then
			for _, wrong in { nan, inf, -inf } do
				local swapped = table.clone(args)
				swapped[index] = wrong
				world.now += 100
				call(name, remote, swapped, #args)
				world.pass(0)
			end
		end
	end
	local function marks(): string
		local attributes = {}
		for _, attribute in { "Skating", "Weapon", "Thrusting", "Crouching" } do
			table.insert(attributes, tostring(mech:GetAttribute(attribute)))
		end
		return `{worked} {#world.prompts} {save.scrap} {save.crates.Rustbox} {table.concat(attributes, " ")}`
	end
	local times = 0
	for _ = 1, 1000 do
		world.now += 0.001
		local before = marks()
		local answer = call(name, remote, args, #args)
		world.pass(0)
		times += if marks() ~= before or (SENDS[name] and answer ~= nil) then 1 else 0
	end
	if times > MOST_A_SECOND and not ALWAYS[name] then
		report(`{name} has no rate limit`, `{times} of 1000 calls in a second did something`)
	end
end

for _, problem in problems do
	print(problem)
end
assert(#problems == 0, `{#problems} problems, listed above`)
print(`ok, {#remotes} remotes`)
