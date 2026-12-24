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
local ShopUi = thing({
	TABS_HEIGHT = TABS_HEIGHT,
	HEADER_HEIGHT = 52,
	pick = function(pc: number, phone: number)
		return if onPhone then phone else pc
	end,
	text = function(design: number)
		return design * 1.5
	end,
	textWidth = function()
		return 60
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
							return if name == "Shared" then self else name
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

-- The shop on an upright phone, where the tabs have a line of their own. Its cards start 8 pixels in.
for _, width in { 402, 360 } do
	screen, onPhone = roblox.Vector2.new(width, 760), true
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
				return 104, 0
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
	local left, right = ends(header:FindFirstChild("Tabs"), width)
	assert(left == 8, `the first tab of the shop starts at {left}, the cards below it at 8 ({width} wide)`)
	assert(right == width - 8, `the tabs of the shop end at {right} of {width}`)
	assert(fitted == right - left, `the tabs of the shop are fitted into {fitted} of {right - left}`)
end

print("ok: the tabs start where the rows below them start")
