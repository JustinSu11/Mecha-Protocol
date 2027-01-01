-- The tabs of a window start where the rows below them start. Tried in Studio on 2026-12-24: in Daily the first tab
-- touched the left edge of the screen, 20 pixels left of everything under it. On an upright phone the shop's tabs did
-- too. Runs the real src/client/ContractScreen.luau and HangarMenu.luau with stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local STOP = "the window is built"
local screen = roblox.Vector2.new(1280, 720)

-- A stand-in for anything on the screen: every field and method is there, and it knows its children.
local function thing(fields: { [string]: any }?, class: string?): any
	local values: { [string]: any } = fields or {}
	local children: { any } = {}
	local proxy = newproxy(true)
	local meta = getmetatable(proxy)
	local function first(matches: (child: any) -> boolean): any
		for _, child in children do
			if matches(child) then
				return child
			end
		end
		return nil
	end
	function meta.__index(_, key: string)
		if values[key] ~= nil then
			return values[key]
		elseif key == "class" then
			return class
		elseif key == "children" then
			return children
		elseif key == "IsA" then
			return function(_, name: string)
				return name == class
			end
		elseif key == "FindFirstChild" then
			return function(_, name: string)
				return first(function(child)
					return child.Name == name
				end)
			end
		elseif key == "FindFirstChildOfClass" then
			return function(_, name: string)
				return first(function(child)
					return child.class == name
				end)
			end
		elseif key == "GetAttribute" then
			return function() end
		elseif key == "TextBounds" then
			return roblox.Vector2.new(20, 20)
		elseif key == "TextSize" then
			return 20
		elseif key == "Text" then
			return ""
		end
		values[key] = thing()
		return values[key]
	end
	function meta.__newindex(self, key: string, value: any)
		values[key] = value
		if key == "Parent" and value then
			table.insert(value.children, self)
		end
	end
	function meta.__call()
		return thing()
	end
	return proxy
end

local function made(class: string, parent: any, fields: { [string]: any }?): any
	local item = thing(fields, class)
	if parent then
		item.Parent = parent
	end
	return item
end

-- How wide the row was that the tabs were fitted into.
local fitted = 0
local TABS_HEIGHT = 46
local onPhone = false
-- How wide the player's Scrap is in the heading.
local scrapWide = 0
local ShopUi = thing({
	TABS_HEIGHT = TABS_HEIGHT,
	HEADER_HEIGHT = 52,
	pick = function(pc: number, phone: number)
		return if onPhone then phone else pc
	end,
	tall = function(pixels: number)
		return if onPhone then 44 else pixels
	end,
	PANEL_FADE = 0.2,
	text = function(design: number)
		return design * 1.5
	end,
	textWidth = function()
		return 60
	end,
	scrapWidth = function()
		return scrapWide
	end,
	scrapPill = function(parent: any)
		return made("Frame", parent), function() end
	end,
	label = function(parent: any, text: string)
		return made("TextLabel", parent, { Text = text })
	end,
	button = function(parent: any, text: string)
		return made("TextButton", parent, { Text = text })
	end,
	panel = function(parent: any)
		local panel = made("Frame", parent)
		made("UIStroke", panel)
		return panel
	end,
	bar = function(parent: any)
		return { frame = made("Frame", parent), set = function() end }
	end,
	leastTabs = function()
		return 300
	end,
	wholeTabs = function()
		return 400
	end,
	tabs = function(parent: any, names: { string })
		local row = made("ScrollingFrame", parent, {
			Name = "Tabs",
			Position = roblox.UDim2.new(),
			Size = roblox.UDim2.new(1, 0, 0, TABS_HEIGHT),
		})
		made("UIPadding", row, { PaddingLeft = roblox.UDim.new(), PaddingRight = roblox.UDim.new() })
		local tabs = {}
		for _, name in names do
			tabs[name] = made("TextButton", row, { Name = name })
		end
		return tabs
	end,
	fitTabs = function(_, width: number)
		fitted = width
	end,
})
local TvScale = {
	fit = function() end,
	now = function()
		return 1
	end,
	isPhone = function()
		return onPhone
	end,
	limit = function() end,
	cell = roblox.UDim2.fromOffset,
	at = function()
		return roblox.Vector2.zero
	end,
	size = function()
		return screen
	end,
}

local function load(file: string, modules: { [string]: any }): any
	return luau.load(fs.readFile(`src/client/{file}.luau`), {
		debugName = file,
		environment = setmetatable({
			game = {
				GetService = function()
					return thing({
						WaitForChild = function(self, name: string)
							return if name == "Shared"
								then self
								elseif name == "BuyProduct" then thing({}, "RemoteFunction")
								else name
						end,
					})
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
					modules[module] = if fs.isFile(`src/shared/{module}.luau`)
						then (require)(`../src/shared/{module}`)
						else thing()
				end
				return modules[module]
			end,
			workspace = {
				GetServerTimeNow = function()
					error(STOP, 0)
				end,
				FindFirstChild = function() end,
				WaitForChild = function() end,
			},
			Instance = {
				new = function(class: string)
					return thing({}, class)
				end,
			},
			ColorSequence = { new = function() end },
			Enum = roblox.Enum,
			UDim = roblox.UDim,
			UDim2 = roblox.UDim2,
			Vector2 = roblox.Vector2,
			Color3 = roblox.Color3,
			Font = roblox.Font,
			TweenInfo = { new = function() end },
			NumberSequence = roblox.NumberSequence,
		}, { __index = getfenv() }),
	})()
end

-- Where the first tab starts and the last one ends, on a row that lies across `width`.
local function ends(row: any, width: number): (number, number)
	local sides = assert(row:FindFirstChildOfClass("UIPadding"))
	local left = row.Position.X.Offset + sides.PaddingLeft.Offset
	return left, left + row.Size.X.Scale * width + row.Size.X.Offset - 2 * sides.PaddingLeft.Offset
end

-- Daily on a PC, on a phone on its side and on upright phones. Its pages start 20 pixels in, or 10 on a slim one.
for _, try in { { 1280, 720, 20 }, { 750, 380, 20 }, { 402, 760, 10 }, { 360, 700, 10 } } do
	local width, height, margin = try[1], try[2], try[3]
	screen, onPhone = roblox.Vector2.new(width, height), width < 1000
	local body = thing({}, "Frame")
	local menu = thing({
		window = thing({
			body = body,
			title = thing({ Position = roblox.UDim2.new() }),
		}),
		close = thing({ Position = roblox.UDim2.new(), Size = roblox.UDim2.fromOffset(44, 36) }),
	})
	local Daily = load("ContractScreen", {
		ShopUi = ShopUi,
		TvScale = TvScale,
		HangarMenu = thing({
			create = function()
				return menu
			end,
		}),
	})
	local _, problem = pcall(Daily.start)
	assert(problem == STOP, problem)
	local page = nil
	for _, child in body.children do
		if child.class == "ScrollingFrame" and child.Name ~= "Tabs" then
			page = page or child.children[1]
		end
	end
	local rows = assert(page and page:FindFirstChildOfClass("UIPadding"), "Daily has no pages")
	assert(rows.PaddingLeft.Offset == margin, `the pages of Daily start at {rows.PaddingLeft.Offset}, not {margin}`)
	local left, right = ends(body:FindFirstChild("Tabs"), width)
	assert(left == margin, `the first tab of Daily starts at {left}, the rows below it at {margin} ({width} wide)`)
	assert(right == width - margin, `the tabs of Daily end at {right} of {width}`)
	assert(fitted == right - left, `the tabs of Daily are fitted into {fitted} of {right - left}`)
end

-- The shop's name and heading, as `shopTabs` last built them.
local heading: { name: any, bar: any }

-- Puts the shop's tabs in the heading of a phone, beside Roblox's own buttons at the left. Returns the row.
local function shopTabs(width: number, height: number, taken: number): any
	screen, onPhone = roblox.Vector2.new(width, height), true
	local header = thing({}, "Frame")
	local frame = thing({
		FindFirstAncestorOfClass = function()
			return thing({}, "ScreenGui")
		end,
	})
	local menu = thing({
		window = thing({ frame = frame, header = header, title = thing(), body = thing({}, "Frame") }),
		side = thing({ Visible = false }),
		close = thing({ Position = roblox.UDim2.new(1, -30, 0.5, 0), Parent = header }),
	})
	local Shop = load("HangarMenu", {
		ShopUi = ShopUi,
		TvScale = TvScale,
		TopStrip = thing({
			taken = function()
				return taken, 0
			end,
			follow = function(_, place: () -> ())
				place()
			end,
		}),
		KeyNames = thing({
			onKeys = function()
				return false
			end,
		}),
	})
	Shop.addTab(menu, "Featured", function() end)
	heading = { name = menu.window.title, bar = header }
	return header:FindFirstChild("Tabs")
end

-- The shop on an upright phone, where the tabs have a line of their own. Its cards start 8 pixels in.
for _, width in { 402, 360 } do
	local left, right = ends(shopTabs(width, 760, 104), width)
	assert(left == 8, `the first tab of the shop starts at {left}, the cards below it at 8 ({width} wide)`)
	assert(right == width - 8, `the tabs of the shop end at {right} of {width}`)
	assert(fitted == right - left, `the tabs of the shop are fitted into {fitted} of {right - left}`)
end

-- On a phone on its side the tabs end before the player's Scrap. In Studio on 2026-12-24, SEASON lay on the "S" of
-- "SCRAP 10,000,000", because the heading only counted the number and not the word. In Titillium Web, those letters are
-- 8.12 times as wide as they are tall, and there is some room at each side of them.
local RealUi = load("ShopUi", {
	TvScale = TvScale,
	TextPx = require("../src/shared/TextPx"),
	UiText = require("../src/shared/UiText"),
	ScreenColors = require("../src/shared/ScreenColors"),
	Grades = require("../src/shared/Grades"),
	UiImages = {
		icon = function() end,
	},
	Ui = thing({
		pick = function(_, phone: number)
			return phone
		end,
		tall = function(height: number)
			return height
		end,
	}),
})
scrapWide = RealUi.scrapWidth(10_000_000)
assert(scrapWide >= 8.12 * 14 and scrapWide <= 8.12 * 14 + 20, `the Scrap needs 114 pixels and gets {scrapWide}`)
for _, width in { 667, 715, 750, 874 } do
	local _, right = ends(shopTabs(width, 302, 174), width)
	-- The close button is 44 wide with 8 on each side of it.
	assert(right <= width - 8 - 44 - 8 - scrapWide, `the tabs end at {right}, on the Scrap ({width} wide)`)
end

-- At 320x568 the Scrap covered most of the word SHOP in Studio on 2027-01-01, and at 360 wide with 10,000,000 Scrap.
-- The word stays, because it is the way to what players buy: beside the Scrap, or over it where there is no room.
-- Roblox's buttons take more of the top on some phones than others. On a phone the heading is 50 tall, the name's line
-- 24 and the Scrap's panel 24. The stand-in's Daily is 60 wide.
local function clear(name: any, scrap: any, wide: number, width: number, amount: number): boolean
	assert(name.Visible ~= false, `the name is gone ({width} wide, {amount} Scrap)`)
	if name.TextYAlignment == roblox.Enum.TextYAlignment.Top then
		local top = 25 + scrap.Position.Y.Offset - 12
		assert(top >= 24 and top + 24 <= 50, `the Scrap runs from {top} and covers the name over it ({width} wide)`)
		return true
	end
	local covered = name.Position.X.Offset + wide - (width + scrap.Position.X.Offset - scrapWide)
	assert(covered <= 0, `the Scrap covers {covered} pixels of the name ({width} wide, {amount} Scrap)`)
	return false
end

local function shopName(width: number, taken: number, amount: number): boolean
	scrapWide = RealUi.scrapWidth(amount)
	shopTabs(width, 568, taken)
	return clear(heading.name, heading.bar:FindFirstChildOfClass("Frame"), 40, width, amount)
end

local function dailyName(width: number, taken: number, amount: number): boolean
	screen, onPhone = roblox.Vector2.new(width, 568), true
	scrapWide = RealUi.scrapWidth(amount)
	local header = thing({}, "Frame")
	local title = thing({ Position = roblox.UDim2.fromOffset(taken, 0) })
	local menu = thing({
		window = thing({ body = thing({}, "Frame"), header = header, title = title }),
		close = thing({ Position = roblox.UDim2.new(1, -8, 0.5, -1), Size = roblox.UDim2.fromOffset(44, 36) }),
	})
	local Daily = load("ContractScreen", {
		ShopUi = ShopUi,
		TvScale = TvScale,
		HangarMenu = thing({
			create = function()
				return menu
			end,
		}),
	})
	local _, problem = pcall(Daily.start)
	assert(problem == STOP, problem)
	return clear(title, header:FindFirstChildOfClass("Frame"), 60, width, amount)
end

for _, width in { 320, 360, 402 } do
	for _, taken in { 104, 140, 172 } do
		for _, amount in { 0, 50_000, 10_000_000 } do
			shopName(width, taken, amount)
			dailyName(width, taken, amount)
		end
	end
end
-- One line where there is room for one.
assert(not shopName(402, 104, 50_000), "SHOP stands over the Scrap on a phone with room beside it")
assert(not dailyName(402, 104, 50_000), "DAILY stands over the Scrap on a phone with room beside it")

-- The head of the Season page: the season's name stands above the XP bar. On a phone on its side the bar cut off the "y"
-- of "Mechyard" in Studio on 2026-12-24. A PC, a phone on its side and an upright one.
for _, try in { { 1280, 620, 13 }, { 750, 290, 11 }, { 402, 620, 11 } } do
	local width, height, design = try[1], try[2], try[3]
	screen, onPhone = roblox.Vector2.new(width, height), width < 1000
	local body = thing({}, "Frame")
	local Season = load("SeasonScreen", {
		ShopUi = ShopUi,
		TvScale = TvScale,
		OfferMotion = thing({ FIRST = 0.2, BETWEEN = 0.18, PRICE_AT = 1 }),
		HangarMenu = thing({
			create = function()
				return thing({
					window = thing({ body = body }),
					toggle = thing(),
					panel = thing(),
					update = function()
						error(STOP, 0)
					end,
				})
			end,
		}),
	})
	local _, problem = pcall(Season.start)
	assert(problem == STOP, problem)
	local head = body.children[1].children[1]
	local name, bar = head.children[4], nil
	for _, child in head.children do
		if child.class == "Frame" then
			bar = child
		end
	end
	local letters = name.Position.Y.Offset + name.Size.Y.Offset / 2 + design * 1.5 / 2
	local top = head.Size.Y.Offset + bar.Position.Y.Offset - bar.Size.Y.Offset
	assert(letters <= top, `the bar covers {letters - top} pixels of the season's name on a page {width} wide`)
end

print("ok: the tabs start where the rows below them start, and end before the Scrap")
