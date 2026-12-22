--!strict
-- The starter pack in the shop's Extras tab: one wide offer that shows everything in it with its count. Built to the
-- frames in docs/screens/extras, after Brawl Stars' packs. Rays turn behind each item, and the card itself is plain:
-- Justin asked for that on 2026-12-22.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Paint = require(Shared:WaitForChild("Paint"))
local Parts = require(Shared:WaitForChild("Parts"))
local Purchases = require(Shared:WaitForChild("Purchases"))
local UiText = require(Shared:WaitForChild("UiText"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local OfferCard = require(script.Parent:WaitForChild("OfferCard"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local StarterCard = {}

local INK = Color3.fromHex("#07090c")
-- How high the card is for its width, and the widest it gets, in pixels.
local HIGH, WIDEST = 0.42, 900
-- The row of items on the card, in shares of its height, and the gap between two items in shares of its width.
local TOP, TALL, GAP = 0.175, 0.57, 0.01
-- The gun is longer than the rest, so its box is this much wider.
local WIDE_SHARE = 1.5
local COLUMNS = 4
-- The rays in a box: their color, how see-through they are, and how large, in shares of the box's height.
local RAYS_COLOR, RAYS_FADE, RAYS_SIZE = Color3.fromHex("#fff0b4"), 0.5, 1.7

-- One item's dark box, with its picture above its count and name.
local function addBox(row: Frame, order: number, share: number, text: string): Frame
	local box = Instance.new("Frame")
	box.BackgroundColor3 = INK
	box.BackgroundTransparency = 0.7
	box.BorderSizePixel = 0
	box.LayoutOrder = order
	box.Size = UDim2.fromScale(share, 1)
	box.ClipsDescendants = true
	BuyButton.corner(box, 8)
	box.Parent = row
	local rays = OfferCard.rays(box, UDim2.fromScale(0.5, 0.4))
	rays.ImageColor3 = RAYS_COLOR
	rays.ImageTransparency = RAYS_FADE
	rays.Size = UDim2.fromScale(RAYS_SIZE, RAYS_SIZE)
	rays.SizeConstraint = Enum.SizeConstraint.RelativeYY
	local name = BuyButton.letters(box, 18, INK)
	name.AnchorPoint = Vector2.new(0.5, 1)
	name.Position = UDim2.fromScale(0.5, 0.97)
	name.Size = UDim2.fromScale(0.94, 0.2)
	name.Text = text
	name.TextScaled = true
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = 20
	limit.Parent = name
	return box
end

local function addPart(box: Frame, id: string)
	local view = Instance.new("ViewportFrame")
	view.BackgroundTransparency = 1
	view.Position = UDim2.fromScale(0.03, 0.03)
	view.Size = UDim2.fromScale(0.94, 0.74)
	view.Ambient = Color3.fromHex("#c8d2dc")
	view.LightColor = Color3.new(1, 1, 1)
	view.Parent = box
	PartPreview.part(view, id)
end

-- The palette's colors as a tilted sheet.
local function addPalette(box: Frame, pack: Paint.Pack)
	local sheet = Instance.new("Frame")
	sheet.AnchorPoint = Vector2.new(0.5, 0.5)
	sheet.Position = UDim2.fromScale(0.5, 0.4)
	sheet.Size = UDim2.fromScale(0.7, 0.5)
	sheet.Rotation = -3
	sheet.BorderSizePixel = 0
	Ui.stroke(sheet, Color3.new(1, 1, 1), 2)
	sheet.Parent = box
	local grid = Instance.new("UIGridLayout")
	grid.CellPadding = UDim2.new()
	grid.CellSize = UDim2.fromScale(1 / COLUMNS, 1 / math.ceil(#pack.colors / COLUMNS))
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = sheet
	for order, color in pack.colors do
		local swatch = Instance.new("Frame")
		swatch.BorderSizePixel = 0
		swatch.BackgroundColor3 = Color3.fromRGB(color.rgb[1], color.rgb[2], color.rgb[3])
		swatch.LayoutOrder = order
		swatch.Parent = sheet
	end
end

local function addScrap(box: Frame)
	local coin = Instance.new("Frame")
	coin.AnchorPoint = Vector2.new(0.5, 0.5)
	coin.Position = UDim2.fromScale(0.5, 0.4)
	coin.Size = UDim2.fromScale(0.45, 0.45)
	coin.SizeConstraint = Enum.SizeConstraint.RelativeYY
	coin.BackgroundColor3 = Ui.colors.scrap
	Ui.corner(coin, 999)
	Ui.stroke(coin, INK, 3)
	coin.Parent = box
	local hole = Instance.new("Frame")
	hole.AnchorPoint = Vector2.new(0.5, 0.5)
	hole.Position = UDim2.fromScale(0.5, 0.5)
	hole.Size = UDim2.fromScale(0.36, 0.36)
	hole.BackgroundColor3 = Color3.fromHex("#b8860b")
	Ui.corner(hole, 999)
	Ui.stroke(hole, INK, 2)
	hole.Parent = coin
end

-- Puts the card in a row of its own that is as wide as the panel. `row` is what to hide once the pack is bought.
function StarterCard.create(panel: Instance, order: number): (Frame, OfferCard.Offer)
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.LayoutOrder = order
	row.Parent = panel
	local card = OfferCard.create(row, 1)
	card.paint("Gold")
	card.name.Text = "STARTER PACK"
	-- Four pictures take the place of the one an offer usually has.
	card.view.Visible = false
	card.rays:Destroy()
	card.button.AnchorPoint = Vector2.new(0.5, 0)
	card.button.Position = UDim2.fromScale(0.5, 0)

	local items = Instance.new("Frame")
	items.BackgroundTransparency = 1
	items.Position = UDim2.fromScale(0.012, TOP)
	items.Size = UDim2.fromScale(0.976, TALL)
	items.Parent = card.view.Parent
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(GAP, 0)
	list.Parent = items
	local boxes = #Purchases.STARTER_PARTS + 2
	local share = (1 - GAP * (boxes - 1)) / (boxes - 1 + WIDE_SHARE)
	for at, gives in Purchases.STARTER_PARTS do
		local wide = if at == 1 then share * WIDE_SHARE else share
		addPart(addBox(items, at, wide, `{gives.count}x {string.upper(Parts.list[gives.id].name)}`), gives.id)
	end
	for _, pack in Paint.packs do
		if `Palette{pack.id}` == Purchases.STARTER_PALETTE then
			local text = `{#pack.colors} {string.upper(pack.name)} COLORS`
			addPalette(addBox(items, boxes - 1, share, text), pack)
		end
	end
	addScrap(addBox(items, boxes, share, `{UiText.number(Purchases.STARTER_SCRAP)} SCRAP`))

	local function fit()
		local width = math.floor(math.min(row.AbsoluteSize.X, WIDEST))
		local height = math.floor(width * HIGH)
		card.button.Size = UDim2.fromOffset(width, height)
		row.Size = UDim2.new(1, 0, 0, height)
	end
	row:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	return row, card
end

return StarterCard
