-- A player with only a controller is never told to press a key, click or tap. Xbox buttons go by "X", PlayStation's by
-- "Square". The real module runs against a stand-in for Roblox, which returns names such as "ButtonX".
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

assert(fs.isFile("src/client/KeyNames.luau"), "nothing names a controller's buttons")

local Enum = roblox.Enum
local listeners = {}
local names: { [string]: string } = {}
local input: any = {
	PreferredInput = "KeyboardAndMouse",
	GetStringForKeyCode = function(_, code)
		return names[code.Name] or ""
	end,
	GetPropertyChangedSignal = function()
		return {
			Connect = function(_, listener)
				listeners[listener] = true
				return {
					Disconnect = function()
						listeners[listener] = nil
					end,
				}
			end,
		}
	end,
}
local function switch(to: string)
	input.PreferredInput = to
	for listener in listeners do
		listener()
	end
end

-- PreferredInput isn't in Lune.
local enums = setmetatable({
	PreferredInput = { Touch = "Touch", Gamepad = "Gamepad", KeyboardAndMouse = "KeyboardAndMouse" },
}, {
	__index = function(_, name)
		return Enum[name]
	end,
})
local KeyNames = luau.load(luau.compile(fs.readFile("src/client/KeyNames.luau")), {
	debugName = "KeyNames",
	environment = {
		Enum = enums,
		game = {
			GetService = function()
				return input
			end,
		},
	},
})()

-- What Roblox's reference lists for each controller.
names = { ButtonX = "ButtonX", ButtonY = "ButtonY", ButtonL2 = "ButtonLT" }
assert(KeyNames.pad(Enum.KeyCode.ButtonX) == "X", "an Xbox's X")
assert(KeyNames.pad(Enum.KeyCode.ButtonY) == "Y", "an Xbox's Y")
assert(KeyNames.pad(Enum.KeyCode.ButtonL2) == "LT", "an Xbox's left trigger")
names = { ButtonSelect = "ButtonSelect" }
assert(KeyNames.pad(Enum.KeyCode.ButtonSelect) == "View", "an Xbox's View")
names = { ButtonX = "ButtonSquare", ButtonY = "ButtonTriangle", ButtonA = "ButtonCross" }
assert(KeyNames.pad(Enum.KeyCode.ButtonX) == "Square", "a PlayStation's Square")
assert(KeyNames.pad(Enum.KeyCode.ButtonY) == "Triangle", "a PlayStation's Triangle")
assert(KeyNames.pad(Enum.KeyCode.ButtonA) == "Cross", "a PlayStation's Cross")

-- A text follows the player from one input to another, until it is gone.
local gone = {}
local item = {
	Destroying = {
		Connect = function(_, listener)
			table.insert(gone, listener)
		end,
	},
}
local shown = ""
KeyNames.follow(item, function()
	shown = if KeyNames.onPad() then "pad" elseif KeyNames.onKeys() then "keys" else "neither"
end)
assert(shown == "keys", "a keyboard isn't told its key")
switch("Gamepad")
assert(shown == "pad", "the text stays after switching to a controller")
switch("Touch")
assert(shown == "neither", "a touch screen is told a key or a button")
for _, listener in gone do
	listener()
end
switch("Gamepad")
assert(shown == "neither", "a destroyed text still listens")

-- Every screen that names a key or a press asks which input the player uses, and none goes by a keyboard being there.
local SCREENS = {
	"AbilityDials",
	"ClanScreen",
	"CrateScreen",
	"Pilot",
	"ShopUi",
	"SkipCover",
	"StatsScreen",
	"Tablet",
	"TipPrompt",
	"WeaponBar",
	"Wheel",
}
for _, name in SCREENS do
	local source = fs.readFile(`src/client/{name}.luau`)
	assert(string.find(source, 'WaitForChild("KeyNames")', 1, true), `{name} doesn't ask KeyNames`)
	assert(not string.find(source, "KeyboardEnabled", 1, true), `{name} shows keys to any device with a keyboard`)
end

print("ok: a controller is told its own buttons")
