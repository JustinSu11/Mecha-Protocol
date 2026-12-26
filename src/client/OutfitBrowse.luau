--!strict
-- The panel at the right of the outfit editor: the kinds of one tab, a search over Roblox's whole Marketplace, and a
-- card for each thing. Pressing a card puts it on for free. Built to the frames in docs/screens/outfit.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuyText = require(Shared:WaitForChild("BuyText"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local MarketItem = require(Shared:WaitForChild("MarketItem"))
local Outfit = require(Shared:WaitForChild("Outfit"))
local PadPick = require(Shared:WaitForChild("PadPick"))
local UiText = require(Shared:WaitForChild("UiText"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local OutfitCatalog = require(script.Parent:WaitForChild("OutfitCatalog"))
local OutfitWorn = require(script.Parent:WaitForChild("OutfitWorn"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local OutfitBrowse = {}

export type Calls = {
	put: (pieces: { Outfit.Piece }) -> (),
	takeOff: (pieces: { Outfit.Piece }) -> (),
	paint: (skin: string?) -> (),
}
export type Panel = { frame: Frame, open: (group: Outfit.Group) -> (), show: (worn: Outfit.Outfit) -> () }
type Card = { button: TextButton, edge: UIStroke, tag: TextLabel, item: MarketItem.Item }
type Swatch = { edge: UIStroke, mark: TextLabel, skin: string? }

local pick, colors, fonts = ShopUi.pick, ShopUi.colors, ShopUi.fonts
local PAD, GAP = pick(10, 5), pick(8, 4)
-- The row with the search and the order, and the width of the order's button.
local SEARCH, SORT = ShopUi.tall(pick(38, 32)), pick(142, 104)
-- A card: how wide at least, the most on a line, and how tall its picture and its plate are.
local LEAST, MOST = pick(104, 80), 4
-- A PC has room for two lines of the name.
local ART, PLATE, NAME = pick(94, 66), pick(72, 34), pick(44, 16)
-- One line of words on the plate.
local LINE = pick(22, 17)
local TAG_WIDE, TAG_TALL = pick(66, 52), pick(21, 16)
-- The colors of the skin: how many on a line.
local SWATCHES = 4
-- Seconds from the last letter typed to the search, and from a failed one to the next try.
local TYPED, TRY_AGAIN = 0.6, 5
-- The next cards load once the end of the list is less than this many heights of it away.
local AHEAD = 1.5
local LONGEST = 60
local BAR = 6

local function grid(scroll: ScrollingFrame): UIGridLayout
	local layout = Instance.new("UIGridLayout")
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = scroll
	layout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		scroll.CanvasSize = UDim2.fromOffset(0, layout.AbsoluteContentSize.Y / TvScale.now() + 4)
	end)
	return layout
end

local function scrolling(parent: Instance): ScrollingFrame
	local scroll = Instance.new("ScrollingFrame")
	scroll.Selectable = false
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.CanvasSize = UDim2.new()
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.ScrollBarThickness = BAR
	scroll.ScrollBarImageColor3 = colors.dim
	-- The white line around a worn card at the edge isn't cut off, and the cards end before the bar.
	ShopUi.pad(scroll, 2, 2)
	local room = scroll:FindFirstChildOfClass("UIPadding")
	if room then
		room.PaddingRight = UDim.new(0, BAR + 4)
	end
	scroll.Parent = parent
	return scroll
end

-- The white tag on what the pilot has on.
local function wearing(button: TextButton): TextLabel
	local tag = ShopUi.label(button, "WEARING", 12, fonts.title)
	tag.TextSize = ShopUi.text(12, 11)
	tag.TextXAlignment = Enum.TextXAlignment.Center
	tag.TextColor3 = colors.ink
	tag.BackgroundTransparency = 0
	tag.BackgroundColor3 = colors.on
	tag.AnchorPoint = Vector2.new(1, 0)
	tag.Position, tag.Size = UDim2.fromScale(1, 0), UDim2.fromOffset(TAG_WIDE, TAG_TALL)
	tag.Visible = false
	return tag
end

function OutfitBrowse.create(parent: Instance, calls: Calls): Panel
	local frame = ShopUi.panel(parent)
	frame.Active = true
	frame.ClipsDescendants = true

	local group: Outfit.Group = "Accessories"
	-- The kind that was open last on each tab.
	local chipOf: { [Outfit.Group]: number } = {}
	-- The order the player picked. Until then the search decides.
	local sortAt: number? = nil
	local worn: Outfit.Outfit = { pieces = {} }
	local cards: { Card } = {}
	local swatches: { Swatch } = {}
	-- Counts the searches, so an answer that comes too late is thrown away.
	local round = 0
	local more: OutfitCatalog.More? = nil
	local isLoading, isDone = false, true

	local rows: { [Outfit.Group]: { [string]: TextButton } } = {}
	for name, chips in OutfitCatalog.CHIPS do
		local names: { string } = {}
		for at, chip in chips do
			names[at] = chip.name
		end
		local holder = Instance.new("Frame")
		holder.Name = name
		holder.BackgroundTransparency = 1
		holder.Position = UDim2.fromOffset(PAD, pick(4, 3))
		holder.Size = UDim2.new(1, -2 * PAD, 0, ShopUi.TABS_HEIGHT)
		holder.Visible = false
		holder.Parent = frame
		local buttons = ShopUi.tabs(holder, names)
		holder:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
			ShopUi.fitTabs(buttons, TvScale.size(holder).X)
		end)
		rows[name] = buttons
	end

	local search = Instance.new("TextBox")
	search.BackgroundColor3 = colors.well
	search.BorderSizePixel = 0
	search.FontFace = fonts.body
	search.TextSize = ShopUi.text(16, 13)
	search.TextColor3 = colors.bone
	search.PlaceholderText = "Search the Marketplace"
	search.PlaceholderColor3 = colors.dim
	search.Text = ""
	search.ClearTextOnFocus = false
	search.TextXAlignment = Enum.TextXAlignment.Left
	search.ClipsDescendants = true
	ShopUi.stroke(search, colors.raised)
	ShopUi.pad(search, 10, 0)
	search.Parent = frame
	local order = ShopUi.button(frame, "")
	order.TextSize = ShopUi.text(14, 12)

	local list = scrolling(frame)
	local layout = grid(list)
	local paints = scrolling(frame)
	local paintLayout = grid(paints)
	local note = ShopUi.label(frame, "", 16)
	note.TextSize = ShopUi.text(16, 13)
	note.TextColor3 = colors.dim
	note.TextXAlignment = Enum.TextXAlignment.Center

	local function chip(): OutfitCatalog.Chip
		return OutfitCatalog.CHIPS[group][chipOf[group] or 1]
	end
	local function isSkin(): boolean
		return chip().name == OutfitCatalog.SKIN
	end

	local function sort(): number
		local start = MarketItem.startSort(search.Text)
		for at, one in OutfitCatalog.SORTS do
			if not sortAt and one.name == start then
				return at
			end
		end
		return sortAt or 1
	end

	local function place()
		-- One kind needs no buttons to pick it.
		local top = PAD
		if #OutfitCatalog.CHIPS[group] > 1 then
			top = ShopUi.TABS_HEIGHT + pick(6, 4)
		end
		search.Position, search.Size = UDim2.fromOffset(PAD, top), UDim2.new(1, -SORT - 2 * PAD - GAP, 0, SEARCH)
		order.AnchorPoint = Vector2.new(1, 0)
		order.Position, order.Size = UDim2.new(1, -PAD, 0, top), UDim2.fromOffset(SORT, SEARCH)
		local from = top + SEARCH + GAP
		list.Position, list.Size = UDim2.fromOffset(PAD - 2, from), UDim2.new(1, -PAD, 1, -from - pick(4, 2))
		paints.Position, paints.Size = UDim2.fromOffset(PAD - 2, top), UDim2.new(1, -PAD, 1, -top - pick(4, 2))
		note.Position, note.Size = UDim2.fromOffset(PAD, from + GAP), UDim2.new(1, -2 * PAD, 0, pick(60, 44))
	end
	local function fit()
		local width = TvScale.size(list).X
		local columns = math.clamp(GridFit.columns(width, LEAST, GAP), 2, MOST)
		ShopUi.fill(list, layout, columns, GAP, function()
			return ART + PLATE
		end)
		ShopUi.fill(paints, paintLayout, SWATCHES, GAP, function(wide)
			return math.min(wide, ART)
		end)
	end
	list:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)

	-- Marks what the pilot wears.
	local function mark()
		for _, card in cards do
			local isOn = Outfit.wears(worn, card.item.pieces)
			card.tag.Visible = isOn
			card.edge.Color = if isOn then colors.head else colors.line
			card.edge.Thickness = if isOn then 2 else 1
		end
		for _, swatch in swatches do
			local isOn = worn.skin == swatch.skin
			swatch.mark.Visible = isOn
			swatch.edge.Color = if isOn then colors.head else colors.line
			swatch.edge.Thickness = if isOn then 3 else 1
		end
	end

	local function addCard(item: MarketItem.Item)
		local button = Instance.new("TextButton")
		button.Text = ""
		button.BorderSizePixel = 0
		button.BackgroundColor3 = colors.steel
		button.ClipsDescendants = true
		button.LayoutOrder = #cards + 1
		ShopUi.corner(button, 2)
		local edge = ShopUi.stroke(button)
		HoverFlip.add(button, PLATE)
		local art = Instance.new("ImageLabel")
		art.Size = UDim2.new(1, 0, 0, ART)
		art.BackgroundColor3 = Color3.fromHex("#5a626c")
		art.BorderSizePixel = 0
		art.Image = OutfitWorn.picture(item.id, item.isBundle)
		art.ScaleType = Enum.ScaleType.Fit
		art.Parent = button
		local function line(content: string, size: number, phone: number, font: Font, y: number, tall: number)
			local label = ShopUi.label(button, content, size, font)
			label.TextSize = ShopUi.text(size, phone)
			label.TextWrapped = tall > LINE
			label.TextTruncate = Enum.TextTruncate.SplitWord
			label.TextYAlignment = if label.TextWrapped then Enum.TextYAlignment.Top else Enum.TextYAlignment.Center
			label.Position, label.Size = UDim2.fromOffset(5, ART + y), UDim2.new(1, -10, 0, tall)
		end
		line(item.name, 14, 11, fonts.body, pick(3, 1), NAME)
		local cost = item.price
		line(
			if not cost then "Not for sale" elseif cost == 0 then "Free" else `{BuyText.ROBUX} {UiText.number(cost)}`,
			15,
			12,
			fonts.number,
			PLATE - LINE - pick(3, 1),
			LINE
		)
		local tag = wearing(button)
		button.Activated:Connect(function()
			if Outfit.wears(worn, item.pieces) then
				calls.takeOff(item.pieces)
			else
				calls.put(item.pieces)
			end
		end)
		button.Parent = list
		table.insert(cards, { button = button, edge = edge, tag = tag, item = item })
	end

	local function addSwatch(skin: string?, at: number)
		local button = Instance.new("TextButton")
		button.Text = if skin then "" else "MY OWN"
		button.FontFace = fonts.title
		button.TextSize = ShopUi.text(14, 12)
		button.TextColor3 = colors.bone
		button.AutoButtonColor = false
		button.BorderSizePixel = 0
		button.BackgroundColor3 = if skin then Color3.fromHex(skin) else colors.plate
		button.LayoutOrder = at
		ShopUi.corner(button, 2)
		local edge = ShopUi.stroke(button)
		local tag = wearing(button)
		HoverFlip.watch(button, function(isOn: boolean)
			edge.Thickness = if isOn or worn.skin == skin then 3 else 1
		end)
		button.Activated:Connect(function()
			calls.paint(skin)
		end)
		button.Parent = paints
		table.insert(swatches, { edge = edge, mark = tag, skin = skin })
	end
	addSwatch(nil, 0)
	for at, skin in Outfit.SKINS do
		addSwatch(skin, at)
	end

	-- Gets the next cards, unless that is already going on or there are none left.
	local function load()
		local get = more
		if isLoading or isDone or not get then
			return
		end
		isLoading = true
		local this = round
		if #cards == 0 then
			note.Text = "Loading..."
		end
		task.spawn(function()
			local items, isLast = get()
			if this ~= round then
				return
			end
			if not items then
				if #cards == 0 then
					note.Text = "The Marketplace doesn't answer. Trying again..."
				end
				task.wait(TRY_AGAIN)
				if this == round then
					isLoading = false
					load()
				end
				return
			end
			isLoading, isDone = false, isLast
			for _, item in items do
				addCard(item)
			end
			note.Text = if #cards == 0 and isLast then "Nothing found" else ""
			mark()
			if #cards == 0 and not isLast then
				load()
			end
		end)
	end
	local function start()
		round += 1
		for _, card in cards do
			card.button:Destroy()
		end
		cards = {}
		isLoading, isDone, more, note.Text = false, true, nil, ""
		list.CanvasPosition = Vector2.zero
		local skins = isSkin()
		search.Visible, order.Visible, list.Visible, paints.Visible = not skins, not skins, not skins, skins
		order.Text = OutfitCatalog.SORTS[sort()].name
		if not skins then
			more, isDone = OutfitCatalog.search(chip(), search.Text, OutfitCatalog.SORTS[sort()]), false
			load()
		end
	end
	list:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		local left = list.AbsoluteCanvasSize.Y - list.CanvasPosition.Y - list.AbsoluteWindowSize.Y
		if left < AHEAD * list.AbsoluteWindowSize.Y then
			load()
		end
	end)

	local function pickChip(at: number)
		chipOf[group] = at
		for name, buttons in rows do
			local holder = frame:FindFirstChild(name)
			if holder and holder:IsA("Frame") then
				holder.Visible = name == group and #OutfitCatalog.CHIPS[group] > 1
			end
			for title, button in buttons do
				ShopUi.pickTab(button, name == group and title == chip().name)
			end
		end
		place()
		start()
	end
	for name, chips in OutfitCatalog.CHIPS do
		for at, one in chips do
			rows[name][one.name].Activated:Connect(function()
				pickChip(at)
			end)
		end
	end

	order.Activated:Connect(function()
		sortAt = PadPick.step(sort(), 1, #OutfitCatalog.SORTS)
		start()
	end)
	local typed = 0
	search:GetPropertyChangedSignal("Text"):Connect(function()
		if #search.Text > LONGEST then
			search.Text = string.sub(search.Text, 1, LONGEST)
			return
		end
		typed += 1
		local this = typed
		task.wait(TYPED)
		if this == typed then
			start()
		end
	end)

	return {
		frame = frame,
		open = function(name: Outfit.Group)
			group = name
			pickChip(chipOf[name] or 1)
		end,
		show = function(outfit: Outfit.Outfit)
			worn = outfit
			mark()
		end,
	}
end

return OutfitBrowse
