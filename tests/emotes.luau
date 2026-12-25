--!strict
-- The emote wheel, from docs/screens/emotes: eight free emotes, with Squad up at the top.
local Emotes = require("../src/shared/Emotes")

assert(#Emotes.list == 8, "The wheel has eight places")
assert(Emotes.list[1].id == Emotes.SQUAD_UP, "Squad up is at the top")
local labels = { "Squad up", "Wave", "Point", "Cheer", "Laugh", "Dance", "Groove", "Shuffle" }
local seen: { [string]: boolean } = {}
for index, emote in Emotes.list do
	assert(emote.label == labels[index], `Place {index} has {emote.label}`)
	assert(not seen[emote.id], `{emote.id} is there twice`)
	seen[emote.id] = true
	-- Only the raised arm is made in code.
	assert((emote.animation == nil) == (emote.id == Emotes.SQUAD_UP), `{emote.label} doesn't move`)
end

local function ids(emotes: { Emotes.Emote }): string
	local list: { string } = {}
	for index, emote in emotes do
		list[index] = emote.id
	end
	return table.concat(list, " ")
end
local standard = ids(Emotes.list)
assert(ids(Emotes.sorted({})) == standard, "A new player doesn't have the standard wheel")
-- Pick an emote, then its place: the two swap, and the rest stay.
local moved = Emotes.moved({}, "Cheer", 1)
assert(table.concat(moved, " ") == "Cheer Wave Point SquadUp Laugh Dance Groove Shuffle")
assert(ids(Emotes.sorted(moved)) == table.concat(moved, " "), "The wheel ignores the player's order")
assert(table.concat(Emotes.moved(moved, "Cheer", 4), " ") == standard, "Swapping back doesn't bring the old wheel back")
assert(table.concat(Emotes.moved({}, "Cheer", 9), " ") == standard, "An emote left the wheel")
-- An order from before an emote was added or taken out still shows every emote once.
assert(ids(Emotes.sorted({ "Wave", "Gone", "Wave" })) == "Wave SquadUp Point Cheer Laugh Dance Groove Shuffle")

-- What a client sends counts only if it names every emote once.
local read = Emotes.readOrder(moved)
assert(read and table.concat(read, " ") == table.concat(moved, " "))
for name, sent in
	{
		text = "Wave",
		few = { "Wave" },
		twice = { "Wave", "Wave", "Point", "Cheer", "Laugh", "Dance", "Groove", "Shuffle" },
		unknown = { "Hack", "Wave", "Point", "Cheer", "Laugh", "Dance", "Groove", "Shuffle" },
		numbers = { 1, 2, 3, 4, 5, 6, 7, 8 },
	} :: { [string]: unknown }
do
	assert(Emotes.readOrder(sent) == nil, `The server took a wheel with {name}`)
end
-- Plugging into the mech at the rig ends a dance, also without a step. Runs the real src/client/Emotes.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local beat: () -> ()
local stopped = 0
local options: { any }
local onPress: (string, unknown) -> ()
local track = {
	Play = function() end,
	Stop = function()
		stopped += 1
	end,
	Destroy = function() end,
	Ended = { Once = function() end },
}
local root = { Anchored = false }
local humanoid = {
	Health = 100,
	RootPart = root,
	MoveDirection = { Magnitude = 0 },
	Jump = false,
	IsDescendantOf = function()
		return true
	end,
	FindFirstChildOfClass = function()
		return {
			LoadAnimation = function()
				return track
			end,
		}
	end,
}
local statsLink = { canOpen = true }
local modules: { [unknown]: any } = {
	Emotes = Emotes,
	EmoteFigure = { load = function() end },
	EmoteScreen = {
		order = function()
			return Emotes.list
		end,
	},
	SquadSigns = { stop = function() end },
	StatsLink = statsLink,
	TouchButtons = {
		bind = function(_, _, _, run)
			onPress = run
		end,
		unbind = function() end,
	},
	Track = { screen = function() end },
	Wheel = {
		create = function()
			return {
				show = function(shown)
					options = shown
				end,
				hide = function() end,
				isShown = function()
					return false
				end,
			}
		end,
	},
}
local named = {
	WaitForChild = function(_, name: string)
		return name
	end,
}
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			Character = {
				FindFirstChildOfClass = function()
					return humanoid
				end,
			},
		},
	},
	ReplicatedStorage = {
		WaitForChild = function()
			return named
		end,
		GetAttribute = function()
			return true
		end,
	},
	RunService = {
		Heartbeat = {
			Connect = function(_, run)
				beat = run
			end,
		},
	},
}
local states = {
	UserInputState = { Begin = {} },
	ContextActionResult = { Sink = {} },
	AnimationPriority = { Action = {} },
	KeyCode = {},
}
local Screen = luau.load(fs.readFile("src/client/Emotes.luau"), {
	debugName = "Emotes",
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = { Parent = named },
		require = function(name: string)
			return modules[name]
		end,
		task = { spawn = function() end },
		Instance = {
			new = function()
				return {}
			end,
		},
		Enum = states,
	},
})()
Screen.start()
beat()
onPress("Emote", states.UserInputState.Begin)
for index, emote in Emotes.list do
	if emote.id == "Dance" then
		options[index].act()
	end
end
beat()
assert(stopped == 0, "a pilot who stands doesn't dance")
-- Justin on 2026-12-25: "No sound unless emote has a sound", and none of them has one.
assert(not string.find(fs.readFile("src/client/Emotes.luau"), "GameSounds", 1, true), "An emote makes a sound")
-- At the rig the server holds the body still and no key is down. The buttons for on foot go away.
root.Anchored, statsLink.canOpen = true, false
beat()
beat()
assert(stopped == 1, "the pilot keeps dancing in the rig")
print("ok: the emotes on the wheel")
