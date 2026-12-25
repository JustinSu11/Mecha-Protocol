--!strict
-- The stars of a level past 120 hang in an arc below the number, as in Overwatch: one for each ten levels, five at most, and
-- never over the number. The real LevelBadge runs against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

-- Half of the opening for the number, as a share of the badge: the picture is 1.4 badges wide and the opening 1 / 2.3 of it.
local OPENING = 1.4 / 2.3 / 2

local made: { any } = {}
local function thing(class: string?): any
	local item: any = { ClassName = class, Visible = true, Text = "", ClearAllChildren = function() end }
	table.insert(made, item)
	return item
end
local isUploaded = true
local anyColor = roblox.Color3.new()
local modules: { [string]: any } = {
	Borders = require("../src/shared/Borders"),
	BorderShapes = require("../src/shared/BorderShapes"),
	ShopUi = {
		colors = { steel = anyColor, dim = anyColor, bone = anyColor },
		fonts = {},
		gradeColor = function()
			return anyColor
		end,
		label = function()
			return thing("TextLabel")
		end,
		outline = function() end,
	},
	UiImages = {
		icon = function(name: string): string?
			return if isUploaded then name else nil
		end,
	},
}
local shared = {
	WaitForChild = function(_: any, name: string)
		return name
	end,
}
local LevelBadge = luau.load(
	fs.readFile("src/client/LevelBadge.luau"),
	{
		debugName = "LevelBadge",
		environment = {
			game = {
				GetService = function()
					return {
						WaitForChild = function()
							return shared
						end,
					}
				end,
			},
			script = { Parent = shared },
			require = function(name: string)
				return modules[name]
			end,
			Instance = { new = thing },
			Color3 = roblox.Color3,
			ColorSequence = roblox.ColorSequence,
			Enum = roblox.Enum,
			UDim2 = roblox.UDim2,
			Vector2 = roblox.Vector2,
		},
	} :: any
)() :: any

local badge = LevelBadge.create(thing(), 100)
local function stars(level: number): { any }
	badge.show(level)
	local shown = {}
	for _, item in made do
		if item.Name and string.match(item.Name, "^Star%d") and item.Visible then
			table.insert(shown, item)
		end
	end
	return shown
end

for level, count in { [7] = 0, [60] = 0, [120] = 0, [130] = 1, [139] = 1, [160] = 4, [170] = 5, [400] = 5 } do
	local shown = stars(level)
	assert(#shown == count, `level {level} shows {#shown} stars instead of {count}`)
	local sideways = 0
	for _, star in shown do
		local x, y = star.Position.X.Scale - 0.5, star.Position.Y.Scale - 0.5
		sideways += x
		assert(y > 0, `level {level}: a star is above the middle`)
		assert(math.sqrt(x * x + y * y) - star.Size.X.Scale / 2 > OPENING, `level {level}: a star covers the number`)
	end
	assert(math.abs(sideways) < 1e-6, `level {level}: the stars aren't in the middle`)
end

-- While the star's picture is missing, letters take its place.
isUploaded = false
assert(#stars(150) == 0, "no empty pictures")
local hasLetters = false
for _, item in made do
	hasLetters = hasLetters or item.Text == "★★★"
end
assert(hasLetters, "level 150 has three stars without the picture too")
