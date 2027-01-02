--!strict
-- A player with only a controller can close the card for a day's match reward. The real card and the real Pad module
-- run here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Enum, UDim2 = roblox.Enum, roblox.UDim2

-- Something with attributes, signals and children that takes any property.
local function thing(kind: string): any
	local values: { [string]: any }, signals: { [string]: any } = {}, {}
	local function signal(name: string): any
		if not signals[name] then
			local listeners: { (...any) -> () } = {}
			signals[name] = {
				Connect = function(_, listener)
					table.insert(listeners, listener)
				end,
				fire = function(...)
					for _, listener in listeners do
						listener(...)
					end
				end,
			}
		end
		return signals[name]
	end
	local item: any = {
		kind = kind,
		children = {},
		Visible = true,
		Enabled = true,
		Selectable = true,
		AbsolutePosition = roblox.Vector2.new(0, 0),
		AbsoluteSize = roblox.Vector2.new(100, 40),
		Activated = signal("Activated"),
		Destroying = signal("Destroying"),
		WaitForChild = function() end,
		GetAttribute = function(_, name)
			return values[name]
		end,
		SetAttribute = function(_, name, value)
			values[name] = value
			signal(name).fire()
		end,
		GetAttributeChangedSignal = function(_, name)
			return signal(name)
		end,
		GetPropertyChangedSignal = function(_, name)
			return signal(name)
		end,
	}
	function item.IsA(_, name: string)
		return if name == "ScreenGui"
			then kind == "ScreenGui"
			elseif name == "GuiButton" then kind == "TextButton"
			else kind ~= "ScreenGui"
	end
	function item.IsDescendantOf(_, other)
		local at = item.Parent
		while at do
			if at == other then
				return true
			end
			at = at.Parent
		end
		return false
	end
	function item.GetDescendants()
		return item.children
	end
	function item.FindFirstAncestorWhichIsA() end
	item.FindFirstAncestorOfClass = item.FindFirstAncestorWhichIsA
	return item
end

local player, state = thing("Player"), thing("Folder")
local GuiService: any = { MenuIsOpen = false }
local bound: { [string]: any } = {}
local heartbeat = thing("Heartbeat").Activated
local scene, reveal = false, false
local gui: any, card: any, nice: any = nil, nil, nil

local function under(parent: any, kind: string): any
	local made = thing(kind)
	made.Parent = parent
	if parent and parent.children then
		table.insert(parent.children, made)
	end
	return made
end

local modules: { [string]: any } = {
	MatchRewards = require("../src/shared/MatchRewards"),
	PadPick = require("../src/shared/PadPick"),
	KeyNames = {
		onPad = function()
			return true
		end,
	},
	AfterDeath = {
		wasShown = function()
			return false
		end,
	},
	CrateScene = {
		isPlaying = function()
			return scene
		end,
	},
	RevealScreen = {
		isOpen = function()
			return reveal
		end,
	},
	GameSounds = {
		play = function()
			return true
		end,
	},
	TvScale = {
		fit = function() end,
		size = function()
			return roblox.Vector2.new(1920, 1022)
		end,
		at = function(value)
			return value
		end,
		now = function()
			return 1
		end,
	},
	UiImages = { scrapReward = function() end },
	UiSparks = { bed = function() end, burst = function() end },
	PartPreview = { crate = function() end },
	ShopUi = {
		tint = function() end,
		fade = function() end,
		text = function(size)
			return size
		end,
		tall = function(size)
			return size
		end,
		colors = { steel = roblox.Color3.new(), meter = roblox.Color3.new(), scrap = roblox.Color3.new() },
		fonts = {},
		panel = function(parent)
			card = under(parent, "Frame")
			return card
		end,
		label = function(parent)
			return under(parent, "TextLabel")
		end,
		outline = function() end,
		fitText = function() end,
		stroke = function() end,
		corner = function()
			return {}
		end,
		bar = function()
			return { frame = {}, set = function() end }
		end,
		button = function(parent)
			nice = under(parent, "TextButton")
			return nice
		end,
	},
}
local shared = {
	WaitForChild = function(_, name)
		return name
	end,
}
local services: { [string]: any } = {
	Players = { LocalPlayer = player },
	ReplicatedStorage = {
		WaitForChild = function(_, name)
			return if name == "MatchState" then state else shared
		end,
		FindFirstChild = function()
			return state
		end,
	},
	TweenService = {
		Create = function()
			return { Play = function() end }
		end,
	},
	GuiService = GuiService,
	RunService = { Heartbeat = heartbeat },
	UserInputService = { GetFocusedTextBox = function() end },
	ContextActionService = {
		BindAction = function() end,
		BindActionAtPriority = function(_, name, run)
			bound[name] = run
		end,
		UnbindAction = function(_, name)
			bound[name] = nil
		end,
	},
}
local function load(path: string): any
	return luau.load(luau.compile(fs.readFile(path)), {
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
				return modules[name]
			end,
			Instance = {
				new = function(kind)
					local made = thing(kind)
					if kind == "ScreenGui" then
						gui = made
					end
					return made
				end,
			},
			Enum = Enum,
			Vector2 = roblox.Vector2,
			UDim2 = UDim2,
			UDim = roblox.UDim,
			Color3 = roblox.Color3,
			TweenInfo = { new = function() end },
			workspace = {
				WaitForChild = function()
					return { FindFirstChild = function() end }
				end,
			},
			task = { wait = coroutine.yield, delay = function() end },
		},
	})()
end
local Pad = load("src/client/Pad.luau")
modules.Pad = Pad
Pad.start()
coroutine.wrap(load("src/client/MatchRewardPopup.luau").start)()

local function step()
	heartbeat.fire(1 / 60)
end
local function press(key: any)
	local run = bound.PadWindow
	assert(run, "The controller has no buttons for the card")
	run("PadWindow", Enum.UserInputState.Begin, { KeyCode = key })
	step()
end
local function isShown(): boolean
	return gui.Enabled ~= false and card.Visible ~= false
end
-- A match that the player survived ends and earns the first reward.
local function earn()
	GuiService.SelectedObject = nil
	state:SetAttribute("Phase", "Launch")
	player:SetAttribute("EarnedMatchRewards", nil)
	state:SetAttribute("Phase", "Fight")
	state:SetAttribute("Phase", "End")
	player:SetAttribute("EarnedMatchRewards", "1")
	-- The results close.
	state:SetAttribute("Phase", "Break")
	step()
end

earn()
assert(isShown(), "No card")
assert(GuiService.SelectedObject == nice, "A controller can't reach Nice!")
press(Enum.KeyCode.ButtonB)
assert(not isShown(), "B doesn't close the card")

-- Pressing the button gives the controller back to the game.
earn()
nice.Activated.fire()
step()
assert(not isShown() and bound.PadWindow == nil, "The closed card keeps the controller")

-- A crate's scene and the screen with its parts cover the card, so it waits for them.
scene = true
earn()
assert(GuiService.SelectedObject ~= nice, "The controller went to a card that the crate's scene covers")
scene, reveal = false, true
step()
assert(GuiService.SelectedObject ~= nice, "The controller went to a card under the new parts")
reveal = false
step()
assert(GuiService.SelectedObject == nice, "The controller doesn't come back to the card")

print("matchRewardPad: ok")
