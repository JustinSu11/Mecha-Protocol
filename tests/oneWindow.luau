-- One window at a time in the hangar: a window that opens from the edge takes the place of the Leaderboard, and the
-- Leaderboard's key doesn't open it behind a window. The windows are see-through, so the player's own name is off while
-- one is open, or it stands behind the text. The clan window keeps it, to show a new clan tag. Runs the real src/client/HangarMenu.luau and Tablet.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

-- A stand-in for anything on the screen: every field and method is there, and setting a property tells its listeners.
local function thing(fields: { [string]: any }?): any
	local values: { [string]: any } = fields or {}
	local listeners: { [string]: { any } } = {}
	local function signal(name: string)
		listeners[name] = listeners[name] or {}
		return {
			Connect = function(_, run)
				table.insert(listeners[name], run)
				return { Disconnect = function() end }
			end,
		}
	end
	local proxy = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key: string)
		if values[key] ~= nil then
			return values[key]
		elseif key == "Activated" or key == "InputBegan" or key == "Destroying" then
			return signal(key)
		elseif key == "GetPropertyChangedSignal" or key == "GetAttributeChangedSignal" then
			return function(_, name: string)
				return signal(name)
			end
		elseif key == "fire" then
			return function(name: string)
				for _, run in listeners[name] or {} do
					run()
				end
			end
		elseif key == "IsA" or key == "GetAttribute" or string.sub(key, 1, 9) == "FindFirst" then
			return function() end
		end
		values[key] = thing()
		return values[key]
	end
	function meta.__newindex(self, key: string, value: any)
		values[key] = value
		self.fire(key)
	end
	function meta.__call()
		return thing()
	end
	function meta.__add()
		return thing()
	end
	meta.__sub = meta.__add
	return proxy
end

local camera, humanoid = thing(), thing()
camera.CameraSubject, camera.CameraType = humanoid, "Custom"
local character = thing({
	FindFirstChildOfClass = function()
		return humanoid
	end,
})
-- The player stands in the hangar, beside their mech.
local mech = thing({ GetAttribute = function() end })
local mechs = thing({
	FindFirstChild = function()
		return mech
	end,
})
local attributes: { [string]: any } = {}
local player = thing({
	UserId = 1,
	Character = character,
	GetAttribute = function(_, name)
		return attributes[name]
	end,
	SetAttribute = function(_, name, value)
		attributes[name] = value
	end,
})
local keys: { [string]: any } = {}
local services: { [string]: any } = {
	Players = thing({ LocalPlayer = player }),
	ProximityPromptService = thing({ Enabled = true }),
	ContextActionService = thing({
		BindAction = function(_, name: string, run: any)
			keys[name] = run
		end,
	}),
}
local replicated = thing({
	WaitForChild = function(self, name: string)
		return if name == "Tablet"
			then thing({
				IsA = function()
					return true
				end,
			})
			elseif name == "Shared" then self
			else name
	end,
	FindFirstChild = function() end,
})
services.ReplicatedStorage = replicated

local modules: { [string]: any } = {}
local function load(name: string): any
	return luau.load(fs.readFile(`src/client/{name}.luau`), {
		debugName = name,
		environment = setmetatable({
			game = {
				GetService = function(_, service: string)
					return services[service] or thing()
				end,
			},
			workspace = {
				CurrentCamera = camera,
				WaitForChild = function()
					return mechs
				end,
				FindFirstChild = function()
					return mechs
				end,
			},
			script = {
				Parent = {
					WaitForChild = function(_, module: string)
						return module
					end,
				},
			},
			require = function(module: string)
				if not modules[module] then
					modules[module] = thing()
				end
				return modules[module]
			end,
			Instance = {
				new = function()
					return thing()
				end,
			},
			Enum = roblox.Enum,
			UDim = roblox.UDim,
			UDim2 = roblox.UDim2,
			Vector2 = roblox.Vector2,
			Color3 = roblox.Color3,
			CFrame = roblox.CFrame,
			task = {
				spawn = function() end,
				defer = function() end,
				delay = function() end,
				wait = function()
					return coroutine.yield()
				end,
			},
		}, { __index = getfenv() }),
	})()
end

for _, name in { "EdgeColumn", "PadPick", "PageFit" } do
	modules[name] = require(`../src/shared/{name}`) :: any
end
modules.CrateScene = {
	isPlaying = function()
		return false
	end,
}
modules.TvScale = {
	fit = function() end,
	now = function()
		return 1
	end,
	size = function()
		return roblox.Vector2.new(1920, 1080)
	end,
}
-- The edge buttons, by their name, and the frame of each window.
local buttons: { [string]: any } = {}
local windows: { [string]: any } = {}
modules.ShopUi = thing({
	tall = function(pixels)
		return pixels
	end,
	pick = function(pc)
		return pc
	end,
	button = function(_, text: string)
		local button = thing()
		buttons[text] = button
		return button
	end,
	window = function(_, name: string)
		local window = thing()
		windows[name] = window.frame
		return window
	end,
})
local HangarMenu = load("HangarMenu")
modules.HangarMenu = HangarMenu
local Tablet = load("Tablet")

local shop = HangarMenu.create("Shop", 0, true, true)
local clan = HangarMenu.create("Clan", 3, true, true)
local tablet = coroutine.create(Tablet.start)
local function look()
	local ok, problem = coroutine.resume(tablet, 0.05)
	assert(ok, problem)
	shop.update(true)
	clan.update(true)
end
look()
look()

local function key()
	keys.Leaderboard("Leaderboard", roblox.Enum.UserInputState.Begin)
end
buttons.Leaderboard.fire("Activated")
look()
assert(Tablet.isOpen(), "the LEADERBOARD button doesn't open the Leaderboard")

-- The buttons at the edge stay beside the Leaderboard, and a window from one takes its place.
assert(shop.canOpen(), "no Shop button beside the Leaderboard")
shop.show()
look()
assert(HangarMenu.isOpen() and windows.Shop.Visible, "the shop doesn't open from beside the Leaderboard")
assert(not Tablet.isOpen(), "the shop opened behind the Leaderboard")

key()
look()
assert(not Tablet.isOpen(), "L opens the Leaderboard behind the shop")
shop.hide()
look()
key()
look()
assert(Tablet.isOpen(), "L doesn't open the Leaderboard")
clan.show()
look()
assert(windows.Clan.Visible and not Tablet.isOpen(), "the clan window opened behind the Leaderboard")

clan.hide()

-- A pilot with a name over their head.
local function body(): (any, any)
	local tag = thing({
		Enabled = true,
		IsA = function()
			return true
		end,
	})
	local head = thing({
		FindFirstChild = function(_, name: string)
			return if name == "PilotTag" then tag else nil
		end,
	})
	return thing({
		FindFirstChild = function(_, name: string)
			return if name == "Head" then head else nil
		end,
		FindFirstChildOfClass = function()
			return humanoid
		end,
	}),
		tag
end
local first, second
player.Character, first = body()
shop.show()
assert(not first.Enabled, "the player's name stands behind the window's text")
player.Character, second = body()
look()
assert(not second.Enabled, "a new body's name stands behind the window's text")
shop.hide()
assert(second.Enabled, "the player's name stays off after the window closes")
clan.show()
look()
assert(second.Enabled, "the clan window can't show a clan tag over the player's head")

-- The results leave the screen a moment after their phase has ended, and the band itself says when (tests/resultsBand.luau).
-- The buttons on foot come back after them.
assert(not HangarMenu.showsResults(), "the results count as up without a match")
player:SetAttribute("ResultsUp", true)
assert(HangarMenu.showsResults(), "the menu covers results that are still on the screen")
player:SetAttribute("ResultsUp", nil)
assert(not HangarMenu.showsResults(), "the menu stays hidden after the results")

print("ok: one window at a time")
