-- A player who switches to touch gets every pilot button and the Emote button. In a playtest, switching from desktop to
-- a tablet showed only Jump: Roblox makes no buttons for bound actions unless the game started on a touch screen, and
-- asking for one waits forever. Here the real module runs against stand-ins for a game that started on a PC.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local TouchLayout = require("../src/shared/TouchLayout")

local Enum, UDim2, Color3 = roblox.Enum, roblox.UDim2, roblox.Color3
local Touch, Keys = Enum.UserInputType.Touch, "KeyboardAndMouse"

local function signal()
	local listeners = {}
	return {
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

-- Setting Parent keeps the list of children, and a changed property tells whoever listens.
local function item(class: string, properties: { [string]: any }?): any
	local values: { [string]: any } = properties or {}
	local changed: { [string]: any } = {}
	local self: any = { children = {}, class = class, tags = {} }
	for _, name in { "InputBegan", "InputEnded", "DescendantAdded" } do
		self[name] = signal()
	end
	function self:AddTag(tag)
		self.tags[tag] = true
	end
	function self:IsA(name)
		return name == class or name == "GuiObject"
	end
	function self:GetPropertyChangedSignal(name)
		changed[name] = changed[name] or signal()
		return changed[name]
	end
	function self:FindFirstAncestorWhichIsA(name)
		local at = values.Parent
		while at and at.class ~= name do
			at = at.Parent
		end
		return at
	end
	function self:FindFirstChild(name)
		for child in self.children do
			local found = if child.Name == name then child else child:FindFirstChild(name)
			if found then
				return found
			end
		end
		return nil
	end
	function self:Destroy()
		self.Parent = nil
	end
	return setmetatable(self, {
		__index = values,
		__newindex = function(_, name, value)
			if name == "Parent" then
				if values.Parent then
					values.Parent.children[self] = nil
				end
				if value then
					value.children[self] = true
				end
			end
			values[name] = value
			if changed[name] then
				changed[name].fire()
			end
		end,
	})
end

local at, size = { X = 700, Y = 200 }, { X = 1000, Y = 400 }
local playerGui = item("PlayerGui", { Name = "PlayerGui" })
local input = item("UserInputService", { PreferredInput = Keys })
local bound: { [string]: any } = {}
local services: { [string]: any } = {
	ContextActionService = {
		BindAction = function(_, name, handler, _, ...)
			bound[name] = { handler = handler, keys = { ... } }
		end,
		UnbindAction = function(_, name)
			bound[name] = nil
		end,
		GetButton = function()
			error("Roblox never answers this on a game that started on a PC")
		end,
	},
	GuiService = item("GuiService", { TouchControlsEnabled = true }),
	Players = {
		LocalPlayer = {
			FindFirstChildWhichIsA = function()
				return playerGui
			end,
			WaitForChild = function()
				return playerGui
			end,
		},
	},
	RunService = { PreRender = { Wait = function() end } },
	UserInputService = input,
}
local modules: { [string]: any } = {
	ShopUi = {
		CONTROL = "Control",
		colors = {
			bad = Color3.new(1, 0, 0),
			ink = Color3.new(),
			bone = Color3.new(1, 1, 1),
			steel = Color3.new(0.1, 0.1, 0.1),
			on = Color3.new(0.9, 0.9, 0.9),
		},
		fonts = {},
		corner = function() end,
		stroke = function() end,
		text = function(size: number)
			return size
		end,
	},
	FirstFight = {},
	TouchLayout = TouchLayout,
	-- Not on a TV, so sizes and places are used as they are.
	TvScale = {
		fit = function() end,
		at = function(point)
			return point
		end,
		size = function(shown)
			return shown.AbsoluteSize
		end,
	},
}
local folder: any = {
	WaitForChild = function(self, name)
		return modules[name] or self
	end,
}
services.ReplicatedStorage = folder

-- PreferredInput and the rest of the newer enums aren't in Lune.
local enums = setmetatable({ PreferredInput = { Touch = "Touch", KeyboardAndMouse = Keys } }, {
	__index = function(_, name)
		return Enum[name]
	end,
})
local source = fs.readFile("src/client/TouchButtons.luau")
local TouchButtons = luau.load(luau.compile(source), {
	debugName = "TouchButtons",
	environment = {
		Enum = enums,
		UDim2 = UDim2,
		Color3 = Color3,
		Instance = {
			new = function(class)
				-- The screen starts at its corner, and the frame of the buttons at `at`.
				local corner = if class == "ScreenGui" then { X = 0, Y = 0 } else at
				return item(class, { AbsolutePosition = corner, AbsoluteSize = size })
			end,
		},
		game = {
			GetService = function(_, name)
				return assert(services[name], name)
			end,
		},
		require = function(module)
			return module
		end,
		script = { Parent = folder },
		task = {
			spawn = function(run, ...)
				run(...)
			end,
		},
		workspace = { CurrentCamera = { ViewportSize = size } },
	},
})()

local heard: { string } = {}
local function listen(name, state)
	table.insert(heard, `{name} {state.Name}`)
end
local function expect(...: string)
	local wanted = table.concat({ ... }, ", ")
	assert(table.concat(heard, ", ") == wanted, `heard "{table.concat(heard, ", ")}" instead of "{wanted}"`)
	table.clear(heard)
end
local PILOT = { "Repair", "Ability", "Boost", "Sink", "Fire" }
for _, name in PILOT do
	TouchButtons.bind(name, name, true, listen, "key")
end
-- A mech that can't sink keeps the key, without a button.
TouchButtons.bind("Skate", "Skate", false, listen, "key")

local screen = assert(playerGui:FindFirstChild("PilotButtons"), "there is no screen for the buttons")
assert(not screen.Enabled, "the buttons show for a player with a mouse")
input.PreferredInput = "Touch"
assert(screen.Enabled, "the buttons don't show after switching to touch")
local spots = TouchLayout.spots({ width = 300, top = -200, bottom = 200, jump = nil })
for _, name in PILOT do
	local button = assert(screen:FindFirstChild(name), `{name} has no button after switching to touch`)
	assert(button.tags.Control, `{name} can end up under the marker and ADMIN`)
	assert(bound[name].keys[1] == "key", `{name} lost its key`)
	local spot = spots[name]
	assert(button.Position == UDim2.fromOffset(spot.x, spot.y), `{name} isn't where the layout puts it`)
end
assert(not screen:FindFirstChild("Skate") and bound.Skate, "Skate should have a key and no button")

-- Holding, and letting go after the finger slid off the button, which is when only the screen hears of it.
local fire = screen:FindFirstChild("Fire")
local finger = { UserInputType = Touch, UserInputState = Enum.UserInputState.Begin }
fire.InputBegan.fire(finger)
expect("Fire Begin")
fire.InputBegan.fire({ UserInputType = Touch, UserInputState = Enum.UserInputState.Begin })
expect()
input.InputEnded.fire({ UserInputType = Touch })
expect()
input.InputEnded.fire(finger)
expect("Fire End")
-- A finger that slides onto the button isn't a press.
fire.InputBegan.fire({ UserInputType = Touch, UserInputState = Enum.UserInputState.Change })
expect()

-- A wrecked mech lets go of what was held, and its buttons go away.
fire.InputBegan.fire(finger)
TouchButtons.unbind("Fire")
expect("Fire Begin", "Fire Cancel")
assert(not bound.Fire and not screen:FindFirstChild("Fire"), "Fire stays after the mech is gone")

input.PreferredInput = Keys
assert(not screen.Enabled, "the buttons stay after switching back to the mouse")

-- FIRE is only there for a mech that was built with a gun. One that lost its guns keeps it, because a repair can bring
-- them back.
local shown: { [string]: boolean } = {}
local function anything(): any
	return setmetatable({}, {
		__index = function()
			return function()
				return anything()
			end
		end,
	})
end
local Trigger = luau.load(fs.readFile("src/client/Trigger.luau"), {
	debugName = "Trigger",
	environment = {
		game = {
			GetService = function()
				return {
					WaitForChild = function()
						return {
							WaitForChild = function() end,
							IsA = function()
								return true
							end,
						}
					end,
				}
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
			if name ~= "TouchButtons" then
				return anything()
			end
			return {
				bind = function(action, _, withButton)
					shown[action] = withButton
				end,
			}
		end,
		task = { spawn = function() end },
		Enum = enums,
	},
})()
for kinds, wanted in { [""] = false, ["Machine Gun"] = true } do
	Trigger.arm({
		Parent = true,
		GetAttribute = function()
			return kinds
		end,
	})
	assert(shown.Fire == wanted, `A mech with "{kinds}" gets the FIRE button: {shown.Fire}`)
end

-- Every action with a touch button goes through the module.
local sources = ""
for _, name in { "Pilot", "Trigger", "Emotes" } do
	sources ..= fs.readFile(`src/client/{name}.luau`)
end
for _, name in { '"Repair"', '"Skate"', '"Ability"', '"Boost"', '"Sink"', '"Fire"', "ACTION" } do
	assert(string.find(sources, `TouchButtons.bind({name}`, 1, true), `{name} has no touch button of ours`)
	assert(not string.find(sources, `ContextActionService:UnbindAction({name}`, 1, true), `{name} leaves its button`)
end

print("ok: the pilot's buttons and Emote show after a switch to touch, hold and let go")
