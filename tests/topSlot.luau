-- An announcement stands at the top in the middle and must not hide a button that a player wants to press. On a phone
-- on its side the shop, the menu and the settings are at the top left. TopSlot has to name them as in the way, with the
-- game's real code, and then no banner may cover them.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local EdgeColumn = require("../src/shared/EdgeColumn")
local NoticeLayout = require("../src/shared/NoticeLayout")
local Vector2 = roblox.Vector2

local BAR = 58
local screenGui: any = {
	Enabled = true,
	IsA = function(_, class: string)
		return class == "ScreenGui"
	end,
}
local function button(left: number, middle: number, wide: number, isVisible: boolean): any
	return {
		Visible = isVisible,
		Parent = screenGui,
		AbsolutePosition = Vector2.new(left, middle - EdgeColumn.HEIGHT / 2),
		AbsoluteSize = Vector2.new(wide, EdgeColumn.HEIGHT),
		IsA = function(_, class: string)
			return class == "GuiObject"
		end,
	}
end

local column: { any } = {}
local modules: { [string]: any } = {
	EdgeColumn = EdgeColumn,
	NoticeLayout = NoticeLayout,
	HangarMenu = {
		column = function()
			return column
		end,
		foldEnds = function()
			return 0
		end,
	},
	TvScale = {
		at = function(place: any)
			return place
		end,
		size = function(item: any)
			return item.AbsoluteSize
		end,
	},
}
local function find(_, name: string)
	return name
end
local nothing = {
	FindFirstChild = function()
		return nil
	end,
}
local TopSlot = luau.load(fs.readFile("src/client/TopSlot.luau"), {
	debugName = "TopSlot",
	environment = {
		game = {
			GetService = function(_, name: string)
				if name == "ReplicatedStorage" then
					return {
						WaitForChild = function()
							return { WaitForChild = find }
						end,
					}
				end
				return {
					LocalPlayer = {
						FindFirstChildOfClass = function()
							return nothing
						end,
					},
				}
			end,
		},
		script = { Parent = { WaitForChild = find } },
		require = function(name: string)
			return modules[name]
		end,
	},
})()

local NEWS = "Justin: Servers restart in 5 minutes for the new arena."
local LONG =
	"Justin: Double Scrap all weekend! Fight with a squad to get the new contracts, and claim your rewards before Monday."
for name, size in { small = { 715, 322 }, SE = { 667, 375 }, iPhone = { 874, 402 } } do
	local width, height = size[1], size[2] - BAR
	local over = { AbsolutePosition = Vector2.zero, AbsoluteSize = Vector2.new(width, height) }
	column = {}
	for _, row in { EdgeColumn.SHOP, EdgeColumn.MENU, EdgeColumn.SETTINGS } do
		local left, middle, wide = EdgeColumn.place(row, width, height, false)
		table.insert(column, button(left, middle, wide, true))
	end
	local blockers = TopSlot.blockers(over)
	assert(#blockers == 3, `{name}: {#blockers} of the three buttons are in the way`)
	-- The match lines and the tip leave no free place at the top.
	table.insert(blockers, { left = width * 0.35, right = width, top = 0, bottom = 60 })
	for _, text in { NEWS, LONG } do
		local slot = NoticeLayout.placeBanner(width, height, BAR, 2, blockers, text)
		for at, item in column do
			local isBeside = slot.left >= item.AbsolutePosition.X + item.AbsoluteSize.X
			local isBelow = slot.top >= item.AbsolutePosition.Y + item.AbsoluteSize.Y
			assert(isBeside or isBelow, `{name}: the announcement covers button {at}`)
		end
	end
	-- Hidden ones, as in a fight, take no room.
	for _, item in column do
		item.Visible = false
	end
	assert(#TopSlot.blockers(over) == 0, `{name}: a hidden button takes room`)
end

-- The tip, the goal and the lines took all the room on the smallest iPhone, so the card for a rare part never came, and
-- the announcement lay over the goal (Studio's device emulator, 2026-12-25). They make way there, and the card fits.
local phones = { ["on its side"] = { 667, 375 }, upright = { 375, 667 } }
for name, size in phones do
	local screen = Vector2.new(size[1], size[2] - BAR)
	assert(not TopSlot.takesRoom(screen), `{name}: the tip hides for nothing`)
	TopSlot.hasCard = true
	assert(TopSlot.takesRoom(screen), `{name}: the tip stays in the way of the card`)
	TopSlot.hasCard, TopSlot.banner = false, { left = 100, right = 500, top = 2, bottom = 40 }
	assert(TopSlot.takesRoom(screen), `{name}: the goal stays under the announcement`)
	TopSlot.banner = nil
	column = {}
	for _, row in { EdgeColumn.SHOP, EdgeColumn.MENU, EdgeColumn.SETTINGS } do
		local left, middle, wide = EdgeColumn.place(row, screen.X, screen.Y, false)
		table.insert(column, button(left, middle, wide, true))
	end
	local blockers = TopSlot.blockers({ AbsolutePosition = Vector2.zero, AbsoluteSize = screen })
	local card = NoticeLayout.placeCard(screen.X, screen.Y, BAR, 8, blockers, "Dana made it from 10 parts", "")
	assert(card.fits, `{name}: no room for a rare part's card in the hangar`)
end
for name, size in { iPad = { 820, 1180 }, PC = { 1280, 720 } } do
	TopSlot.hasCard = true
	assert(not TopSlot.takesRoom(Vector2.new(size[1], size[2] - BAR)), `{name}: there is room for both`)
end

print("An announcement leaves the shop, the menu and the settings free on a phone")
