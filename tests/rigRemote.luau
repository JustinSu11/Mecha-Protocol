--!strict
-- Getting out of a mech builds it again for every player, so nobody can make the server do that nonstop, and nobody who
-- plays normally notices the limit. Runs the real Rig remote on the real Docks, and the real Hangar remote.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local now = 100
local sleepers: { { at: number, thread: thread } } = {}
local function sleep(seconds: number)
	table.insert(sleepers, { at = now + seconds, thread = coroutine.running() })
	coroutine.yield()
end
local function pass(seconds: number)
	local goal = now + seconds
	while true do
		table.sort(sleepers, function(a, b)
			return a.at < b.at
		end)
		local first = sleepers[1]
		if not first or first.at > goal then
			break
		end
		table.remove(sleepers, 1)
		now = first.at
		local ok, problem = coroutine.resume(first.thread)
		assert(ok, problem)
	end
	now = goal
end

local signal = { Connect = function() end }
-- A mech, a prompt or a remote: anything can be set on it, and every method does nothing.
local function thing(): any
	local made: any = {}
	made.SetAttribute = function() end
	made.AddTag = function() end
	made.GetAttribute = function() end
	made.Destroy = function() end
	made.AddPersistentPlayer = function() end
	made.GetChildren = function()
		return {}
	end
	made.FindFirstChild = function() end
	made.PrimaryPart = {
		SetNetworkOwner = function() end,
		FindFirstChild = function() end,
		AncestryChanged = signal,
	}
	made.Parent = true
	return made
end

local builds = 0
local player: any = { UserId = 1, DisplayName = "Pilot1", CharacterAdded = signal, GetAttribute = function() end }
player.SetAttribute = function() end
local function server(path: string, modules: { [string]: any }, services: { [string]: any }, made: (string) -> any): any
	local names: { [string]: string } = {}
	for name in modules do
		names[name] = name
	end
	services.ReplicatedStorage = { Shared = names }
	return luau.load(fs.readFile(path), {
		environment = {
			game = {
				GetService = function(_, name: string): any
					return services[name] or {}
				end,
			},
			script = { Parent = setmetatable({ Parent = names }, { __index = names }) },
			require = function(name: string)
				return modules[name]
			end,
			Instance = { new = made },
			Vector3 = roblox.Vector3,
			CFrame = {
				new = function()
					return 1
				end,
				Angles = function()
					return 1
				end,
			},
			Enum = setmetatable({}, {
				__index = function()
					return setmetatable({}, {
						__index = function()
							return setmetatable({}, {
								__index = function()
									return 1
								end,
							})
						end,
					})
				end,
			}),
			workspace = thing(),
			os = {
				clock = function()
					return now
				end,
			},
			task = {
				wait = sleep,
				spawn = function(run: (...any) -> (), ...: any)
					assert(coroutine.resume(coroutine.create(run), ...))
				end,
			},
			warn = print,
		},
	})()
end

-- One dock is enough.
local spot: any = setmetatable({ Size = { Y = 1 } }, {
	__index = function()
		return nil
	end,
})
spot.IsA = function()
	return true
end
-- CFrames are only turned and raised here.
local cframe = setmetatable({}, {
	__mul = function(a)
		return a
	end,
	__add = function(a)
		return a
	end,
})
spot.CFrame = cframe
local controls = {
	FindFirstChild = function()
		return {}
	end,
}
local dock = {
	Name = "Dock1",
	FindFirstChild = function(_, name: string)
		return if name == "BuilderControls" then controls else spot
	end,
	GetDescendants = function()
		return {}
	end,
}
local yard = {
	FindFirstChild = function(_, name: string)
		return if name ~= "HangarRing"
			then nil
			else {
				FindFirstChild = function()
					return {
						GetChildren = function()
							return { dock }
						end,
					}
				end,
				GetDescendants = function()
					return {}
				end,
			}
	end,
}
local body = {
	Anchored = false,
	Size = roblox.Vector3.new(2, 2, 1),
	IsA = function()
		return true
	end,
}
player.Character = {
	GetDescendants = function()
		return {}
	end,
	FindFirstChild = function()
		return body
	end,
	FindFirstChildOfClass = function()
		return {
			Health = 100,
			HipHeight = 2,
			IsA = function()
				return true
			end,
			Died = { Once = function() end },
			WaitForChild = function() end,
		}
	end,
	WaitForChild = function() end,
	PivotTo = function() end,
}

local players = {
	PlayerAdded = signal,
	PlayerRemoving = signal,
	GetPlayers = function()
		return { player }
	end,
}
local Docks = server("src/server/Docks.luau", {
	DockPlan = require("../src/shared/DockPlan"),
	Looks = {
		worn = function() end,
		ATTRIBUTE = "Look",
	},
	Collisions = { add = function() end },
	Funnels = { went = function() end },
	MechAssembly = {
		create = function()
			builds += 1
			return thing()
		end,
	},
	MechHealth = { add = function() end },
	MoveGuard = { watch = function() end },
	PlayerData = {
		get = function()
			return { builds = { {} }, selected = 1 }
		end,
		wait = function() end,
	},
	Squads = { of = function() end },
}, { Players = players, RunService = {} }, thing)
Docks.start(yard)

local leave: (any) -> () = nil :: any
local remote = {
	OnServerEvent = {
		Connect = function(_, run)
			leave = run
		end,
	},
}
server("src/server/Remotes/Rig.luau", { Docks = Docks }, {
	Players = players,
	ProximityPromptService = { PromptTriggered = signal },
}, function()
	return remote
end).start()

local function press()
	local ok, problem = coroutine.resume(coroutine.create(leave), player)
	assert(ok, problem)
end

Docks.dock(player)
-- Someone who hops out, in again and out again gets in at once every time, and is out again within a second.
assert(Docks.board(player), "They can get in")
press()
assert(Docks.isDocked(player), "The first leave happens at once")
assert(Docks.board(player), "They can get straight back in")
pass(0.3)
press()
pass(1)
assert(Docks.isDocked(player), "A second leave right away is answered late, not dropped")
assert(Docks.board(player), "They can get in again")

-- A client that gets in and out nonstop for 10 seconds.
pass(10)
local before = builds
for _ = 1, 200 do
	Docks.board(player)
	press()
	press()
	pass(0.05)
end
assert(builds - before <= 11, `The mech was built {builds - before} times in 10 seconds`)

-- A leave that was waiting doesn't throw them out of a mech they got into afterwards.
pass(10)
Docks.board(player)
press()
Docks.board(player)
press()
-- A match or a death docks them, and they get in again before the waiting leave runs.
Docks.dock(player)
Docks.board(player)
pass(2)
assert(not Docks.isDocked(player), "The new mech is not the one they asked to leave")

-- The builder asks for the parts and the build. Each answer sends all of it, so nonstop asking stops being answered.
local invoke: { [string]: any } = {}
local answered = 0
server("src/server/Remotes/Hangar.luau", {
	BuildRules = {},
	ColorLocks = {},
	Levels = {},
	MechLayout = {},
	Paint = {},
	SaveRecord = {},
	Docks = Docks,
	Funnels = {},
	PlayerData = {
		wait = function()
			return { owned = {}, builds = { {} }, selected = 1, schemes = {} }
		end,
	},
}, { Players = players }, function()
	local made: any = {}
	return setmetatable(made, {
		__newindex = function(_, key: string, value: any)
			if key == "Name" then
				invoke[value] = made
			end
			rawset(made, key, value)
		end,
	})
end).start()
local function load(): boolean
	return invoke.LoadBuild.OnServerInvoke(player) ~= nil
end
assert(load() and load() and load(), "Opening the builder a few times in a row is always answered")
for _ = 1, 500 do
	if load() then
		answered += 1
	end
end
assert(answered < 20, `500 requests at once got {answered} answers`)
pass(3)
assert(load(), "A moment later it is answered again")

print("Rig remote tests passed")
