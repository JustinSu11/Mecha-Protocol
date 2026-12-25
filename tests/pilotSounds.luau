--!strict
-- The pilot hears once when the squad spots an enemy. The game's own code runs here on stand-ins for Roblox's objects.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local GameSound = require("../src/shared/GameSound")

local mechs: { [string]: { isArmed: boolean } } = {}
local function findMech(_, name: string): any
	local mech = mechs[name]
	return mech
		and {
			GetAttribute = function(_, key: string)
				return if key == "Armed" then mech.isArmed else nil
			end,
		}
end

local tell: any
local tags = {
	IsA = function()
		return true
	end,
	OnClientEvent = {
		Connect = function(_, run)
			tell = run
		end,
	},
}
local services: { [string]: any } = {
	Players = { LocalPlayer = { UserId = 7 } },
	ReplicatedStorage = {
		WaitForChild = function(_, name: string)
			return if name == "Tags"
				then tags
				else {
					WaitForChild = function(_, module: string)
						return module
					end,
				}
		end,
	},
}
local heard = 0
local modules: { [string]: any } = {
	Spotting = {},
	GameSounds = {
		play = function(name: string)
			assert(name == "Spotted" and GameSound.list[name], `{name} is heard`)
			assert(not GameSound.list[name].farthest, "Everybody hears it")
			heard += 1
		end,
	},
}
luau.load(fs.readFile("src/client/PilotSounds.luau"), {
	debugName = "PilotSounds",
	environment = setmetatable({
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name: string)
					return name
				end,
			},
		},
		workspace = {
			WaitForChild = function()
				return { FindFirstChild = findMech }
			end,
		},
		require = function(name: string)
			return modules[name]
		end,
	}, { __index = getfenv() }) :: any,
})().start()

-- Whether these tags are heard. Friends always have a tag.
local function isHeard(ids: { [string]: "friend" | "enemy" }): boolean
	local before = heard
	local list = {}
	for id, kind in ids do
		table.insert(list, { id = id, isFriend = kind == "friend" })
	end
	tell(list)
	assert(heard - before <= 1, "Several at once are heard more than once")
	return heard > before
end

assert(not isHeard({ Early = "enemy" }), "It is heard without a mech")
mechs["7"] = { isArmed = false }
assert(not isHeard({ Hangar = "enemy" }), "It is heard in the hangar")
mechs["7"].isArmed = true
assert(not isHeard({ Ally = "friend" }), "A friend's tag is heard")
assert(isHeard({ Ally = "friend", Foe = "enemy" }), "The first enemy")
assert(not isHeard({ Foe = "enemy" }), "An enemy that is still spotted is heard again")
assert(isHeard({ Foe = "enemy", Other = "enemy", Third = "enemy" }), "Two more at once")
isHeard({})
assert(isHeard({ Foe = "enemy" }), "An enemy that is spotted again")
mechs["7"] = nil
assert(not isHeard({ Foe = "enemy", Late = "enemy" }), "Whoever watches the fight from a seat hears it")
print("ok: the pilot hears once when the squad spots an enemy")
