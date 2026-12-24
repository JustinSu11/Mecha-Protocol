--!strict
-- An invite's card never covers the lines of the next match. In a two-player playtest on 2026-12-24, in a window 706
-- pixels wide, it lay over their right half. The real card runs here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local EdgeColumn = require("../src/shared/EdgeColumn")
local Vector2 = roblox.Vector2

-- Stands in for everything on the screen that doesn't matter here. It remembers what it is told.
local function anything(): any
	return setmetatable({}, {
		__index = function(self, key)
			local made = anything()
			rawset(self, key, made)
			return made
		end,
		__call = function()
			return anything()
		end,
	})
end

type Box = { x: number, y: number, w: number, h: number }
local screen = Vector2.new(0, 0)
local lines: Box? = nil
local playerGui = {
	FindFirstChild = function()
		return {
			FindFirstChild = function(_, name: string): any
				assert(name == "MatchPlate", name)
				local box = lines
				return if box
					then {
						Visible = true,
						AbsolutePosition = Vector2.new(box.x, box.y),
						AbsoluteSize = Vector2.new(box.w, box.h),
						IsA = function()
							return true
						end,
					}
					else nil
			end,
		}
	end,
}
local gui = anything()
local function same(size: number): number
	return size
end
local ShopUi = anything()
ShopUi.text, ShopUi.tall = same, same
gui.AbsolutePosition = Vector2.new(0, 0)
local modules: { [string]: any } = {
	EdgeColumn = EdgeColumn,
	ShopUi = ShopUi,
	TipEdge = {
		of = function()
			return 0
		end,
	},
	TvScale = {
		fit = function() end,
		at = function(point)
			return point
		end,
		size = function(item)
			return if item == gui then screen else item.AbsoluteSize
		end,
	},
}
local parent = {
	WaitForChild = function(_, name: string)
		return name
	end,
}
local InviteAlert = luau.load(luau.compile(fs.readFile("src/client/InviteAlert.luau")), {
	debugName = "InviteAlert",
	environment = {
		Enum = roblox.Enum,
		UDim2 = roblox.UDim2,
		Vector2 = Vector2,
		Instance = {
			new = function(class: string)
				return if class == "ScreenGui" then gui else anything()
			end,
		},
		require = function(name: string)
			return modules[name] or anything()
		end,
		script = { Parent = parent },
		game = {
			GetService = function(_, name: string): any
				return if name == "Players"
					then {
						LocalPlayer = {
							WaitForChild = function()
								return playerGui
							end,
						},
					}
					else {
						WaitForChild = function()
							return parent
						end,
					}
			end,
		},
	},
})()

-- Where the card is on a screen this wide and high, below another alert that reaches down to `above`.
local function show(width: number, height: number, shown: Box?, above: number): Box
	screen, lines = Vector2.new(width, height), shown
	local alert = InviteAlert.create("SquadAlert", nil, "Join squad")
	alert.place(above)
	local size, at = alert.card.Size, alert.card.Position
	return { x = width + at.X.Offset - size.X.Offset, y = at.Y.Offset, w = size.X.Offset, h = size.Y.Offset }
end
local function covers(one: Box, two: Box): boolean
	return one.x < two.x + two.w and two.x < one.x + one.w and one.y < two.y + two.h and two.y < one.y + one.h
end

for name, given: { any } in
	{
		["a small window"] = { 706, 660, { x = 230, y = 106, w = 245, h = 51 } },
		["an upright tablet"] = { 768, 1024, { x = 244, y = 70, w = 280, h = 70 } },
		["an upright phone"] = { 360, 640, { x = 20, y = 60, w = 320, h = 60 } },
	}
do
	local card = show(given[1], given[2], given[3], 0)
	assert(not covers(card, given[3]), `the invite covers the next match's lines on {name}`)
	assert(card.y + card.h < given[2] / 2, `the invite is in the middle of {name}`)
	-- A clan invite that is up stays clear too.
	assert(show(given[1], given[2], given[3], 300).y >= 300, `two invites cover each other on {name}`)
end

-- Where there is room beside the lines, the card stays at the top as in its frame, docs/screens/stats/squad-invite.jpg.
for name, given: { any } in
	{
		["a PC"] = { 1280, 720, { x = 500, y = 70, w = 280, h = 90 } },
		["a phone held sideways"] = { 844, 390, { x = 320, y = 50, w = 204, h = 60 } },
	}
do
	local card = show(given[1], given[2], given[3], 0)
	assert(not covers(card, given[3]), `the invite covers the next match's lines on {name}`)
	assert(card.y == show(given[1], given[2], nil, 0).y, `the lines beside the invite push it down on {name}`)
end
-- The menu button and the shop's stay free on an upright phone, also without the lines of a match. In Studio on 2026-12-24
-- the card covered the menu button on one 390 pixels wide.
for _, size in { { 390, 786 }, { 360, 742 }, { 320, 568 } } do
	local burger = EdgeColumn.burger(size[1], size[2], false)
	local shopX, shopY, shopWide = EdgeColumn.shop(size[1], size[2], false)
	local menu, shop =
		{ x = burger.x, y = burger.y - 22, w = 44, h = 44 }, { x = shopX, y = shopY - 22, w = shopWide, h = 44 }
	for _, shown in { { x = size[1] / 2 - 87, y = 110, w = 174, h = 50 }, false } :: { Box | false } do
		local card = show(size[1], size[2], shown or nil, 0)
		assert(not covers(card, menu), `the invite covers the menu button on a phone {size[1]} pixels wide`)
		assert(not covers(card, shop), `the invite covers the shop's button on a phone {size[1]} pixels wide`)
		assert(card.x + card.w <= size[1] and card.w >= 240, `the invite is {card.w} pixels wide on {size[1]}`)
	end
end
print("ok: an invite stays clear of the next match's lines and the menu button")
