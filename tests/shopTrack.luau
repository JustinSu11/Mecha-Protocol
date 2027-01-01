--!strict
-- Runs the real src/server/Remotes/Track.luau, RobuxShop.luau and src/client/Track.luau against stand-ins: what a
-- client may report, how often, and what a closed purchase window does.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local TrackingPlan = require("../src/shared/TrackingPlan")

local clock = 100
local heard: { string } = {}
local function count(text: string): number
	local found = 0
	for _, line in heard do
		if line == text then
			found += 1
		end
	end
	return found
end

-- Every call to Funnels is written down.
local funnels = setmetatable({}, {
	__index = function(_, call)
		return function(...)
			local words = { call }
			for at = 1, select("#", ...) do
				table.insert(words, tostring((select(at, ...))))
			end
			table.insert(heard, table.concat(words, " "))
		end
	end,
})

local remotes: { [string]: any } = {}
local connected: { [string]: (...any) -> () } = {}
local function signal(name: string): any
	return {
		Connect = function(_, run)
			connected[name] = run
		end,
	}
end
local player = { UserId = 1 }

local function load(path: string, services: any, modules: any, extra: any?): any
	local environment: any = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = { Parent = modules } },
		require = function(module)
			return module
		end,
		os = {
			clock = function()
				return clock
			end,
			time = os.time,
		},
		Instance = {
			new = function(class)
				local remote = setmetatable({}, {
					__newindex = function(self, key, value)
						rawset(self, key, value)
						if key == "Name" then
							remotes[value] = self
							if class == "RemoteEvent" then
								rawset(self, "OnServerEvent", signal(value))
							end
						end
					end,
				})
				return remote
			end,
		},
	}
	for key, value in extra or {} do
		environment[key] = value
	end
	return luau.load(fs.readFile(path), { environment = environment })()
end

local Track = load("src/server/Remotes/Track.luau", {
	Players = { PlayerRemoving = signal("left") },
	ReplicatedStorage = { Shared = { TrackingPlan = TrackingPlan } },
}, { Funnels = funnels })
Track.start()
local function report(name: any, what: any?)
	connected.ScreenOpened(player, name, what)
end
local who = tostring(player)

-- A player flipping tabs with no pause loses nothing.
report("Shop")
report("Crates")
report("Extras")
report("SiegeCannon", "Item")
assert(count(`screen {who} Shop false`) == 1 and count(`screen {who} Extras false`) == 1, table.concat(heard, "\n"))
assert(count(`item {who} SiegeCannon`) == 1)
-- Only names from the lists get through, and only text.
table.clear(heard)
report("Nowhere")
report(5)
report("Shop", 5)
report("Nowhere", "From")
report("Shop", "Anything")
assert(#heard == 0, table.concat(heard, "\n"))
report("Builder", "From")
report("", "Closed")
assert(count(`shopOpener {who} Builder`) == 1 and count(`closedShop {who}`) == 1)

-- No more than 10 in a second.
clock = 150
table.clear(heard)
for _ = 1, 30 do
	report("Shop")
end
assert(#heard == 10, `{#heard} reports got through in one second`)

-- After 20 screens in a minute the rest only keep the shop's visit going, and after 60 reports nothing is taken.
clock = 200
table.clear(heard)
for _ = 1, 70 do
	clock += 0.2
	report("Shop")
end
assert(count(`screen {who} Shop false`) == 20 and count(`screen {who} Shop true`) == 40, `{#heard} reports got through`)
-- Each close lets a new visit begin, so those are limited harder.
clock = 300
table.clear(heard)
for _ = 1, 40 do
	clock += 0.2
	report("", "Closed")
end
assert(count(`closedShop {who}`) == 10)

-- Roblox's window closed with nothing bought is counted. A purchase is not: only Receipts hears of those.
local RobuxShop = load("src/server/Remotes/RobuxShop.luau", {
	Players = {
		PlayerRemoving = signal("gone"),
		GetPlayerByUserId = function()
			return player
		end,
	},
	ReplicatedStorage = {
		Shared = { Looks = { list = {} }, Products = { list = { [5] = { kind = "Part", id = "SiegeCannon" } } } },
		FindFirstChild = function()
			return nil
		end,
	},
	MarketplaceService = { PromptProductPurchaseFinished = signal("window") },
}, {
	Funnels = funnels,
	Docks = {
		isOutOfMatch = function()
			return true
		end,
	},
	LimitedShop = {},
	MarketStock = {},
	PlayerData = {
		canBuy = function()
			return false
		end,
	},
	RandomItemPolicy = {},
})
RobuxShop.start()
-- A press the server says no to is counted as refused, with what it was for.
table.clear(heard)
assert(remotes.BuyProduct.OnServerInvoke(player, 5) == false)
assert(count(`refused {who} Part SiegeCannon`) == 1, table.concat(heard, "\n"))
table.clear(heard)
connected.window(1, 7, true)
assert(#heard == 0, "A window that says bought changes nothing")
connected.window(1, 7, false)
assert(count(`closedWindow {who} 7`) == 1)

-- The device's side: a screen that draws every second says an item once, and a scene that hides the shop for a moment
-- isn't the end of the visit.
local fired: { string } = {}
local remote = {
	IsA = function()
		return true
	end,
	FireServer = function(_, name, what)
		table.insert(fired, `{name} {what or ""}`)
	end,
}
local Client = load("src/client/Track.luau", {
	ReplicatedStorage = {
		WaitForChild = function()
			return remote
		end,
	},
	UserInputService = {},
}, {}, {
	task = {
		spawn = function(run)
			run()
		end,
	},
})
Client.screen("Crates")
Client.item("Rustbox")
Client.item("Rustbox")
Client.hold()
Client.closed()
Client.screen("Crates")
Client.closed()
Client.screen("Crates")
Client.item("Rustbox")
assert(
	table.concat(fired, "|") == "Crates |Rustbox Item|Crates | Closed|Crates |Rustbox Item",
	table.concat(fired, "|")
)

print("ok: the shop's reports are checked, limited and complete")
