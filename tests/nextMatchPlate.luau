-- The plate at the top of the hangar's screen fits between Roblox's own buttons and the edge of the screen. In Studio on
-- 2026-12-24 "DRIVE INTO AN AIRLOCK TO FIGHT" ran 11 pixels off the right edge of an upright iPhone, 401 wide, where
-- Roblox's buttons took the first 179. Runs the real src/client/HangarHead.luau with stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local TextPx = require("../src/shared/TextPx")

local screen = roblox.Vector2.new(401, 760)
local taken = 179
-- Studio measured this line 201 wide with letters of 15.
local WIDE = 201 / 15
local modules: { [string]: any } = {
	EdgeColumn = require("../src/shared/EdgeColumn"),
	TextPx = TextPx,
	ShopUi = {
		pick = function(_, phone: number)
			return phone
		end,
		text = function(_, phone: number)
			return TextPx.size(phone, true, phone)
		end,
		textWidth = function(_, _, size: number)
			return WIDE * size / TextPx.LINE
		end,
		label = function(parent: any)
			local label = roblox.Instance.new("TextLabel")
			label.Parent = parent
			return label
		end,
		colors = { steel = roblox.Color3.new(), head = roblox.Color3.new() },
		fonts = {},
	},
	TopStrip = {
		height = function()
			return 58
		end,
		taken = function()
			return taken, 0
		end,
	},
	TvScale = {
		size = function()
			return screen
		end,
	},
}
-- The level, the goal and the tip aren't made here.
for _, name in
	{
		"BuyButton",
		"HangarMenu",
		"HoverFlip",
		"LevelBadge",
		"Pad",
		"PartGoal",
		"PartPreview",
		"PartPrices",
		"Parts",
		"Track",
	}
do
	modules[name] = {}
end
modules.UiText = {}
local finder = {
	WaitForChild = function(self, name: string)
		return if name == "Shared" then self else name
	end,
}
local HangarHead = luau.load(luau.compile(fs.readFile("src/client/HangarHead.luau")), {
	debugName = "HangarHead",
	environment = setmetatable({
		game = {
			GetService = function()
				return finder
			end,
		},
		script = { Parent = finder },
		require = function(name: string)
			return assert(modules[name], name)
		end,
		Instance = roblox.Instance,
		Enum = roblox.Enum,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
		NumberSequence = roblox.NumberSequence,
		NumberSequenceKeypoint = roblox.NumberSequenceKeypoint,
	}, { __index = getfenv() }),
})()

local tag = HangarHead.tag(roblox.Instance.new("ScreenGui"))
local label = tag.frame:FindFirstChildOfClass("TextLabel")
-- Shows the longest line there is, and returns the letters it got.
local function letters(width: number, left: number, right: number): number
	screen, taken = roblox.Vector2.new(width, 760), left
	tag.show("Drive into an airlock to fight", true, right)
	local size, at = tag.frame.Size.X.Offset, tag.frame.Position.X.Offset
	-- Its slanted ends reach 8 further. Offsets are whole pixels, so it can be 1 or 2 off.
	assert(at - size / 2 - 8 >= left - 1, `the plate covers Roblox's buttons on a screen {width} wide`)
	assert(
		at + size / 2 + 8 <= width - right + 2,
		`the plate runs {at + size / 2 + 8 - width + right} pixels too far on {width}`
	)
	local got = label.TextSize / TextPx.LINE
	assert(WIDE * got <= size, `the words are wider than their plate on a screen {width} wide`)
	return got
end
-- Upright phones, from a Galaxy A06 to a big iPhone. 11 pixels are the smallest letters on a phone.
for _, width in { 360, 390, 401, 412, 440 } do
	assert(letters(width, 179, 0) >= 10.5, `the letters are too small on a screen {width} wide`)
end
-- With room to spare the letters keep the design's 15, also beside the level on a phone on its side.
assert(math.abs(letters(800, 179, 208) - 15) < 0.5, "the letters got smaller for nothing")
print("ok: the plate at the top of the hangar fits on every phone")
