--!strict
-- The archive takes one upload every 30 seconds. A refused or failed try uploads nothing, so the player can put it right
-- and try again a moment later, while nonstop tries still don't reach the text filter. Runs the real Tablet remote.
local Archive = require("../src/shared/Archive")
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local now = 100
-- How often a name went to the text filter.
local filtered = 0
local unfinished, broken = false, false
local remote: any = {}
local modules: { [string]: any } = {
	Archive = Archive,
	BuildRules = {
		problems = function()
			return if unfinished then { "No weapon" } else {}
		end,
	},
	MechLayout = {
		problems = function()
			return {}
		end,
	},
	PlayerData = {
		get = function()
			return { builds = { {} }, selected = 1, owned = {} }
		end,
	},
	Showcase = {
		start = function() end,
		uploads = function()
			return {}
		end,
		upload = function(_, name: string): string?
			filtered += 1
			assert(not broken, "The data store is down")
			return if name == "bad" then "That name can't be used" else nil
		end,
	},
}
local services: { [string]: any } = {
	Players = { PlayerRemoving = { Connect = function() end } },
	ReplicatedStorage = { Shared = { Archive = "Archive", BuildRules = "BuildRules", MechLayout = "MechLayout" } },
}
luau.load(fs.readFile("src/server/Remotes/Tablet.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = { Parent = { Parent = { PlayerData = "PlayerData", Showcase = "Showcase" } } },
		require = function(name: string)
			return modules[name]
		end,
		Instance = {
			new = function()
				return remote
			end,
		},
		os = {
			clock = function()
				return now
			end,
		},
		warn = function() end,
	},
})().start()

local player = { UserId = 1 }
local function upload(name: string): (boolean, any)
	return remote.OnServerInvoke(player, "upload", name)
end

local worked, problem = upload("bad")
assert(not worked and problem == "That name can't be used", "The filter refuses a name")
now += 5
assert(upload("Good Name"), "A new name a few seconds later is uploaded")
now += 25
assert(not upload("Second"), "Uploads are still 30 seconds apart")
now += 6
assert(upload("Second"), "30 seconds after an upload, the next one works")

-- An unfinished mech, then finished.
now += 60
unfinished = true
assert(not upload("Third"), "An unfinished mech is refused")
unfinished = false
now += 5
assert(upload("Third"), "The finished mech is uploaded a few seconds later")

-- The data store fails once.
now += 60
broken = true
assert(not upload("Fourth"), "The store is down")
broken = false
now += 5
assert(upload("Fourth"), "It works again a few seconds later")

-- A client that tries a refused name 10 times a second for a minute.
now += 60
filtered = 0
for _ = 1, 600 do
	now += 0.1
	upload("bad")
end
assert(filtered <= 30, `The text filter was asked {filtered} times in a minute`)

print("Upload wait tests passed")
