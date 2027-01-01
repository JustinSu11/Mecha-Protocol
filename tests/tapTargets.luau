-- On a phone every button a thumb has to hit is at least 44 pixels, and no letters are under 11, the smallest in the
-- design's phone frames. A PC keeps the design's sizes. Runs the real src/client/Ui.luau and ShopUi.luau against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BuilderLayout = require("../src/shared/BuilderLayout")
local GridFit = require("../src/shared/GridFit")
local TextPx = require("../src/shared/TextPx")
local TouchSize = require("../src/shared/TouchSize")

assert(TouchSize.button(36, true) == 44, "a button on a phone is too small to hit")
assert(TouchSize.button(84, true) == 84, "a big button shrank")
assert(TouchSize.button(36, false) == 36, "a PC lost the design's size")

-- What a new label has in Roblox. The stroke around letters reads these.
local LETTERS: { [string]: any } = { TextColor3 = roblox.Color3.new(1, 1, 1), TextTransparency = 0, TextSize = 14 }
-- A stand-in for anything on the screen: every field and method is there.
local function thing(fields: { [string]: any }?): any
	local values: { [string]: any } = fields or {}
	local proxy = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key: string)
		if key == "IsA" or key == "GetAttribute" or string.sub(key, 1, 9) == "FindFirst" then
			return function() end
		end
		if values[key] == nil then
			values[key] = LETTERS[key] or thing()
		end
		return values[key]
	end
	function meta.__newindex(_, key: string, value: any)
		values[key] = value
	end
	function meta.__call()
		return thing()
	end
	return proxy
end

-- The real modules, as they load on a touch screen or a PC.
local function load(isTouch: boolean): any
	local input = thing({
		PreferredInput = if isTouch
			then roblox.Enum.PreferredInput.Touch
			else roblox.Enum.PreferredInput.KeyboardAndMouse,
	})
	local shared = thing({
		WaitForChild = function(self, name: string)
			return if name == "Shared" then self else name
		end,
	})
	local modules: { [string]: any } = {
		TouchSize = TouchSize,
		GridFit = GridFit,
		TvScale = thing({
			size = function()
				return roblox.Vector2.new(844, 390)
			end,
			now = function()
				return 1
			end,
		}),
	}
	local function run(name: string)
		modules[name] = luau.load(fs.readFile(`src/client/{name}.luau`), {
			debugName = name,
			environment = setmetatable({
				game = {
					GetService = function(_, service: string)
						return if service == "UserInputService"
							then input
							elseif service == "ReplicatedStorage" then shared
							else thing()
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
						-- The shared pieces are plain code, so they are the real ones.
						local isShared = fs.isFile(`src/shared/{module}.luau`)
						modules[module] = if isShared then (require :: any)(`../src/shared/{module}`) else thing()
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
				Font = roblox.Font,
				ColorSequence = roblox.ColorSequence,
				NumberSequence = roblox.NumberSequence,
				NumberSequenceKeypoint = roblox.NumberSequenceKeypoint,
				ColorSequenceKeypoint = roblox.ColorSequenceKeypoint,
			}, { __index = getfenv() }),
		})()
		return modules[name]
	end
	run("Ui")
	return run("ShopUi")
end

for _, isTouch in { true, false } do
	local ShopUi = load(isTouch)
	local close = ShopUi.window(thing(), "Shop").close
	local tab = ShopUi.tabs(thing(), { "Parts" }).Parts
	if isTouch then
		assert(close.Size.Y.Offset >= 44 and close.Size.X.Offset >= 44, "a window's X is too small for a thumb")
		assert(tab.Size.Y.Offset >= 44, "a tab is too low for a thumb")
		assert(ShopUi.TABS_HEIGHT >= tab.Size.Y.Offset, "a tab sticks out of its row")
	else
		assert(close.Size.Y.Offset == 34 and tab.Size.Y.Offset == 34, "a PC lost the design's sizes")
	end
end

-- The builder on phones: an iPhone SE and a bigger one, upright and sideways.
for _, screen in { { 667, 375 }, { 844, 390 }, { 375, 667 }, { 390, 844 } } do
	local width, height = screen[1], screen[2]
	local name = `on a {width} by {height} phone`
	local idle = BuilderLayout.of(width, height, nil)
	assert(idle.tools.h >= 44 and idle.ends.h >= 44, `the bar's buttons are too low {name}`)
	local more = assert(idle.more)
	local rows = math.ceil(BuilderLayout.MORE / idle.moreColumns)
	assert(GridFit.cell(more.h, rows, BuilderLayout.BUTTON_GAP) >= 44, `the other tools are too low {name}`)
	if idle.chip then
		assert(idle.chip.h >= 44, `the numbers' button is too low {name}`)
	end
	local list = BuilderLayout.of(width, height, "Parts", false, true)
	local blocks = assert(list.blocks)
	local lines = math.ceil(BuilderLayout.BLOCKS / list.blockColumns)
	assert(GridFit.cell(blocks.h, lines, list.gap) >= 44, `the kinds of block are too low {name}`)
	assert(assert(list.cards).h >= list.card.h, `the parts have no room for one card {name}`)
end

-- No letters are under 11 pixels, on any screen: the small sizes are the ones phones get. `text` takes the letters' own
-- size, and Roblox's TextSize is the height of a line, half as much again.
local LETTERS, LINE = 11, 16
assert(TextPx.size(18, true, LETTERS) >= LINE and TextPx.size(LETTERS, true) >= LINE, "a phone shrinks small letters")
for _, file in fs.readDir("src/client") do
	for number, line in string.split(fs.readFile(`src/client/{file}`), "\n") do
		local sizes = {}
		for size in string.gmatch(line, "pick%(%d+, (%d+)%)") do
			-- `pick` also places things. Only a line that writes or styles words counts.
			if string.find(line, "text%(") or string.find(line, "TextSize") or string.find(line, "<font size") then
				table.insert(sizes, size)
			end
		end
		local set = string.match(line, "%.TextSize = (.+)$") or string.match(line, "TextSize, [%w%.]*TextSize = (.+)$")
		if set then
			for size in string.gmatch(set, "then (%d+)") do
				table.insert(sizes, size)
			end
			for size in string.gmatch(set, "else (%d+)") do
				table.insert(sizes, size)
			end
			table.insert(sizes, string.match(set, "^(%d+)$"))
		end
		for _, size in sizes do
			local least = if string.find(line, "text%(") then LETTERS else LINE
			assert(tonumber(size) :: number >= least, `text of {size} pixels: {file}:{number}`)
		end
	end
end

print("ok: buttons a thumb can hit and text a phone can read")
