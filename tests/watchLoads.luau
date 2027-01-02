--!strict
-- Someone in a spectator seat sees the mech they picked, however far away it fights. Roblox only loads what is near, and
-- moving the focus alone left mechs 5,000 studs away out for good (seen in the shared place on 2026-12-24). So the watched
-- mech has to be kept on their device, and only that one. Runs the real Spectators.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local ticks: { thread } = {}
local spawned: { thread } = {}
local function start(run: (...any) -> (), ...: any)
	local thread = coroutine.create(run)
	table.insert(spawned, thread)
	assert(coroutine.resume(thread, ...))
end
-- One check of all seats.
local function tick()
	local waiting = ticks
	ticks = {}
	for _, thread in waiting do
		assert(coroutine.resume(thread))
	end
end

local later: { { seconds: number, run: () -> () } } = {}

local fighters: { any } = {}
local function newMech(name: string): any
	local mech: any = { Name = name, Parent = true, viewers = {}, ModelStreamingMode = "Atomic" }
	mech.PrimaryPart = { Position = name }
	-- Who gets told when it leaves the world.
	mech.watchers = {}
	mech.AncestryChanged = {
		Connect = function(_, run)
			local connection = {
				Disconnect = function()
					mech.watchers[run] = nil
				end,
			}
			mech.watchers[run] = true
			return connection
		end,
	}
	mech.IsA = function(_, class: string)
		return class == "Model"
	end
	mech.GetAttribute = function(_, _: string)
		return true
	end
	mech.AddPersistentPlayer = function(self, player)
		assert(self.ModelStreamingMode == "PersistentPerPlayer", "Roblox ignores the viewers of any other model")
		self.viewers[player] = true
	end
	mech.RemovePersistentPlayer = function(self, player)
		assert(self.Parent, "A destroyed mech can't be changed")
		self.viewers[player] = nil
	end
	table.insert(fighters, mech)
	return mech
end
local function destroy(mech: any)
	mech.Parent = nil
	table.remove(fighters, assert(table.find(fighters, mech)))
	for run in table.clone(mech.watchers) do
		run()
	end
end

local character: any = {
	IsA = function()
		return true
	end,
	FindFirstChild = function() end,
	FindFirstChildOfClass = function() end,
}
local attributes: { [string]: any } = {}
local asked: { string } = {}
-- While the ground loads slowly: what waits for it.
local isSlow, loading = false, {} :: { thread }
-- Where the world keeps loading while the view stays at a wreck.
local held: { any } = {}
local player: any = {
	UserId = 1,
	Character = character,
	Parent = true,
	GetAttribute = function(_, name: string)
		return attributes[name]
	end,
	SetAttribute = function(_, name: string, value: any)
		attributes[name] = value
	end,
	RequestStreamAroundAsync = function(_, where: string)
		table.insert(asked, where)
		if isSlow then
			table.insert(loading, coroutine.running())
			coroutine.yield()
		end
	end,
}
local changed: () -> ()
local seat: any = {
	IsA = function()
		return true
	end,
	FindFirstChild = function() end,
	GetPropertyChangedSignal = function()
		return {
			Connect = function(_, run)
				changed = run
			end,
		}
	end,
}
local folder = {
	GetChildren = function()
		return { seat }
	end,
}
local ring = {
	FindFirstChild = function()
		return folder
	end,
}
local yard: any = {
	FindFirstChild = function()
		return ring
	end,
}

local services: { [string]: any } = {
	Players = {
		GetPlayerFromCharacter = function()
			return player
		end,
		GetPlayerByUserId = function() end,
		PlayerRemoving = { Connect = function() end },
	},
	ReplicatedStorage = { FindFirstChild = function() end },
}
local modules: { [string]: any } = {
	Docks = {
		piloted = function()
			return true
		end,
		bringHome = function() end,
	},
	-- Nobody in the fight is a squadmate or a friend. Whom one sees first is in tests/downtime.luau.
	FriendsHere = {
		are = function()
			return false
		end,
	},
	Squads = { side = function() end },
	WatchList = require("../src/server/WatchList"),
	WreckSpot = {
		hold = function(who: any, place: any)
			table.insert(held, place)
			who.ReplicationFocus = "wreck"
		end,
	},
}
local Spectators: any = luau.load(fs.readFile("src/server/Spectators.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = {
			Parent = {
				Docks = "Docks",
				FriendsHere = "FriendsHere",
				Squads = "Squads",
				WatchList = "WatchList",
				WreckSpot = "WreckSpot",
			},
		},
		require = function(name: string)
			return modules[name]
		end,
		Enum = { ModelStreamingMode = { PersistentPerPlayer = "PersistentPerPlayer" } },
		workspace = {
			FindFirstChild = function()
				return {
					GetChildren = function()
						return fighters
					end,
				}
			end,
		},
		task = {
			spawn = start,
			defer = start,
			delay = function(seconds: number, run: () -> ())
				table.insert(later, { seconds = seconds, run = run })
			end,
			wait = function()
				table.insert(ticks, coroutine.running())
				coroutine.yield()
			end,
		},
		warn = error,
	},
})()

local function onDevice(): string
	local names: { string } = {}
	for _, mech in fighters do
		if mech.viewers[player] then
			table.insert(names, mech.Name)
		end
	end
	return table.concat(names, " ")
end

local a, b = newMech("A"), newMech("B")
local c = newMech("C")
Spectators.start(yard)
assert(onDevice() == "", "A mech is kept for someone who doesn't watch")
seat.Occupant = { Parent = character }
changed()
assert(attributes.Watching == "A" and onDevice() == "A", `Sat down to watch A, but {onDevice()} is loaded`)
tick()
tick()
assert(onDevice() == "A" and #asked == 1, "The ground around a mech is asked for again and again")

Spectators.switch(player, 1)
assert(attributes.Watching == "B" and onDevice() == "B", `Switched to B, but {onDevice()} is loaded`)
assert(asked[2] == "B", "The ground around B isn't asked for")
Spectators.switch(player, -1)
assert(onDevice() == "A", `Switched back to A, but {onDevice()} is loaded`)

-- The watched mech explodes, so the next one takes its place.
destroy(a)
tick()
assert(attributes.Watching == "B" and onDevice() == "B", `A exploded, but {onDevice()} is loaded instead of B`)

-- In Studio on 2026-12-25 the view jumped to a mech far away when the watched one exploded, and Roblox stopped the device for
-- 3.5 seconds until the ground there had loaded. It stays at the wreck that long.
isSlow = true
destroy(b)
-- At once: a quarter of a second without the mech was enough to stop the device for up to 1.1 seconds.
assert(#held == 1 and player.ReplicationFocus == "wreck", "The world stops loading at the wreck until the next check")
tick()
tick()
assert(attributes.Watching == "B", "The view jumps to a mech whose ground isn't there yet")
assert(#held == 1 and held[1] == "B" and player.ReplicationFocus == "wreck", "The world doesn't stay at the wreck")
assert(onDevice() == "C" and asked[#asked] == "C", "The next mech doesn't load meanwhile")
assert(coroutine.resume(loading[1]))
tick()
assert(attributes.Watching == "C" and player.ReplicationFocus == c.PrimaryPart, "The view never gets to the next mech")
-- Whoever doesn't want to wait presses a button.
local d = newMech("D")
destroy(c)
tick()
assert(attributes.Watching == "C", "The view jumps to D, whose ground isn't there yet")
Spectators.switch(player, 1)
assert(attributes.Watching == "D" and player.ReplicationFocus == d.PrimaryPart, "The button waits for the ground too")
isSlow = false
newMech("E")

-- They stand up, and the mechs go on fighting.
seat.Occupant = nil
changed()
assert(attributes.Watching == nil and onDevice() == "", `{onDevice()} stays loaded after they stood up`)
assert(d.Parent, "Standing up destroyed a mech")
assert(next(d.watchers) == nil, "Someone who stood up still waits for the end of the mech they watched")
-- They walked into the seat, so they still stand in it. Roblox sits them down again after about 3 seconds.
assert(seat.Disabled == true and later[1].seconds > 3, "The seat takes them again before they can walk off")
later[1].run()
assert(seat.Disabled == false, "Nobody can sit in the seat anymore")

print("ok: a watched mech is kept on the spectator's device, only that one, and a seat lets people go")
