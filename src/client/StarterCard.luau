--!strict
-- The starter pack in the shop's Extras tab: one wide offer that shows everything in it with its count. Built to the
-- frames in docs/screens/extras, after Brawl Stars' packs. Rays turn behind each item, and the card itself is plain:
-- Justin asked for that on 2026-12-22, and then for animations that attract more. When it opens, the items pop in one by
-- one, the parts as dark shapes that light up, as in Brawl Stars' starter pack, and the price comes last. After that a shine crosses the gun, the
-- other items hop, and the price beats. Only the gun moves all the time.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local OfferFit = require(Shared:WaitForChild("OfferFit"))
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
-- The row of items on the card, in shares of its height, and the gap between two items in shares of its width.
local TOP, TALL, GAP = 0.175, 0.57, 0.01
-- The gun is longer than the rest, so its box is this much wider.
local WIDE_SHARE = 1.5
local COLUMNS = 4
-- The rays in a box: their color, how see-through they are, and how large, in shares of the box's height. The gun's are
-- brighter and larger, on an orange box with a glow in its middle.
local RAYS_COLOR, RAYS_FADE, RAYS_SIZE = Color3.fromHex("#ffde6e"), 0.5, 1.7
local HERO_RAYS_COLOR, HERO_RAYS_FADE, HERO_RAYS_SIZE = Color3.fromHex("#ffffeb"), 0.15, 2.3
local HERO_COLOR = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromHex("#f09a1c")),
	ColorSequenceKeypoint.new(0.68, Color3.fromHex("#e88a12")),
	ColorSequenceKeypoint.new(1, INK),
})
local GLOW_COLOR, GLOW_FADE, GLOW_RINGS = Color3.fromHex("#fff0a8"), 0.72, 5
-- The gun swings this far to both sides of `SWING_MIDDLE`, in this many seconds for there and back.
local SWING_MIDDLE, SWING, SWING_TIME = math.rad(141), math.rad(28), 6
-- When the card opens: seconds until the first item lands, between two items, and until the price.
local FIRST, BETWEEN, PRICE_AT = 0.2, 0.18, 1
-- One wave every `WAVE` seconds, from the gun to the price. It starts this long after the card opened.
local WAVE, WAVE_AT = 4, 2.4
local HOP, BEAT = 0.09, 1.07
local POP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local LIGHT = TweenInfo.new(0.15, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, 0, false, 0.15)
local THERE_AND_BACK = TweenInfo.new(0.16, Enum.EasingStyle.Sine, Enum.EasingDirection.Out, 0, true)
local SHINE = TweenInfo.new(0.64, Enum.EasingStyle.Linear)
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

local function addScale(item: GuiObject): UIScale
	local scale = Instance.new("UIScale")
	scale.Parent = item
	return scale
end

local function layer(parent: Instance, zIndex: number): Frame
	local frame = Instance.new("Frame")
	frame.BorderSizePixel = 0
	frame.Size = UDim2.fromScale(1, 1)
	frame.ZIndex = zIndex
	frame.Parent = parent
	return frame
end

-- One item's box: rays, then its picture (`art`), then its count and name.
local function addBox(row: Frame, order: number, share: number, text: string): Item
	local isHero = order == 1
	local box = layer(row, 1)
	box.LayoutOrder = order
	box.Size = UDim2.fromScale(share, 1)
	box.ClipsDescendants = true
	BuyButton.corner(box, 8)
	if isHero then
		box.BackgroundColor3 = Color3.new(1, 1, 1)
		local fill = Instance.new("UIGradient")
		fill.Color = HERO_COLOR
		fill.Rotation = 90
		fill.Parent = box
		for ring = 1, GLOW_RINGS do
			local glow = layer(box, 1)
			glow.AnchorPoint = Vector2.new(0.5, 0.5)
			glow.Position = UDim2.fromScale(0.5, 0.4)
			glow.Size = UDim2.fromScale(ring / GLOW_RINGS, ring / GLOW_RINGS)
			glow.SizeConstraint = Enum.SizeConstraint.RelativeYY
			glow.BackgroundColor3 = GLOW_COLOR
			glow.BackgroundTransparency = GLOW_FADE
			Ui.corner(glow, 999)
		end
	else
		box.BackgroundColor3 = INK
		box.BackgroundTransparency = 0.5
	end
	local rays = OfferCard.rays(box, UDim2.fromScale(0.5, 0.4))
	local size = if isHero then HERO_RAYS_SIZE else RAYS_SIZE
	rays.ImageColor3 = if isHero then HERO_RAYS_COLOR else RAYS_COLOR
	rays.ImageTransparency = if isHero then HERO_RAYS_FADE else RAYS_FADE
	rays.Size = UDim2.fromScale(size, size)
	rays.SizeConstraint = Enum.SizeConstraint.RelativeYY
	rays.ZIndex = RAYS_LAYER
	local art = layer(box, ART_LAYER)
	art.AnchorPoint = Vector2.new(0.5, 0.4)
	art.Position = UDim2.fromScale(0.5, 0.4)
	art.BackgroundTransparency = 1
	local name = BuyButton.letters(box, 18, INK)
	name.AnchorPoint = Vector2.new(0.5, 1)
	name.Position = UDim2.fromScale(0.5, 0.97)
	name.Size = UDim2.fromScale(0.94, 0.2)
	name.Text = text
	name.TextScaled = true
	name.ZIndex = NAME_LAYER
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = 20
	limit.Parent = name
	return { box = box, art = art, scale = addScale(art), rays = addScale(rays) }
end

-- A band of light that crosses `parent` when it is called. The band is a gradient, so it stays inside the corners.
local function addShine(parent: Frame, radius: number): () -> ()
	local shine = layer(parent, 5)
	shine.BackgroundColor3 = Color3.new(1, 1, 1)
	BuyButton.corner(shine, radius)
	local band = Instance.new("UIGradient")
	band.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.4, 1),
		NumberSequenceKeypoint.new(0.5, 0.15),
		NumberSequenceKeypoint.new(0.6, 1),
		NumberSequenceKeypoint.new(1, 1),
	})
	band.Rotation = 15
	band.Offset = Vector2.new(-1, 0)
	band.Parent = shine
	return function()
		band.Offset = Vector2.new(-1, 0)
		TweenService:Create(band, SHINE, { Offset = Vector2.new(1, 0) }):Play()
	end
end

-- A small star of two crossed streaks. It shows for a moment when it is called.
local function addGlint(parent: Frame, glint: { x: number, y: number, size: number }): () -> ()
	local star = layer(parent, 5)
	star.AnchorPoint = Vector2.new(0.5, 0.5)
	star.Position = UDim2.fromScale(glint.x, glint.y)
	star.Size = UDim2.fromScale(glint.size, glint.size)
	star.SizeConstraint = Enum.SizeConstraint.RelativeYY
	star.BackgroundTransparency = 1
	local scale = addScale(star)
	scale.Scale = 0
	for _, turn in { 0, 90 } do
		local streak = layer(star, 5)
		streak.AnchorPoint = Vector2.new(0.5, 0.5)
		streak.Position = UDim2.fromScale(0.5, 0.5)
		streak.Size = UDim2.fromScale(1, 0.12)
		streak.Rotation = turn
		streak.BackgroundColor3 = Color3.new(1, 1, 1)
		local fade = Instance.new("UIGradient")
		fade.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.5, 0),
			NumberSequenceKeypoint.new(1, 1),
		})
		fade.Parent = streak
	end
	return function()
		TweenService:Create(scale, THERE_AND_BACK, { Scale = 1 }):Play()
	end
end

-- Makes an item land: it pops up, and a part starts as a black shape and then gets its colors.
local function land(item: Item)
	item.scale.Scale = 0
	item.rays.Scale = 0
	TweenService:Create(item.scale, POP, { Scale = 1 }):Play()
	TweenService:Create(item.rays, LIGHT, { Scale = 1 }):Play()
	for _, piece in item.art:GetDescendants() do
		if piece:IsA("ViewportFrame") then
			piece.ImageColor3 = Color3.new()
			TweenService:Create(piece, LIGHT, { ImageColor3 = Color3.new(1, 1, 1) }):Play()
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
	Ui.stroke(sheet, Color3.new(1, 1, 1), 2)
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

local function addScrap(art: Frame)
	local coin = Instance.new("Frame")
	coin.AnchorPoint = Vector2.new(0.5, 0.5)
	coin.Position = UDim2.fromScale(0.5, 0.4)
	coin.Size = UDim2.fromScale(0.45, 0.45)
	coin.SizeConstraint = Enum.SizeConstraint.RelativeYY
	coin.BackgroundColor3 = Ui.colors.scrap
	Ui.corner(coin, 999)
	Ui.stroke(coin, INK, 3)
	coin.ZIndex = ART_LAYER
	coin.Parent = art
	local hole = Instance.new("Frame")
	hole.AnchorPoint = Vector2.new(0.5, 0.5)
	hole.Position = UDim2.fromScale(0.5, 0.5)
	hole.Size = UDim2.fromScale(0.36, 0.36)
	hole.BackgroundColor3 = Color3.fromHex("#b8860b")
	Ui.corner(hole, 999)
	Ui.stroke(hole, INK, 2)
	hole.ZIndex = ART_LAYER
	hole.Parent = coin
end

-- Runs the card's animations while the shop shows it. `row` ends them when it is destroyed.
local function animate(row: Frame, card: OfferCard.Offer, items: { Item }, gun: ViewportFrame, isShown: () -> boolean)
	local foot = addScale(card.foot)
	local shineGun, shineFoot = addShine(items[1].box, 8), addShine(card.foot, 10)
	local glints = {}
	for _, glint in GLINTS do
		table.insert(glints, addGlint(items[1].box, glint))
	end
	-- Each step runs once, this many seconds after the card opened or a wave began.
	type Step = { at: number, run: () -> () }
	local opening: { Step } = {}
	local wave: { Step } = { { at = 0, run = shineGun } }
	for order, item in items do
		table.insert(opening, {
			at = FIRST + (order - 1) * BETWEEN,
			run = function()
				land(item)
			end,
		})
		if order > 1 then
			table.insert(wave, {
				at = (order - 1) * BETWEEN,
				run = function()
					TweenService:Create(item.art, THERE_AND_BACK, { Position = UDim2.fromScale(0.5, 0.4 - HOP) }):Play()
				end,
			})
		end
	end
	table.insert(opening, {
		at = PRICE_AT,
		run = function()
			TweenService:Create(foot, POP, { Scale = 1 }):Play()
		end,
	})
	table.insert(wave, {
		at = #items * BETWEEN,
		run = function()
			shineFoot()
			TweenService:Create(foot, THERE_AND_BACK, { Scale = BEAT }):Play()
		end,
	})
	for order, glint in glints do
		table.insert(wave, { at = (order - 0.5) * WAVE / #glints, run = glint })
	end

	local time = 0
	local wasShown = false
	local function runSteps(steps: { Step }, from: number, to: number)
		for _, step in steps do
			if step.at >= from and step.at < to then
				step.run()
			end
		end
	end
	local connection = RunService.PreRender:Connect(function(step)
		local shows = isShown() and row.Visible
		if shows and not wasShown then
			time = 0
			foot.Scale = 0
			for _, item in items do
				item.scale.Scale, item.rays.Scale = 0, 0
			end
		end
		wasShown = shows
		if not shows then
			return
		end
		local before = time
		time += step
		PartPreview.aim(gun, SWING_MIDDLE + SWING * math.sin(time / SWING_TIME * math.pi * 2))
		runSteps(opening, before, time)
		if time >= WAVE_AT then
			local from = math.max(before - WAVE_AT, 0) % WAVE
			runSteps(wave, from, from + step)
			-- The next wave can begin within this frame.
			runSteps(wave, 0, from + step - WAVE)
		end
	end)
	row.Destroying:Once(function()
		connection:Disconnect()
	end)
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
	local shown: { Item } = {}
	local function add(at: number, wide: number, text: string): Frame
		local item = addBox(items, at, wide, text)
		table.insert(shown, item)
		return item.art
	end
	local gun: ViewportFrame? = nil
	for at, gives in Purchases.STARTER_PARTS do
		local wide = if at == 1 then share * WIDE_SHARE else share
		local text = `{gives.count}x {string.upper(Parts.list[gives.id].name)}`
		local view = addPart(add(at, wide, text), gives.id, at == 1)
		gun = gun or view
	end
	for _, pack in Paint.packs do
		if `Palette{pack.id}` == Purchases.STARTER_PALETTE then
			addPalette(add(boxes - 1, share, `{#pack.colors} {string.upper(pack.name)} COLORS`), pack)
		end
	end
	addScrap(add(boxes, share, `{UiText.number(Purchases.STARTER_SCRAP)} SCRAP`))
	if gun then
		PartPreview.aim(gun, SWING_MIDDLE)
	end

	local function fit()
		local width, height = OfferFit.wide({ width = row.AbsoluteSize.X, height = panel.AbsoluteWindowSize.Y })
		card.button.Size = UDim2.fromOffset(width, height)
		row.Size = UDim2.new(1, 0, 0, height)
	end
	row:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	panel:GetPropertyChangedSignal("AbsoluteWindowSize"):Connect(fit)
	fit()
	if gun and not GuiService.ReducedMotionEnabled then
		animate(row, card, shown, gun, isShown)
	end
	return row, card
end

return StarterCard
