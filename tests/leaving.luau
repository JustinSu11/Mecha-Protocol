-- Players who leave, or who are asked about twice, while Roblox still looks up their friends. This runs the real code
-- for squads and docks. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local SquadRoster = require("../src/server/SquadRoster")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local function go(run: (...any) -> ...any, ...: any)
	assert(coroutine.resume(coroutine.create(run), ...))
end

local function newSignal(): any
	local signal: any = { runs = {} }
	function signal.Connect(_, run)
		table.insert(signal.runs, run)
	end
	function signal.fire(...)
		for _, run in signal.runs do
			go(run, ...)
		end
	end
	return signal
end

-- Friend lookups that Roblox hasn't answered yet.
local lookups: { thread } = {}
local function answer(index: number, friends: boolean)
	assert(coroutine.resume(table.remove(lookups, index) :: thread, friends))
end

local here: { any } = {}
local Players: any = { PlayerAdded = newSignal(), PlayerRemoving = newSignal() }
function Players.GetPlayers()
	return table.clone(here)
end
function Players.GetPlayerByUserId(_, id)
	for _, player in here do
		if player.UserId == id then
			return player
		end
	end
	return nil
end

local function newPlayer(id: number, follows: number?): any
	local player: any = { UserId = id, DisplayName = `P{id}`, Parent = "Players", FollowUserId = follows or 0 }
	player.CharacterAdded = newSignal()
	function player.GetJoinData()
		return {}
	end
	function player.IsFriendsWithAsync()
		table.insert(lookups, coroutine.running())
		return coroutine.yield()
	end
	return player
end

local function join(player: any)
	table.insert(here, player)
	Players.PlayerAdded.fire(player)
end
local function leave(player: any)
	table.remove(here, table.find(here, player))
	Players.PlayerRemoving.fire(player)
	player.Parent = nil
end

local function load(path: string, modules: { [string]: any }, extra: { [string]: any }): any
	local environment: { [string]: any } = {
		game = {
			GetService = function(_, name)
				return if name == "Players" then Players else { Heartbeat = newSignal() }
			end,
		},
		script = { Parent = modules },
		require = function(module)
			return module
		end,
		-- Lune's own `pcall` can't wait, so a lookup that waits runs without one.
		pcall = function(run)
			return true, run()
		end,
		os = {
			clock = function()
				return 0
			end,
		},
		CFrame = CFrame,
		Vector3 = Vector3,
		warn = function() end,
	}
	for name, value in extra do
		environment[name] = value
	end
	return luau.load(fs.readFile(path), { environment = environment })()
end

-- Squads of two with a host and a stranger in one, so a guest who comes for the host has no room.
local function open(): (any, any)
	table.clear(here)
	table.clear(lookups)
	Players.PlayerAdded, Players.PlayerRemoving = newSignal(), newSignal()
	local Squads = load("src/server/Squads.luau", { SquadRoster = SquadRoster }, {})
	local host = newPlayer(1)
	here = { host, newPlayer(2) }
	Squads.start(2)
	assert(Squads.of(here[1]) == 1 and Squads.of(here[2]) == 1)
	return Squads, host
end

for _, friends in { true, false } do
	local Squads = open()
	local guest = newPlayer(3, 1)
	join(guest)
	assert(#lookups == 1, "The friend isn't looked up")
	leave(guest)
	answer(1, friends)
	assert(Squads.count() == 1 and Squads.of(guest) == 0, "Someone who left is back in a squad")
	assert(#Squads.regroup() == 0, "Someone who left moves others")
end

-- The host leaves first: the guest just gets a squad.
local Squads, host = open()
local guest = newPlayer(3, 1)
join(guest)
leave(host)
answer(1, true)
assert(Squads.of(guest) == 1 and #Squads.regroup() == 0, "A host who left still counts")

-- Two calls at once: the slower one changes nothing, also after the friends regrouped.
Squads, host = open()
guest = newPlayer(3, 1)
join(guest)
go(Squads.of, guest)
assert(#lookups == 2)
answer(1, true)
assert(#Squads.regroup() == 2)
local together = Squads.of(guest)
assert(together == Squads.of(host) and together ~= Squads.of(here[2]))
answer(1, true)
assert(Squads.of(guest) == together and #Squads.regroup() == 0, "An old answer pulled friends apart")

-- The docks. Everything a mech needs besides its place is left out.
local made: { any } = {}
local function newMech(at: any): any
	local mech: any = { at = at, gone = false, PrimaryPart = {} }
	function mech.IsA()
		return true
	end
	function mech.GetPivot()
		return CFrame.new(mech.at)
	end
	function mech.SetAttribute(_, name, value)
		mech[name] = value
	end
	function mech.Destroy()
		mech.gone = true
	end
	table.insert(made, mech)
	return mech
end
local function part(at: any): any
	local found: any = { CFrame = CFrame.new(at), Position = at, Size = Vector3.new(4, 2, 4) }
	function found.IsA()
		return true
	end
	return found
end
local function holder(children: { [string]: any }): any
	local found: any = {}
	function found.FindFirstChild(_, name)
		return children[name]
	end
	function found.GetChildren()
		local list = {}
		for index = 1, 3 do
			table.insert(list, children[`Dock{index}`])
		end
		return list
	end
	return found
end
local function openDocks(squadOf: (any) -> number): any
	table.clear(here)
	table.clear(made)
	Players.PlayerAdded, Players.PlayerRemoving = newSignal(), newSignal()
	local docks = {}
	for index = 1, 3 do
		local x = index * 400
		docks[`Dock{index}`] = holder({
			Rig = part(Vector3.new(x, 50, 100)),
			MechSpot = part(Vector3.new(x, 0, 0)),
			BuilderControls = holder({ BuildHere = {} }),
		})
	end
	local nothing = function() end
	local Docks = load("src/server/Docks.luau", {
		Collisions = { add = nothing },
		MechAssembly = {
			create = function(_, ground)
				return newMech(ground.Position)
			end,
		},
		MechHealth = { add = nothing },
		MoveGuard = {},
		PlayerData = {
			get = function()
				return { builds = { {} }, selected = 1 }
			end,
		},
		Squads = { of = squadOf },
	}, {
		workspace = "Workspace",
		Instance = {
			new = function(kind)
				local thing: any = { Destroy = nothing, SetAttribute = nothing }
				function thing.GetChildren()
					local list = {}
					for _, mech in made do
						if kind == "Folder" and not mech.gone then
							table.insert(list, mech)
						end
					end
					return list
				end
				return thing
			end,
		},
	})
	Docks.start(holder({ HangarRing = holder({ Docks = holder(docks) }) }))
	return Docks
end

-- A bot's mech never appears inside another one.
local Docks = openDocks(function()
	return 1
end)
local driver = newMech(Vector3.new(1206, 50, 0))
local loan = Docks.lend(function() end)
assert(loan.ground.Position.X == 800, "The bot got a dock with a mech in it")
Docks.takeBack(loan)
assert(Docks.lend(function() end).ground.Position.X == 800)
driver.at = Vector3.new(400, 50, 100)
assert(Docks.lend(function() end).ground.Position.X == 1200 and Docks.lend(function() end) == nil)
driver.at = Vector3.new(400, 50, 500)
assert(Docks.lend(function() end).ground.Position.X == 400, "The dock stays closed after the mech is gone")

-- A player who leaves while their squad is looked up leaves no mech behind.
Docks = openDocks(function()
	table.insert(lookups, coroutine.running())
	return coroutine.yield() :: any
end)
table.clear(lookups)
local owner = newPlayer(9)
join(owner)
go(Docks.dock, owner)
assert(#lookups == 1)
leave(owner)
assert(coroutine.resume(table.remove(lookups) :: thread, 4))
assert(#made == 0, "A mech without a player stands in the dock")
-- Two calls at once leave one mech.
owner = newPlayer(10)
join(owner)
go(Docks.dock, owner)
go(Docks.dock, owner)
assert(#lookups == 2)
assert(coroutine.resume(table.remove(lookups) :: thread, 4) and coroutine.resume(table.remove(lookups) :: thread, 4))
local standing = 0
for _, mech in made do
	standing += if mech.gone then 0 else 1
end
assert(standing == 1 and made[#made].Squad == 4, "Two mechs stand in one dock")
print("ok: nobody who left stays in a squad or a dock, and mechs never appear inside each other")
