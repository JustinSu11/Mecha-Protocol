-- A box is as big as what is in it, on every screen. Roblox's AutomaticSize counts a UIScale twice: in Studio on
-- 2026-12-24 the text box of a part's page was 1.5 times too tall at 1920x1080, and pushed BUY off the screen. Runs the
-- real src/client/Ui.luau and ShopUi.luau with stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local UDim, UDim2, Vector2 = roblox.UDim, roblox.UDim2, roblox.Vector2
-- 1280x720, 1920x1080 and a TV.
local SCALES = { 1, 1.5, 1.73 }
-- How tall the text comes out, in the units of the screens.
local TEXT = 260

local scale = 1
local classes: { [any]: string } = {}
local function signal(): any
	local calls: { () -> () } = {}
	return {
		calls = calls,
		Connect = function(_, call: () -> ())
			table.insert(calls, call)
		end,
	}
end

-- What a new label has in Roblox. The stroke around letters reads these.
local LETTERS: { [string]: any } = { TextColor3 = roblox.Color3.new(1, 1, 1), TextTransparency = 0, TextSize = 14 }
-- A stand-in for anything on the screen: every field and method is there, it knows its children, and it says when a
-- field changes.
local function thing(class: string?, fields: { [string]: any }?): any
	local values: { [string]: any } = fields or {}
	local children: { any } = {}
	local signals: { [string]: any } = {}
	local proxy = newproxy(true)
	local meta = getmetatable(proxy)
	local function changed(key: string): any
		signals[key] = signals[key] or signal()
		return signals[key]
	end
	function meta.__index(_, key: string)
		if key == "children" then
			return children
		elseif key == "IsA" then
			return function(_, name: string)
				return name == class
			end
		elseif key == "FindFirstChildOfClass" then
			return function(_, name: string)
				for _, child in children do
					if classes[child] == name then
						return child
					end
				end
				return nil
			end
		elseif key == "GetAttribute" or string.sub(key, 1, 9) == "FindFirst" then
			return function() end
		elseif key == "GetPropertyChangedSignal" then
			return function(_, name: string)
				return changed(name)
			end
		elseif key == "Changed" then
			return changed("Changed")
		elseif values[key] == nil then
			values[key] = LETTERS[key] or thing()
		end
		return values[key]
	end
	function meta.__newindex(self, key: string, value: any)
		local isNew = values[key] ~= value
		values[key] = value
		if key == "Parent" and value then
			table.insert(value.children, self)
		end
		if isNew then
			for _, name in { key, "Changed" } do
				if signals[name] then
					for _, call in signals[name].calls do
						call()
					end
				end
			end
		end
	end
	function meta.__call()
		return thing()
	end
	if class then
		classes[proxy] = class
	end
	return proxy
end

local shared = thing(nil, {
	WaitForChild = function(self, name: string)
		return if name == "Shared" then self else name
	end,
})
local modules: { [string]: any } = {
	TouchSize = require("../src/shared/TouchSize"),
	GridFit = require("../src/shared/GridFit"),
	TvScale = thing(nil, {
		isPhone = function()
			return false
		end,
		size = function(item: any)
			return item.AbsoluteSize / scale
		end,
		now = function()
			return scale
		end,
		of = function()
			return scale
		end,
	}),
}
for _, name in { "Ui", "ShopUi" } do
	modules[name] = luau.load(fs.readFile(`src/client/{name}.luau`), {
		debugName = name,
		environment = setmetatable({
			game = {
				GetService = function(_, service: string)
					return if service == "ReplicatedStorage"
						then shared
						elseif service == "TextService" then thing(nil, {
							GetTextBoundsAsync = function()
								return Vector2.new(300, TEXT)
							end,
						})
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
					modules[module] = if fs.isFile(`src/shared/{module}.luau`)
						then (require)(`../src/shared/{module}`)
						else thing()
				end
				return modules[module]
			end,
			task = {
				spawn = function(run: () -> ())
					run()
				end,
			},
			Instance = {
				new = function(class: string)
					return thing(class, { AbsoluteSize = Vector2.new(600, 40), Size = UDim2.new(), Text = "" })
				end,
			},
			Font = { new = function() end, fromEnum = thing, fromName = function() end },
			Enum = roblox.Enum,
			UDim = UDim,
			UDim2 = UDim2,
			Vector2 = Vector2,
			Color3 = roblox.Color3,
			ColorSequence = { new = function() end },
			ColorSequenceKeypoint = { new = function() end },
			NumberSequence = { new = function() end },
			NumberSequenceKeypoint = { new = function() end },
			TweenInfo = { new = function() end },
		}, { __index = getfenv() }),
	})()
end

for _, at in SCALES do
	scale = at
	for _, name in { "Ui", "ShopUi" } do
		local label, card = modules[name].card(thing("Frame"), 1)
		label.Text = "A long text about a part"
		local tall = card.Size.Y.Offset
		assert(card.Size.X.Scale == 1, "A text box isn't as wide as its panel")
		assert(tall > TEXT, `{name}.card cuts its text: {tall} at a scale of {at}`)
		assert(tall < TEXT + 30, `{name}.card is {tall} high for {TEXT} of text at a scale of {at}`)
	end

	-- A row of 200 by 60 with 10 pixels of room at the sides and 6 above and below.
	local box = thing("Frame", { Size = UDim2.new(1, 0, 0, 12) })
	local list = thing("UIListLayout", { AbsoluteContentSize = Vector2.new() })
	modules.Ui.pad(box, 10, 6)
	modules.Ui.hug(box, list, roblox.Enum.AutomaticSize.Y)
	list.AbsoluteContentSize = Vector2.new(200, 60) * at
	assert(box.Size == UDim2.new(1, 0, 0, 72), `A box as tall as its list is {box.Size} at a scale of {at}`)
	local around = box:FindFirstChildOfClass("UIPadding")
	around.PaddingTop = UDim.new(0, 0)
	assert(box.Size == UDim2.new(1, 0, 0, 66), "A box kept the height it had with more room")
	local plate = thing("Frame", { Size = UDim2.new(0, 0, 0, 30) })
	modules.Ui.hug(plate, list, roblox.Enum.AutomaticSize.X)
	assert(plate.Size == UDim2.new(0, 200, 0, 30), `A box as wide as its list is {plate.Size}`)
end

-- Every other box uses these too. AutomaticSize stays for labels that are as wide as their own words.
for _, file in fs.readDir("src/client") do
	local code = fs.readFile(`src/client/{file}`)
	for _, made in { 'Instance%.new%("Frame"%)', 'Instance%.new%("TextButton"%)', "%w+%.panel%(", "frame%(", "clear%(" } do
		for name in string.gmatch(code, `local ([%w_]+)[^\n=]* = {made}`) do
			assert(not string.find(code, `%f[%w_]{name}%.AutomaticSize =`), `{file}: {name} needs Ui.hug instead`)
		end
	end
	-- A list scrolls in real pixels: in Studio at a TV's size, 100 of CanvasPosition moved it by 100 of them.
	for line in string.gmatch(code, "CanvasPosition = [^\n]*") do
		assert(not string.find(line, "/ TvScale", 1, true), `{file} scrolls too little on a TV: {line}`)
	end
end
print("ok: boxes are as big as what is in them on every screen")
