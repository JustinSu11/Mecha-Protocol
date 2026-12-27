-- The button the player is on turns white with dark words. What has a plate of its own on it has to stay readable: a key
-- is dark on white and turns white on dark, and the tag in a card's picture, such as "x3", doesn't change at all.
-- The flip runs with the game's real code. Roblox is a stand-in that only knows what the flip asks for.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local ScreenColors = require("../src/shared/ScreenColors")

local Color3 = roblox.Color3
local function nothing() end

local function signal(): any
	local runs: { any } = {}
	return {
		Connect = function(_, run)
			table.insert(runs, run)
			return {
				Disconnect = function()
					table.remove(runs, table.find(runs, run) or 0)
				end,
			}
		end,
		Fire = function(_, ...)
			for _, run in table.clone(runs) do
				run(...)
			end
		end,
	}
end

local KINDS = { TextLabel = "GuiObject", TextButton = "GuiObject", Frame = "GuiObject" }
local function make(class: string, fields: any?): any
	local children: { any } = {}
	local values: any = { BackgroundTransparency = 1, Text = "", Size = 0 }
	local signals: { [string]: any } = {}
	local self: any = {}
	function values.IsA(_, name: string)
		return name == class or KINDS[class] == name
	end
	function values.GetChildren()
		return table.clone(children)
	end
	function values.FindFirstChildOfClass() end
	function values.FindFirstAncestorWhichIsA() end
	function values.GetAttribute() end
	values.SetAttribute = nothing
	function values.GetPropertyChangedSignal(_, name: string)
		signals[name] = signals[name] or signal()
		return signals[name]
	end
	values.GetAttributeChangedSignal = values.GetPropertyChangedSignal
	for _, name in
		{
			"MouseEnter",
			"MouseLeave",
			"SelectionGained",
			"SelectionLost",
			"InputBegan",
			"InputEnded",
			"Destroying",
			"MouseButton1Down",
			"MouseButton1Up",
		}
	do
		values[name] = signal()
	end
	function values.adopt(_, child)
		table.insert(children, child)
	end
	setmetatable(self, {
		__index = values,
		__newindex = function(_, name, value)
			if name == "Parent" then
				if value and not table.find(value:GetChildren(), self) then
					value:adopt(self)
				end
				return
			end
			values[name] = value
			if signals[name] then
				signals[name]:Fire()
			end
		end,
	})
	for name, value in fields or {} do
		self[name] = value
	end
	return self
end

local shared = {
	WaitForChild = function(_, name: string)
		return name
	end,
}
local services: { [string]: any } = {
	GuiService = { ReducedMotionEnabled = true },
	ReplicatedStorage = {
		WaitForChild = function()
			return shared
		end,
	},
	TweenService = {
		Create = function()
			return { Play = nothing }
		end,
	},
	UserInputService = {},
}
local environment: { [string]: any } = {
	game = {
		GetService = function(_, name: string)
			return services[name]
		end,
	},
	script = { Parent = shared },
	Instance = { new = make },
	require = function(name: string)
		return if name == "ScreenColors" then ScreenColors else nil
	end,
	TweenInfo = { new = nothing },
	task = {
		delay = function(_, run)
			run()
		end,
	},
}
for _, name in { "Vector2", "Color3", "UDim2", "UDim", "Enum", "NumberSequence", "NumberSequenceKeypoint" } do
	environment[name] = (roblox :: any)[name]
end
local HoverFlip = luau.load(fs.readFile("src/client/HoverFlip.luau"), {
	environment = setmetatable(environment, { __index = getfenv() }),
})()

local white, dark = Color3.fromHex(ScreenColors.list.bone), Color3.fromHex(ScreenColors.list.ink)
local function plated(name: string): any
	return make("TextLabel", {
		Name = name,
		BackgroundTransparency = 0,
		BackgroundColor3 = white,
		TextColor3 = dark,
	})
end
local button = make("TextButton", { Name = "Watch", Active = true, AutoButtonColor = true })
local words = make("TextLabel", { Name = "Words", TextColor3 = white })
local key, tag = plated("Key"), plated("Tag")
for _, item in { words, key, tag } do
	item.Parent = button
end

local function brightness(color: any): number
	return (color.R + color.G + color.B) / 3
end
local function check(isFlipped: boolean)
	local name = if isFlipped then "under the player" else "left alone"
	assert((brightness(words.TextColor3) < 0.5) == isFlipped, `the words of a button {name}`)
	for _, item in { key, tag } do
		local apart = math.abs(brightness(item.TextColor3) - brightness(item.BackgroundColor3))
		assert(apart > 0.5, `"{item.Name}" can't be read on a button {name}`)
	end
	assert(brightness(tag.BackgroundColor3) > 0.5, `the tag changes on a card {name}`)
end
HoverFlip.add(button)
check(false)
button.SelectionGained:Fire()
check(true)
button.SelectionLost:Fire()
check(false)
-- A plain row doesn't flip. One with the tag does, although it doesn't light up by itself.
for _, isTagged in { false, true } do
	button.AutoButtonColor = false
	button.HasTag = function(_, name: string)
		return isTagged and name == HoverFlip.PRESSABLE
	end
	button.SelectionGained:Fire()
	check(isTagged)
	button.SelectionLost:Fire()
	check(false)
end
button.AutoButtonColor = true

-- A price that changes while the player is on the card is the one that shows afterwards, with or without a crossed-out
-- old price in it.
local price = make("TextLabel", { Name = "Price", RichText = true, TextColor3 = white })
price.Parent = button
price.Text = '<font color="#a7b0bc">320</font> 192'
button.SelectionGained:Fire()
assert(not string.find(price.Text, "a7b0bc"), "a grey price can't be read on the white plate")
price.Text = "300"
button.SelectionLost:Fire()
assert(price.Text == "300", `the card shows the old price: {price.Text}`)
button.SelectionGained:Fire()
price.Text = '<font color="#a7b0bc">300</font> 150'
assert(not string.find(price.Text, "a7b0bc"), "a new grey price can't be read on the white plate")
button.SelectionLost:Fire()
assert(price.Text == '<font color="#a7b0bc">300</font> 150', `the new price lost its grey: {price.Text}`)
print("ok: keys and tags stay readable on the button the player is on, and a new price stays new")
