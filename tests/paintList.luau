--!strict
-- PAINT opens its list of paints at the color that is chosen. With many colors a player had to scroll to find it. A
-- controller starts on that color too.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BuilderLayout = require("../src/shared/BuilderLayout")
local Paint = require("../src/shared/Paint")

-- The scroll alone: a list 200 high that stays put while the swatch shows, and else puts it in the middle.
assert(BuilderLayout.scrollTo(0, 200, 90, 38) == 0, "The list moved although the color showed")
assert(BuilderLayout.scrollTo(300, 200, 320, 38) == 300, "The list moved although the color showed")
assert(BuilderLayout.scrollTo(0, 200, 600, 38) == 519, "A color far down isn't in the middle")
assert(BuilderLayout.scrollTo(500, 200, 180, 38) == 99, "A color above isn't in the middle")
assert(BuilderLayout.scrollTo(0, 200, 180, 38) == 99, "A color cut off at the bottom stays cut off")
assert(BuilderLayout.scrollTo(400, 200, 40, 38) == 0, "The list can't scroll past its top")

-- Then the real panel. The colors are in a grid of 5, under 90 pixels of headings and areas, in a list 200 high.
local COLUMNS, STEP, ABOVE, SWATCH, VIEW, LIST_TOP = 5, 43, 90, 38, 200, 120
local scale = 1
local swatches: { [number]: any } = {}
local list: any = nil

local function signal(): any
	local handlers: { () -> () } = {}
	return {
		Connect = function(_, handler)
			table.insert(handlers, handler)
		end,
		fire = function()
			for _, handler in handlers do
				handler()
			end
		end,
	}
end

local function thing(kind: string): any
	local signals: { [string]: any } = {}
	local item: any = {
		kind = kind,
		Visible = true,
		AbsoluteContentSize = roblox.Vector2.zero,
		AbsoluteSize = roblox.Vector2.new(250, 400),
		CanvasPosition = roblox.Vector2.zero,
		Activated = signal(),
		FindFirstChildOfClass = function() end,
	}
	item.GetPropertyChangedSignal = function(_, name)
		signals[name] = signals[name] or signal()
		return signals[name]
	end
	return item
end

local modules: { [string]: any } = {
	BuildEdit = {},
	BuildRules = {},
	EffectColor = require("../src/shared/EffectColor"),
	-- Every color is open and listed, so the list is long.
	ColorLocks = {
		isOpen = function()
			return true
		end,
		isListed = function()
			return true
		end,
		hasFinish = function()
			return true
		end,
	},
	Paint = Paint,
	BuilderLayout = BuilderLayout,
	ShopUi = {
		colors = setmetatable({}, {
			__index = function()
				return roblox.Color3.new()
			end,
		}),
		fonts = {},
		scroll = function()
			list = thing("ScrollingFrame")
			list.AbsolutePosition = roblox.Vector2.new(0, LIST_TOP)
			list.AbsoluteSize = roblox.Vector2.new(250, VIEW) * scale
			return list
		end,
		grid = function()
			return thing("Frame")
		end,
		section = function()
			return thing("TextLabel")
		end,
		label = function()
			return thing("TextLabel")
		end,
		button = function()
			return thing("TextButton")
		end,
		tall = function(size)
			return size
		end,
		text = function(size)
			return size
		end,
		tint = function() end,
		stroke = function() end,
		fitText = function() end,
	},
	HoverFlip = {},
	TvScale = {
		now = function()
			return scale
		end,
		size = function()
			return roblox.Vector2.new(250, 400)
		end,
	},
}

local parent = thing("Frame")
local BuilderPaint = luau.load(fs.readFile("src/client/BuilderPaint.luau"), {
	debugName = "BuilderPaint",
	environment = {
		game = {
			GetService = function()
				return {
					WaitForChild = function()
						return {
							WaitForChild = function(_, name)
								return name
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
			return assert(modules[name], `No stand-in for {name}`)
		end,
		Instance = {
			new = function(kind)
				local item = thing(kind)
				if kind ~= "TextButton" then
					return item
				end
				-- A swatch is where the grid puts it, drawn bigger on a TV, less what the list has scrolled. That is in real
				-- pixels: in Studio, at TV size, 100 of CanvasPosition moved the list by 100 real pixels.
				return setmetatable({}, {
					__index = function(_, key)
						if key == "AbsolutePosition" then
							local row = item.LayoutOrder // COLUMNS
							local y = LIST_TOP + (ABOVE + row * STEP) * scale - list.CanvasPosition.Y
							return roblox.Vector2.new(0, y)
						elseif key == "AbsoluteSize" then
							return roblox.Vector2.new(SWATCH, SWATCH) * scale
						end
						return item[key]
					end,
					__newindex = function(self, key, value)
						item[key] = value
						if key == "LayoutOrder" then
							swatches[value] = self
						end
					end,
				})
			end,
		},
		task = {
			wait = function() end,
			defer = function(run)
				run()
			end,
			spawn = function(run)
				run()
			end,
		},
		UDim = roblox.UDim,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
		Color3 = roblox.Color3,
		Enum = roblox.Enum,
	},
})() :: any

local painter: any = nil
local function make()
	table.clear(swatches)
	painter = BuilderPaint.new(parent, {}, {}, {}, {
		redraw = function() end,
		all = function() end,
		resetAll = function() end,
		say = function() end,
	})
end

local function show(visible: boolean)
	parent.Visible = visible
	parent:GetPropertyChangedSignal("Visible").fire()
end

local function inView(at: number): boolean
	local top = swatches[at].AbsolutePosition.Y - LIST_TOP
	return top >= 0 and top + SWATCH * scale <= VIEW * scale
end

-- 1.73 is how much bigger a TV with 1080 lines draws the screens.
for _, tv in { 1, 1.73 } do
	scale = tv
	make()
	local far = #Paint.palette
	assert(far > 40 and swatches[far], "The list should be long")

	-- A new visit starts with the first color, which shows at the top with the headings.
	show(false)
	show(true)
	assert(list.CanvasPosition.Y == 0, "The list scrolled away from its top for the first color")

	-- A color far down, then the list left at its top, as a controller leaves it.
	swatches[far].Activated.fire()
	show(false)
	list.CanvasPosition = roblox.Vector2.zero
	assert(not inView(far), "The color should be out of sight here")
	show(true)
	assert(inView(far), "PAINT doesn't open at the chosen color")
	assert(painter.first() == swatches[far], "A controller doesn't start on the chosen color")

	-- Where the color already shows, the list stays where the player left it.
	local left = list.CanvasPosition.Y - 10
	show(false)
	list.CanvasPosition = roblox.Vector2.new(0, left)
	show(true)
	assert(list.CanvasPosition.Y == left, "The list moved although the color showed")
end

print("ok: the paints open at the chosen color")
