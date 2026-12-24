--!strict
-- The starter pack in the shop's Extras tab: one wide offer that shows everything in it with its count. Built to the
-- frames in docs/screens/extras, after Brawl Stars' packs. Rays turn behind each item, and the card itself is plain:
-- Justin asked for that on 2026-12-22, and then for animations that attract more. When it opens, the items pop in one by
-- one, the parts as dark shapes that light up, as in Brawl Stars' starter pack, and the price comes last. After that a shine crosses the gun, the
-- other items hop, and the price beats. Only the gun moves all the time.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MotionSteps = require(Shared:WaitForChild("MotionSteps"))
local OfferFit = require(Shared:WaitForChild("OfferFit"))
local Paint = require(Shared:WaitForChild("Paint"))
local Parts = require(Shared:WaitForChild("Parts"))
local Purchases = require(Shared:WaitForChild("Purchases"))
local UiText = require(Shared:WaitForChild("UiText"))
local OfferArt = require(script.Parent:WaitForChild("OfferArt"))
local OfferCard = require(script.Parent:WaitForChild("OfferCard"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local StarterCard = {}

-- The row of items on the card, in shares of its height, and the gap between two items in shares of its width.
local TOP, TALL, GAP = 0.175, 0.77, 0.01
-- The gun is longer than the rest, so its box is this much wider.
local WIDE_SHARE = 1.5
local COLUMNS = 4
-- How much of its grade's color the foot of the gun's box has.
local HERO_SHARE = 0.73
-- The rays in a box: how see-through they are, and how large, in shares of the box's height. The gun's are brighter and
-- larger.
local RAYS_FADE, RAYS_SIZE = 0.75, 1.7
local HERO_RAYS_FADE, HERO_RAYS_SIZE = 0.6, 2.3
-- The most an item's name is, in design pixels.
local NAME_TEXT = Ui.pick(15, 12)
-- On a card narrower than this, as on an upright phone, it is taller and an item's name takes two lines.
local NARROW, NARROW_TALL = 500, 280
-- Where an item's picture belongs in its box, and how far it hops, as a share of the box.
local ART, HOP = UDim2.fromScale(0.5, 0.4), 0.09
-- The shop's window draws by ZIndex alone, whatever a piece sits in, so every piece of a picture needs its own above the
-- rays.
local RAYS_LAYER, ART_LAYER, NAME_LAYER = 2, 3, 4
-- Where the gun glints, as shares of its box, and how large, as a share of the box's height.
local GLINTS = {
	{ x = 0.12, y = 0.24, size = 0.24 },
	{ x = 0.8, y = 0.16, size = 0.2 },
	{ x = 0.7, y = 0.62, size = 0.18 },
	{ x = 0.32, y = 0.64, size = 0.16 },
}

type Item = { box: Frame, art: Frame, scale: UIScale, rays: UIScale }

local function layer(parent: Instance, zIndex: number): Frame
	local frame = Instance.new("Frame")
	frame.BorderSizePixel = 0
	frame.Size = UDim2.fromScale(1, 1)
	frame.ZIndex = zIndex
	frame.Parent = parent
	return frame
end

-- One item's box: rays, then its picture (`art`), then its count and name.
local function addBox(row: Frame, order: number, share: number, text: string, color: Color3?): Item
	local isHero = order == 1
	local box = layer(row, 1)
	box.LayoutOrder = order
	box.Size = UDim2.fromScale(share, 1)
	box.ClipsDescendants = true
	Ui.corner(box, 2)
	Ui.stroke(box)
	-- The gun's box is colored like its card in the shop, so it stands out. The rest are dark.
	box.BackgroundColor3 = if isHero then Color3.new(1, 1, 1) else Ui.colors.steel
	box.BackgroundTransparency = if isHero then 0 else Ui.PANEL_FADE
	if isHero and color then
		local fill = Instance.new("UIGradient")
		fill.Color = ColorSequence.new(Ui.colors.raised, Ui.colors.steel:Lerp(color, HERO_SHARE))
		fill.Rotation = 90
		fill.Parent = box
	end
	local rays = OfferCard.rays(box, UDim2.fromScale(0.5, 0.4))
	local size = if isHero then HERO_RAYS_SIZE else RAYS_SIZE
	rays.ImageColor3 = color or Ui.colors.head
	rays.ImageTransparency = if isHero then HERO_RAYS_FADE else RAYS_FADE
	rays.Size = UDim2.fromScale(size, size)
	rays.SizeConstraint = Enum.SizeConstraint.RelativeYY
	rays.ZIndex = RAYS_LAYER
	local art = layer(box, ART_LAYER)
	art.AnchorPoint = Vector2.new(0.5, 0.4)
	art.Position = ART
	art.BackgroundTransparency = 1
	local name = Ui.label(box, text, NAME_TEXT, Ui.fonts.title)
	name.TextXAlignment = Enum.TextXAlignment.Center
	name.TextWrapped = false
	Ui.outline(name)
	name.AnchorPoint = Vector2.new(0.5, 1)
	name.Position = UDim2.fromScale(0.5, 0.97)
	name.Size = UDim2.fromScale(0.94, 0.2)
	name.TextScaled = true
	name.ZIndex = NAME_LAYER
	local limit = Instance.new("UITextSizeConstraint")
	TvScale.limit(limit, Ui.text(NAME_TEXT, NAME_TEXT))
	limit.Parent = name
	return { box = box, art = art, scale = OfferMotion.scale(art), rays = OfferMotion.scale(rays) }
end

-- Makes an item land: it pops up, and a part starts as a black shape and then gets its colors.
local function land(item: Item)
	OfferMotion.pop(item.scale)
	OfferMotion.burst(item.rays)
	for _, piece in item.art:GetDescendants() do
		if piece:IsA("ViewportFrame") then
			OfferMotion.light(piece)
		end
	end
end

-- `isHero` gives the gun a square window as wide as its box, so it fills the box while it swings.
local function addPart(art: Frame, id: string, isHero: boolean): ViewportFrame
	local view = Instance.new("ViewportFrame")
	view.BackgroundTransparency = 1
	view.AnchorPoint = Vector2.new(0.5, 0.5)
	view.Position = UDim2.fromScale(0.5, 0.4)
	view.Size = if isHero then UDim2.fromScale(1.1, 1.1) else UDim2.fromScale(0.94, 0.74)
	view.SizeConstraint = if isHero then Enum.SizeConstraint.RelativeXX else Enum.SizeConstraint.RelativeXY
	view.Ambient = Color3.fromHex("#c8d2dc")
	view.LightColor = Color3.new(1, 1, 1)
	view.ZIndex = ART_LAYER
	view.Parent = art
	PartPreview.part(view, id)
	return view
end

-- The palette's colors as a tilted sheet.
local function addPalette(art: Frame, pack: Paint.Pack)
	local sheet = Instance.new("Frame")
	sheet.AnchorPoint = Vector2.new(0.5, 0.5)
	sheet.Position = UDim2.fromScale(0.5, 0.4)
	sheet.Size = UDim2.fromScale(0.7, 0.5)
	sheet.Rotation = -3
	sheet.BorderSizePixel = 0
	Ui.stroke(sheet)
	sheet.ZIndex = ART_LAYER
	sheet.Parent = art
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
		swatch.ZIndex = ART_LAYER
		swatch.Parent = sheet
	end
end

-- Runs the card's animations while the shop shows it.
local function animate(
	row: Frame,
	panel: ScrollingFrame,
	card: OfferCard.Offer,
	items: { Item },
	gun: ViewportFrame,
	isShown: () -> boolean
)
	local opening: { MotionSteps.Step } = {}
	local wave: { MotionSteps.Step } = { { at = 0, run = OfferMotion.shine(items[1].box, 8) } }
	for order, item in items do
		table.insert(opening, {
			at = OfferMotion.FIRST + (order - 1) * OfferMotion.BETWEEN,
			run = function()
				land(item)
			end,
		})
		if order > 1 then
			table.insert(wave, {
				at = (order - 1) * OfferMotion.BETWEEN,
				run = function()
					OfferMotion.hop(item.art, ART, UDim2.fromScale(0, HOP))
				end,
			})
		end
	end
	table.insert(opening, {
		at = OfferMotion.PRICE_AT,
		run = function()
			OfferMotion.rise(card.footScale)
		end,
	})
	table.insert(wave, {
		at = #items * OfferMotion.BETWEEN,
		run = function()
			card.shine()
			OfferMotion.beat(card.footScale)
		end,
	})
	for order, glint in GLINTS do
		table.insert(wave, {
			at = (order - 0.5) * MotionSteps.WAVE / #GLINTS,
			run = OfferMotion.glint(items[1].box, glint.x, glint.y, glint.size),
		})
	end
	OfferMotion.play(row, { opening = opening, wave = wave }, {
		page = function()
			return if isShown() and row.Visible then "Starter" else nil
		end,
		isSeen = function()
			return OfferMotion.isIn(row, panel)
		end,
		ready = function()
			card.footScale.Scale = 0
			for _, item in items do
				item.scale.Scale, item.rays.Scale = 0, 0
			end
		end,
		move = function(time)
			PartPreview.aim(gun, OfferMotion.swing(time))
		end,
	})
end

-- Puts the card in a row of its own that is as wide as the panel. `row` is what to hide once the pack is bought.
-- `isShown` says if the shop shows the card's page now.
function StarterCard.create(panel: ScrollingFrame, order: number, isShown: () -> boolean): (Frame, OfferCard.Offer)
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.LayoutOrder = order
	row.Parent = panel
	local card = OfferCard.create(row, 1)
	card.paint("Gold")
	-- Four pictures take the place of the one an offer usually has.
	card.view.Visible = false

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
	local shown: { Item } = {}
	local function add(at: number, wide: number, text: string, color: Color3?): Frame
		local item = addBox(items, at, wide, text, color)
		table.insert(shown, item)
		return item.art
	end
	local gun: ViewportFrame? = nil
	for at, gives in Purchases.STARTER_PARTS do
		local wide = if at == 1 then share * WIDE_SHARE else share
		local text = `{gives.count}x {string.upper(Parts.list[gives.id].name)}`
		local color = if at == 1 then Ui.gradeColor(Parts.list[gives.id].grade) else nil
		local view = addPart(add(at, wide, text, color), gives.id, at == 1)
		gun = gun or view
	end
	for _, pack in Paint.packs do
		if `Palette{pack.id}` == Purchases.STARTER_PALETTE then
			addPalette(add(boxes - 1, share, `{#pack.colors} {string.upper(pack.name)} COLORS`), pack)
		end
	end
	local scrap = add(boxes, share, `{UiText.number(Purchases.STARTER_SCRAP)} SCRAP`)
	OfferArt.coin(scrap, UDim2.fromScale(0.5, 0.4), 0.45, Enum.SizeConstraint.RelativeYY, ART_LAYER)
	if gun then
		PartPreview.aim(gun, OfferMotion.swing(0))
	end

	local function fit()
		local visible = panel.AbsoluteWindowSize.Y / TvScale.now()
		local width, height = OfferFit.wide({ width = TvScale.size(row).X, height = visible })
		card.name.Text = if OfferFit.isLow(visible) then "STARTER PACK: ONCE FOR EACH PILOT" else "STARTER PACK"
		local isNarrow = width < NARROW
		if isNarrow then
			height = math.max(height, NARROW_TALL)
		end
		for _, item in shown do
			local label = item.box:FindFirstChildOfClass("TextLabel")
			if label then
				label.TextWrapped = isNarrow
				label.Size = UDim2.fromScale(0.94, if isNarrow then 0.3 else 0.2)
			end
		end
		card.button.Size = UDim2.fromOffset(width, height)
		row.Size = UDim2.new(1, 0, 0, height)
	end
	row:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	panel:GetPropertyChangedSignal("AbsoluteWindowSize"):Connect(fit)
	fit()
	if gun then
		animate(row, panel, card, shown, gun, isShown)
	end
	return row, card
end

return StarterCard
