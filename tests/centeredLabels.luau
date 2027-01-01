-- Words on a plate, in a badge or in a centered panel stand in its middle, and a key's plate never covers a button's
-- words. Ui.label starts text at the left, and the KNOCKED OVER panel showed it: in the game its title stuck to the
-- left edge and the "Space" plate covered GET UP. Its frames are docs/screens/hud/knocked-over-*.jpg. The real panel
-- runs against stand-ins for Roblox, which lay it out as Roblox would.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Grades = require("../src/shared/Grades")
local GridFit = require("../src/shared/GridFit")
local TextPx = require("../src/shared/TextPx")

local Enum = roblox.Enum

-- How wide each text is at a font size of 100 pixels, measured in Chromium. Roblox's TextSize is the height of the
-- line, which is `line` such pixels.
local OSWALD = {
	line = 148,
	wide = {
		["KNOCKED OVER"] = 616,
		["GET UP"] = 283,
		["Get up in 3"] = 436,
		Space = 236,
		JUMP = 216,
		A = 54,
		Cross = 222,
		WATCH = 276,
		["FIGHT AGAIN"] = 506,
		R3 = 109,
		HANGAR = 338,
	},
}
local TITILLIUM = {
	line = 152,
	wide = {
		["3"] = 56,
		["See who wins"] = 592,
		["Next match"] = 492,
		R3 = 118,
		["Build and shop"] = 639,
		["◀"] = 92,
		["▶"] = 92,
		B = 61,
		Circle = 240,
	},
}

local function signal()
	local listeners = {}
	return {
		Connect = function(_, listener)
			table.insert(listeners, listener)
			return { Disconnect = function() end }
		end,
		fire = function()
			for _, listener in listeners do
				listener()
			end
		end,
	}
end

-- An instance that keeps what it is told, with Roblox's defaults for what the layout reads.
local function make(class: string): any
	local props: { [string]: any } = {
		Name = class,
		Visible = true,
		Text = "",
		TextSize = 14,
		TextTransparency = 0,
		TextColor3 = roblox.Color3.new(1, 1, 1),
		TextXAlignment = Enum.TextXAlignment.Center,
		AutomaticSize = Enum.AutomaticSize.None,
		AnchorPoint = roblox.Vector2.new(0, 0),
		Position = roblox.UDim2.new(),
		Size = roblox.UDim2.new(),
		LayoutOrder = 0,
	}
	local children: { any } = {}
	local changed: { [string]: any } = {}
	local item = {}
	local methods = {
		FindFirstChildOfClass = function(_, wanted: string): any
			for _, child in children do
				if child.ClassName == wanted then
					return child
				end
			end
			return nil
		end,
		FindFirstChild = function(_, wanted: string): any
			for _, child in children do
				if child.Name == wanted then
					return child
				end
			end
			return nil
		end,
		GetChildren = function()
			return children
		end,
		GetPropertyChangedSignal = function(_, name: string)
			changed[name] = changed[name] or signal()
			return changed[name]
		end,
		IsA = function(_, wanted: string)
			return wanted == class
		end,
	}
	props.ClassName = class
	props.Activated = signal()
	props.Destroying = signal()
	methods.AddTag = function() end
	methods.SetAttribute = function() end
	return setmetatable(item, {
		__index = function(_, key)
			return methods[key] or props[key]
		end,
		__newindex = function(_, key, value)
			props[key] = value
			if key == "Parent" then
				table.insert(value.GetChildren(), item)
			end
			if changed[key] then
				changed[key].fire()
			end
		end,
	})
end

local screen = roblox.Vector2.new(0, 0)
local input: any = { PreferredInput = "KeyboardAndMouse", named = "" }
input.GetStringForKeyCode = function(_, code)
	-- A click of the right stick is R3 on every controller, so Roblox's own name stands.
	return if code == Enum.KeyCode.ButtonR3 then "" else input.named
end
input.GetPropertyChangedSignal = function()
	return signal()
end
local left = 0
local mech = {
	IsA = function(_, class: string)
		return class == "Model"
	end,
	GetAttribute = function()
		return left
	end,
}
local frame: () -> () = function() end
local gui: any = nil
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			UserId = 1,
			Character = {
				FindFirstChildOfClass = function()
					return { Health = 100 }
				end,
			},
			GetAttribute = function()
				return nil
			end,
			WaitForChild = function()
				return make("PlayerGui")
			end,
		},
	},
	ReplicatedStorage = {
		WaitForChild = function()
			return {
				WaitForChild = function(_, name: string)
					return name
				end,
			}
		end,
	},
	RunService = {
		PreRender = {
			Connect = function(_, listener)
				frame = listener
			end,
		},
	},
	UserInputService = input,
}

local modules: { [string]: any } = {
	Grades = Grades,
	GridFit = GridFit,
	TextPx = TextPx,
	TextColor = require("../src/shared/TextColor"),
	BuyText = require("../src/shared/BuyText"),
	TouchSize = require("../src/shared/TouchSize"),
	Parts = {},
	PartInfo = {},
	HudText = require("../src/shared/HudText"),
	TouchLayout = require("../src/shared/TouchLayout"),
	UiText = require("../src/shared/UiText"),
	-- The card queues with FIGHT's own button.
	FightButton = { PAD = Enum.KeyCode.ButtonR3 },
	PadKeys = {
		create = function()
			return function() end
		end,
		isUsed = function()
			return true
		end,
	},
	Pad = {},
	PartPreview = {},
	BuyButton = { wear = function() end },
	HoverFlip = { add = function() end, PRESSABLE = "Pressable" },
	ScreenColors = require("../src/shared/ScreenColors"),
	MechDrive = { getUp = function() end },
	TvScale = {
		fit = function(made)
			gui = made
		end,
		size = function()
			return screen
		end,
		isPhone = function()
			return TextPx.isPhone(screen.X, screen.Y)
		end,
	},
}
local enums = setmetatable({
	PreferredInput = { Touch = "Touch", Gamepad = "Gamepad", KeyboardAndMouse = "KeyboardAndMouse" },
}, {
	__index = function(_, name)
		return Enum[name]
	end,
})
local function load(name: string): any
	if modules[name] then
		return modules[name]
	end
	modules[name] = luau.load(luau.compile(fs.readFile(`src/client/{name}.luau`)), {
		debugName = name,
		environment = {
			Enum = enums,
			Color3 = roblox.Color3,
			ColorSequence = roblox.ColorSequence,
			Font = roblox.Font,
			NumberSequence = roblox.NumberSequence,
			NumberSequenceKeypoint = roblox.NumberSequenceKeypoint,
			UDim = roblox.UDim,
			UDim2 = roblox.UDim2,
			Vector2 = roblox.Vector2,
			Vector3 = roblox.Vector3,
			TweenInfo = { new = function() end },
			Instance = { new = make },
			require = load,
			script = {
				Parent = {
					WaitForChild = function(_, wanted: string)
						return wanted
					end,
				},
			},
			game = {
				GetService = function(_, wanted: string)
					return services[wanted] or {}
				end,
			},
			workspace = {
				FindFirstChild = function()
					return nil
				end,
				WaitForChild = function()
					return {
						FindFirstChild = function()
							return mech
						end,
					}
				end,
			},
		},
	})()
	return modules[name]
end

type Box = { x: number, y: number, w: number, h: number }

local function textWide(item: any): number
	local font = if string.find(item.FontFace.Family, "Oswald") then OSWALD else TITILLIUM
	local width = assert(font.wide[item.Text], `"{item.Text}" was never measured`)
	return width * item.TextSize / font.line
end

local function wide(item: any, parent: Box): number
	if item.AutomaticSize ~= Enum.AutomaticSize.X then
		return item.Size.X.Scale * parent.w + item.Size.X.Offset
	end
	local padding = item:FindFirstChildOfClass("UIPadding")
	return textWide(item) + (if padding then padding.PaddingLeft.Offset + padding.PaddingRight.Offset else 0)
end

local function place(item: any, parent: Box): Box
	local w = wide(item, parent)
	local h = item.Size.Y.Scale * parent.h + item.Size.Y.Offset
	return {
		x = parent.x + item.Position.X.Scale * parent.w + item.Position.X.Offset - item.AnchorPoint.X * w,
		y = parent.y + item.Position.Y.Scale * parent.h + item.Position.Y.Offset - item.AnchorPoint.Y * h,
		w = w,
		h = h,
	}
end

-- Where every part of the panel is. A sideways list puts its own where Roblox would.
local function layOut(item: any, box: Box, found: { [any]: Box })
	found[item] = box
	local shown = {}
	for _, child in item:GetChildren() do
		if not string.find(child.ClassName, "^UI") and child.Visible then
			table.insert(shown, child)
		end
	end
	local list = item:FindFirstChildOfClass("UIListLayout")
	if not list then
		for _, child in shown do
			layOut(child, place(child, box), found)
		end
		return
	end
	table.sort(shown, function(one, two)
		return one.LayoutOrder < two.LayoutOrder
	end)
	local gap = list.Padding.Offset
	local all = -gap
	for _, child in shown do
		all += wide(child, box) + gap
	end
	local x = box.x
	if list.HorizontalAlignment == Enum.HorizontalAlignment.Center then
		x += (box.w - all) / 2
	end
	for _, child in shown do
		local w, h = wide(child, box), child.Size.Y.Scale * box.h + child.Size.Y.Offset
		layOut(child, { x = x, y = box.y + (box.h - h) / 2, w = w, h = h }, found)
		x += w + gap
	end
end

-- Where the letters themselves are, sideways.
local function letters(item: any, box: Box): (number, number)
	local w = textWide(item)
	local from = box.x
	if item.AutomaticSize == Enum.AutomaticSize.X or item.TextXAlignment == Enum.TextXAlignment.Center then
		from += (box.w - w) / 2
	end
	return from, from + w
end

load("TipPrompt").start()
local panel = assert(gui:FindFirstChildOfClass("Frame"), "no panel")

local function all(item: any, list: { any }): { any }
	for _, child in item:GetChildren() do
		table.insert(list, child)
		all(child, list)
	end
	return list
end

local function withText(text: string): any
	for _, item in all(panel, {}) do
		if item.Text == text then
			return item
		end
	end
	error(`nothing says "{text}"`)
end

local SCREENS = { PC = { 1920, 1080 }, sideways = { 844, 390 }, upright = { 390, 844 } }
local INPUTS = {
	{ "KeyboardAndMouse", "", "Space" },
	{ "Gamepad", "ButtonA", "A" },
	{ "Gamepad", "ButtonCross", "Cross" },
	{ "Touch", "", "JUMP" },
}
for screenName, size in SCREENS do
	screen = roblox.Vector2.new(size[1], size[2])
	for _, each in INPUTS do
		input.PreferredInput, input.named = each[1], each[2]
		for _, wait in { 2.5, 0 } do
			left = wait
			frame()
			local where = `on {screenName} with "{each[3]}", {if wait > 0 then "waiting" else "ready"}`
			local found: { [any]: Box } = {}
			layOut(panel, { x = 0, y = 0, w = panel.Size.X.Offset, h = panel.Size.Y.Offset }, found)
			local middle = panel.Size.X.Offset / 2
			local function centered(from: number, to: number, on: number, what: string)
				assert(math.abs((from + to) / 2 - on) <= 2, `{what} is {(from + to) / 2 - on} pixels off {where}`)
			end
			local title = withText("KNOCKED OVER")
			local from, to = letters(title, found[title])
			centered(from, to, middle, "the title")
			if wait > 0 then
				-- The box with the seconds and the words beside it stand together in the middle, as in the frame.
				local count, words = withText("3"), withText("Get up in 3")
				local box = found[count]
				from, to = letters(count, box)
				centered(from, to, box.x + box.w / 2, "the seconds in their box")
				local wordsFrom, wordsTo = letters(words, found[words])
				assert(wordsFrom >= box.x + box.w + 4, `the words run into the box {where}`)
				centered(box.x, wordsTo, middle, "the box with its words")
			else
				local up, key = withText("GET UP"), withText(each[3])
				local button, plate = found[up], found[key]
				centered(button.x, button.x + button.w, middle, "the button")
				from, to = letters(key, plate)
				centered(from, to, plate.x + plate.w / 2, "the key's name on its plate")
				assert(from >= plate.x + 2 and to <= plate.x + plate.w - 2, `the key's name sticks out {where}`)
				local _, wordsTo = letters(up, button)
				assert(plate.x >= wordsTo + 2, `the key's plate covers {plate.x - wordsTo} pixels of GET UP {where}`)
				-- At the button's bottom right corner, as in the frame.
				local over = plate.x + plate.w - (button.x + button.w)
				assert(over >= 0 and over <= 8, `the key's plate is {over} pixels past the button {where}`)
			end
		end
	end
end

-- The card after a mech is destroyed puts a controller's button on each choice, clear of its words.
local parent = make("ScreenGui")
local show = load("AfterDeath").create(parent)
local earned = { scrap = 1600, xp = 200, matchRewards = {}, contracts = {}, crates = {}, feats = {} }
-- A PlayStation says Circle where an Xbox says B.
for screenName, given: { any } in
	{
		PC = { 1920, 1080, "ButtonB" },
		sideways = { 844, 390, "ButtonB" },
		["an iPhone 7 sideways"] = { 667, 375, "ButtonB" },
		["an iPhone 7 sideways with a PlayStation controller"] = { 667, 375, "ButtonCircle" },
		upright = { 360, 640, "ButtonB" },
		["upright with a PlayStation controller"] = { 360, 640, "ButtonCircle" },
		["a PlayStation's TV"] = { 1110, 590, "ButtonCircle" },
		["PC with a PlayStation controller"] = { 1920, 1080, "ButtonCircle" },
	}
do
	input.named = given[3]
	show("Fight", earned, false, roblox.Vector2.new(given[1], given[2]))
	local card = assert(parent:FindFirstChildOfClass("Frame"), "no card")
	local choices = 0
	for _, button in card:GetChildren() do
		if button.ClassName ~= "TextButton" then
			continue
		end
		choices += 1
		local found: { [any]: Box } = {}
		layOut(button, { x = 0, y = 0, w = button.Size.X.Offset, h = button.Size.Y.Offset }, found)
		local key: any, words: { any } = nil, {}
		for _, child in button:GetChildren() do
			if child.ClassName == "TextLabel" then
				if child.AutomaticSize == Enum.AutomaticSize.X then
					key = child
				elseif child.Visible then
					table.insert(words, child)
				end
			end
		end
		assert(key and #words >= 1, `a choice has no key or no words on {screenName}`)
		for _, label in words do
			local from, to = letters(label, found[label])
			local plate = found[key]
			local gap = from - plate.x - plate.w
			assert(gap >= 4, `the key is {gap} pixels from {label.Text} on {screenName}`)
			-- In the middle of the button, or on a narrow one in the middle of what the key leaves free.
			local wide = button.Size.X.Offset
			-- A key is a square or wider.
			local keyEnd = plate.x + math.max(plate.w, plate.h)
			local middle = if wide < 130 then (keyEnd + wide) / 2 else wide / 2
			assert(math.abs((from + to) / 2 - middle) <= 3, `{label.Text} is off on {screenName}`)
			assert(from >= 0 and to <= wide, `{label.Text} sticks out of its button on {screenName}`)
		end
	end
	assert(choices == 3, `{choices} choices on {screenName}`)
end

-- Every screen: a label that gets a plate of its own has its words in the middle, or is as wide as they are. These
-- are headings that their designed frame shows at the left.
local AT_THE_LEFT: { [string]: string } = {
	["BuilderUi strip"] = "the strip over a small panel, as YOUR MECH in robocraft/builder.jpg",
	["InventoryScreen strip"] = "the strip over the picked part, as in robocraft/parts.jpg",
	["PartSheet strip"] = "the grade over a part's page, as in the frame docs/screens/ten/part.jpg",
	["RevealScreen heading"] = "the list's heading, as in shop-robocraft/reveal.jpg",
	["ShopUi label"] = "a heading between groups, as in the shop's frames",
	["ShopUi strip"] = "the grade on a card, as in the shop's frames",
}
local bad = {}
for _, file in fs.readDir("src/client") do
	local lines = string.split(fs.readFile(`src/client/{file}`), "\n")
	local module = string.match(file, "^[%w]+")
	for at, line in lines do
		-- ClanScreen and StatsScreen make theirs with `text`.
		local name = string.match(line, "local (%w+) = %w*Ui%.label%(") or string.match(line, "local (%w+) = text%(")
		if name then
			-- What is said about it up to the next label of the same name, also through a loop over several.
			local plate, isCentered = false, false
			local names = { [name] = true }
			for after = at + 1, math.min(at + 40, #lines) do
				local code = lines[after]
				if string.find(code, `local {name} = `, 1, true) then
					break
				end
				local several = string.match(code, "for _, label in {([^}]*)}")
				if several and string.find(several, `%f[%w]{name}%f[%W]`) then
					names.label = true
				end
				for said in names do
					local property = string.match(code, `^%s*{said}%.(.*)$`)
					if property then
						plate = plate or string.find(property, "^BackgroundTransparency = [^1]") ~= nil
						isCentered = isCentered
							or string.find(property, "^TextXAlignment = Enum%.TextXAlignment%.Center") ~= nil
							or string.find(property, "^AutomaticSize = Enum%.AutomaticSize%.X") ~= nil
					end
				end
			end
			if plate and not isCentered and not AT_THE_LEFT[`{module} {name}`] then
				table.insert(bad, `{file}:{at} {name}`)
			end
		end
	end
end
assert(#bad == 0, `words at the left of their own plate: {table.concat(bad, ", ")}`)

print("ok: words stand in the middle of their plates, and no key covers a button")
