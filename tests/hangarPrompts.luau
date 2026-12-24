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
	ProximityPromptService = {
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
local results = false
local modules: { [string]: any } = {
	HangarMenu = {
		isOpen = function()
			return false
		end,
		showsResults = function()
			return results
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
	PromptPanel = {
		create = function(prompt)
			local plate: any = { AddTag = function() end }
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
