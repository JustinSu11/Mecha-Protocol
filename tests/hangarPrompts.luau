--!strict
-- The hangar's prompts, such as CLIMB IN, stand in a row at the bottom of the screen: 96 pixels up on a PC, as in the
-- design's hangar frame, and never under the card that shows after a death. Nobody sees another pilot's prompts.
-- Watching a fight, E goes to the next mech. On 2026-12-24 it also plugged the player into their own mech, because their
-- pilot was still near their rig. So the prompts are out of reach while watching, and back afterwards.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local watching: string? = nil
local card, fight = 0, 0
local screen = { X = 1280, Y = 720 }
local show: ((any, any) -> ())? = nil
local leave: ((any) -> ())? = nil
-- Everything that `Instance.new` made, by class.
local made: { [string]: any } = {}
local function new(class: string): any
	made[class] = {}
	return made[class]
end
-- The player's own prompt for building, what the player holds and how often the builder opened.
local tagged: { any } = {}
local input = roblox.Enum.PreferredInput.Touch
local opened = 0
-- The plates in the row now, by prompt.
local plates: { [any]: any } = {}
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			UserId = 7,
			GetAttribute = function()
				return watching
			end,
			WaitForChild = function() end,
		},
	},
	CollectionService = {
		GetTagged = function(_, tag: string)
			return if tag == "BuildPrompt" then tagged else {}
		end,
	},
	UserInputService = setmetatable({}, {
		__index = function()
			return input
		end,
	}),
	ProximityPromptService = {
		Enabled = true,
		PromptShown = {
			Connect = function(_, listener)
				show = listener
			end,
		},
		PromptHidden = {
			Connect = function(_, listener)
				leave = listener
			end,
		},
	},
}
local results, reward, menu = false, false, 0
local modules: { [string]: any } = {
	HangarMenu = {
		isOpen = function()
			return false
		end,
		showsResults = function()
			return results
		end,
		foldEnds = function()
			return menu
		end,
	},
	MatchRewardPopup = {
		isOpen = function()
			return reward
		end,
	},
	AfterDeath = {
		room = function()
			return card
		end,
	},
	FightButton = {
		room = function()
			return fight
		end,
	},
	Builder = {
		open = function()
			opened += 1
		end,
	},
	PromptPanel = {
		HEIGHT = 44,
		create = function(prompt)
			local plate: any = { AddTag = function() end }
			plate.Activated = {
				Connect = function(_, press)
					plate.press = press
				end,
			}
			function plate.Destroy()
				plates[prompt] = nil
			end
			plates[prompt] = plate
			return plate
		end,
	},
	ShopUi = {
		pick = function(pc: number)
			return pc
		end,
		list = function()
			return {}
		end,
		hug = function() end,
	},
	TvScale = {
		fit = function() end,
		size = function()
			return screen
		end,
	},
}
local HangarPrompts = luau.load(luau.compile(fs.readFile("src/client/HangarPrompts.luau")), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name)
			return modules[name] or {
				isOpen = function()
					return false
				end,
			}
		end,
		task = {
			wait = function()
				coroutine.yield()
			end,
		},
		Instance = { new = new },
		Enum = roblox.Enum,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
	},
})()
local loop = coroutine.create(HangarPrompts.start)
local function look()
	assert(coroutine.resume(loop))
end
local function promptOf(owner: number?): any
	return {
		Name = "PilotPrompt",
		MaxActivationDistance = 10,
		UIOffset = roblox.Vector2.zero,
		GetAttribute = function()
			return owner
		end,
	}
end

look()
local prompt, others = promptOf(7), promptOf(8)
local shown = assert(show, "Nothing listens for prompts") :: (any, any) -> ()
local left = assert(leave, "Nothing notices that a prompt is gone") :: (any) -> ()
shown(prompt, nil)
look()
assert(prompt.MaxActivationDistance == 10, "The player can't get into their mech")
assert(plates[prompt] and plates[prompt].Parent == made.Frame, "The rig's prompt isn't on the screen")
shown(others, nil)
assert(others.MaxActivationDistance == 0 and not plates[others], "A pilot sees another pilot's prompt")

local function bottom(): number
	look()
	return -made.Frame.Position.Y.Offset
end
assert(bottom() == 96, `The prompts are {bottom()} pixels up, not 96`)
card = 208
assert(bottom() > 208, "The prompts are under the card that shows after a death")
-- Whatever comes up above them has to know how high they reach. The row is as high as the screen here.
assert(HangarPrompts.room() == bottom() + screen.Y, "Nobody else knows how much room the prompts take")
card = 0
-- And above the FIGHT button.
fight = 134
look()
assert(bottom() > 134, "The prompts are under the FIGHT button")
fight = 0
screen = { X = 390, Y = 844 }
assert(bottom() >= 170, "The prompts are between the thumbs of an upright phone")
screen = { X = 1280, Y = 720 }

watching = "8"
look()
assert(prompt.MaxActivationDistance == 0, "E gets a spectator into their own mech")
left(prompt)
assert(not plates[prompt], "The prompt stays on the screen while watching")
look()
assert(HangarPrompts.room() == 0, "Prompts that are gone still take up room")
watching = nil
look()
assert(prompt.MaxActivationDistance == 10, "After watching, the player can't get into their mech")

-- After a match on 2026-12-24, CLIMB IN lay over the buttons of the results, and E climbed in behind them.
shown(prompt, nil)
results = true
look()
assert(prompt.MaxActivationDistance == 0, "E gets a player into their mech behind the match results")
left(prompt)
assert(not plates[prompt], "CLIMB IN lies over the match results")
results = false
look()
assert(prompt.MaxActivationDistance == 10, "After the results, the player can't get into their mech")
-- The reward of a match opens right after them, and CLIMB IN lay under its button on an iPhone 14 (2026-12-27).
shown(prompt, nil)
reward = true
look()
assert(prompt.MaxActivationDistance == 0, "E gets a player into their mech behind their reward")
left(prompt)
assert(not plates[prompt], "CLIMB IN lies under the match's reward")
reward = false
look()
assert(prompt.MaxActivationDistance == 10, "After the reward, the player can't get into their mech")

-- On a small phone held sideways the open menu lay over half of CLIMB IN. The row is 96 up and a prompt 44 high, so on a
-- screen 720 high it starts at 580.
shown(prompt, nil)
menu = 580
look()
assert(prompt.MaxActivationDistance == 10 and plates[prompt], "CLIMB IN goes away though the open menu ends above it")
menu = 581
look()
left(prompt)
assert(not plates[prompt], "CLIMB IN sticks out from under the open menu")
menu = 0
look()
assert(prompt.MaxActivationDistance == 10, "After the menu, the player can't get into their mech")

-- In Studio on 2026-12-24, BUILD was missing on an upright iPhone while the pilot stood beside the console: Roblox hides a
-- prompt whose place is off the screen, 6 studs away here. The plate shows anyway and opens the builder.
local build = {
	Name = "BuildPrompt",
	UIOffset = roblox.Vector2.zero,
	Enabled = true,
	MaxActivationDistance = 10,
	Parent = {
		Position = roblox.Vector3.new(6, 0, 0),
		IsA = function()
			return true
		end,
	},
	IsA = function()
		return true
	end,
	GetAttribute = function()
		return 7
	end,
}
tagged = { build }
local pilot = { PrimaryPart = { Position = roblox.Vector3.zero } }
services.Players.LocalPlayer.Character = pilot
look()
assert(plates[build], "BUILD is missing while its console is off the screen")
plates[build].press()
assert(opened == 1, "BUILD doesn't open the builder")
-- Not over the builder, a fight that is being watched or another player's console, and not from too far away.
services.ProximityPromptService.Enabled = false
look()
assert(not plates[build], "BUILD stays over the open builder")
services.ProximityPromptService.Enabled = true
watching = "8"
look()
assert(not plates[build], "BUILD shows over a watched fight")
watching = nil
results = true
look()
assert(not plates[build], "BUILD lies over the match results")
results = false
pilot.PrimaryPart.Position = roblox.Vector3.new(-5, 0, 0)
look()
assert(not plates[build], "BUILD shows 11 studs away from the console")
pilot.PrimaryPart.Position = roblox.Vector3.zero
build.GetAttribute = function()
	return 8
end
look()
assert(not plates[build], "BUILD shows at another player's console")
build.GetAttribute = function()
	return 7
end
-- A key only works while Roblox shows the prompt, so a PC doesn't promise one.
input = roblox.Enum.PreferredInput.KeyboardAndMouse
look()
assert(not plates[build], "A PC shows a key that does nothing")

-- Roblox draws its own black prompt for every one that doesn't say Custom.
local function check(folder: string)
	for _, name in fs.readDir(folder) do
		local path = `{folder}/{name}`
		if fs.isDir(path) then
			check(path)
			continue
		end
		local source = fs.readFile(path)
		local _, prompts = string.gsub(source, 'Instance%.new%("ProximityPrompt"%)', "")
		local _, custom = string.gsub(source, "%.Style = Enum%.ProximityPromptStyle%.Custom", "")
		assert(prompts == custom, `{path}: a prompt looks like Roblox's own`)
	end
end
check("src")

-- The server doesn't trust that. Pressed together with WATCH, E still got them into their mech, and took the seat along.
local docks = fs.readFile("src/server/Docks.luau")
local from = assert(string.find(docks, "function Docks.board", 1, true))
local to = assert(string.find(docks, "bay.piloting = true", from, true))
local before = string.sub(docks, from, to)
assert(string.find(before, '"Watching") ~= nil', 1, true), "The server lets a spectator pilot")
assert(string.find(before, "humanoid.SeatPart", 1, true), "The server lets someone in a seat pilot")

print("hangarPrompts: ok")
