--!strict
-- An offer: the whole card is the buy button, with a big picture, a name and a price at its foot. Justin approved it on
-- 2026-12-21, after the shops of Brawl Stars, Blade Ball and Pet Simulator 99, and on 2026-12-24 the flat look of the
-- shop's cards, which it has now: a light behind the picture and a ribbon for a deal. A screen moves it with OfferMotion.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local BuyText = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("BuyText"))
local ScreenColors = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ScreenColors"))
local TextPx = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("TextPx"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local OfferCard = {}

export type Tint = "Steel" | "Blue" | "Gold" | "Teal" | "Red"
export type Offer = {
	button: TextButton,
	-- Holds the light, a glow and the picture, and cuts off what falls in from above. PartPreview fills the view.
	art: Frame,
	glow: UIScale,
	view: ViewportFrame,
	name: TextLabel,
	-- The strip with the price.
	foot: Frame,
	-- For the animations: the sizes of the strip, the sticker and the mark of the best offer, and a light that crosses
	-- the strip.
	footScale: UIScale,
	starScale: UIScale,
	ribbonScale: UIScale,
	shine: () -> (),
	paint: (tint: Tint) -> (),
	setPrice: (price: string, currency: BuyText.Currency) -> (),
	-- Words at the foot in place of a price: grey, such as "SOLD OUT", or white for something to do that is free.
	setWords: (words: string, isFree: boolean) -> (),
	-- A small line under the picture, such as "3 crates". With `onPlate`, it stands on a dark plate and may have several lines.
	setDetail: (text: string, onPlate: boolean?) -> (),
	-- The tag in the corner: a green ribbon for "SAVE" and "24%", and white for others, such as "ONLY" and "12". Only
	-- true numbers go on it.
	setSticker: (small: string?, big: string?) -> (),
	-- The one best offer on a screen: a green strip on top, and a brighter light.
	setBest: (isBest: boolean) -> (),
}

-- The color of the light and the edge.
local TINTS: { [Tint]: Color3 } = {
	Steel = Color3.fromHex("#9aa3ae"),
	Blue = Color3.fromHex("#4fb3ff"),
	Gold = Color3.fromHex("#ffc93c"),
	Teal = Color3.fromHex("#36e6cf"),
	Red = Color3.fromHex("#ff6a4d"),
}
-- The first word of a sticker that tells what a deal saves.
local SAVE = "SAVE"
local INK = Color3.fromHex(ScreenColors.list.ink)
local ON, OFF_TEXT = Color3.fromHex(ScreenColors.list.on), Color3.fromHex(ScreenColors.list.bone)
-- The darker lower edge of the strip with the price, which it drops onto when pressed.
local LIP, CORNER = 3, 2
-- How loud the picture is, as a card's tier: see `ShopUi.paintArt`. The best offer glows.
local TIER, BEST_TIER = 1, 2
-- The price at the foot takes this much of the card's height.
local FOOT = 0.235
-- How high one small line is, as a share of the card, and how see-through the plate behind it.
local DETAIL, DETAIL_FADE = 0.08, 0.38
-- How wide a letter is on average, as a share of the text size.
local LETTER = 0.52
-- How much of the card's width a name has beside a ribbon.
local BESIDE_RIBBON = 0.62
-- The smallest a single small line gets before it breaks, and how much larger two lines may be.
local SMALLEST, BROKEN = 12, 1.6
-- How high a small line is for its text.
local LINE = 1.25
local HOVER, HOVER_TIME = 1.03, 0.09
-- How far the best offer glows, in pixels, and how see-through that is.
local GLOW, GLOW_FADE = 14, 0.47
-- Where the picture belongs on the card.
local VIEW_TOP = 0.2
OfferCard.VIEW = UDim2.fromScale(0.5, VIEW_TOP)
-- The strip on the best offer, as a share of the card's height.
local BEST = 0.09
-- How see-through the rays are, and how many seconds one turn takes. They fade out before the edge of the card.
local RAYS_FADE, RAYS_TIME = 0.72, 24

local function box(parent: Instance, name: string): Frame
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.BorderSizePixel = 0
	frame.Parent = parent
	return frame
end

-- Sun rays that turn slowly around a point of `parent`, or stand still for players who asked for less movement.
function OfferCard.rays(parent: Instance, position: UDim2): ImageLabel
	local rays = Instance.new("ImageLabel")
	rays.Name = "Rays"
	rays.AnchorPoint = Vector2.new(0.5, 0.5)
	rays.Position = position
	rays.Size = UDim2.fromScale(1, 1)
	rays.SizeConstraint = Enum.SizeConstraint.RelativeXX
	rays.BackgroundTransparency = 1
	rays.Image = UiImages.icon("OfferRays") or ""
	rays.ImageTransparency = RAYS_FADE
	rays.Parent = parent
	if not GuiService.ReducedMotionEnabled then
		TweenService:Create(rays, TweenInfo.new(RAYS_TIME, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), {
			Rotation = 360,
		}):Play()
	end
	return rays
end

function OfferCard.create(parent: Instance, order: number): Offer
	local button = Instance.new("TextButton")
	button.BackgroundTransparency = 1
	button.Text = ""
	button.LayoutOrder = order
	local plate = box(button, "Offer")
	plate.AnchorPoint = Vector2.new(0.5, 0.5)
	plate.Position = UDim2.fromScale(0.5, 0.5)
	plate.Size = UDim2.fromScale(1, 1)
	plate.BackgroundTransparency = 1
	local grow = Instance.new("UIScale")
	grow.Parent = plate
	local face = box(plate, "Face")
	face.Size = UDim2.fromScale(1, 1)
	face.BackgroundColor3 = ShopUi.colors.steel
	BuyButton.corner(face, CORNER)
	local art = box(face, "Art")
	art.Size = UDim2.fromScale(1, 1 - FOOT)
	ShopUi.art(art)
	local glow = OfferMotion.glow(art, UDim2.fromScale(0.5, 0.55), Enum.SizeConstraint.RelativeXX)
	glow.Scale = 0

	local view = Instance.new("ViewportFrame")
	view.BackgroundTransparency = 1
	view.AnchorPoint = Vector2.new(0.5, 0)
	view.Position = OfferCard.VIEW
	view.Size = UDim2.new(1, -4, 1 - VIEW_TOP, 0)
	view.Ambient = Color3.fromHex("#c8d2dc")
	view.LightColor = Color3.new(1, 1, 1)
	view.Parent = art
	view.ZIndex = 3
	local name = ShopUi.label(face, "", 20, ShopUi.fonts.title)
	name.TextXAlignment = Enum.TextXAlignment.Center
	name.TextWrapped = false
	name.Position = UDim2.fromScale(0, 0.03)
	name.Size = UDim2.fromScale(1, 0.15)
	name.ZIndex = 3
	ShopUi.outline(name)

	local detail = ShopUi.label(face, "", 14)
	detail.TextXAlignment = Enum.TextXAlignment.Center
	detail.TextWrapped = false
	ShopUi.outline(detail)
	detail.AnchorPoint = Vector2.new(0.5, 1)
	detail.Position = UDim2.new(0.5, 0, 1 - FOOT, -4)
	detail.Size = UDim2.fromScale(1, DETAIL)
	detail.BackgroundColor3 = INK
	BuyButton.corner(detail, CORNER)
	detail.ZIndex = 4

	local foot = box(face, "Foot")
	foot.AnchorPoint = Vector2.new(0.5, 1)
	foot.Position = UDim2.fromScale(0.5, 1)
	foot.Size = UDim2.fromScale(1, FOOT)
	foot.BackgroundColor3 = BuyButton.LIP
	local top = box(foot, "Top")
	top.Size = UDim2.new(1, 0, 1, -LIP)
	top.BackgroundColor3 = BuyButton.GREEN
	-- The white plate that wipes over the price while the player is on the card.
	local flip = box(top, "Flip")
	flip.Size = UDim2.fromScale(1, 1)
	flip.BackgroundColor3 = ON
	local flipEdge = HoverFlip.edge(flip)
	local price = BuyButton.letters(top, 24)
	price.Size = UDim2.fromScale(1, 1)
	local shine = OfferMotion.shine(top, 0)

	-- As big as the card, so it grows from the card's corner.
	local corner = box(face, "Corner")
	corner.Size = UDim2.fromScale(1, 1)
	corner.BackgroundTransparency = 1
	corner.ZIndex = 5
	local sticker = ShopUi.tag(corner, 0)

	local ribbon = box(face, "Best")
	ribbon.Size = UDim2.fromScale(1, BEST)
	ribbon.BackgroundColor3 = BuyButton.GREEN
	ribbon.ZIndex = 4
	ribbon.Visible = false
	local best = BuyButton.letters(ribbon, 14)
	best.Size = UDim2.fromScale(1, 1)
	best.Text = "BEST"

	-- Every text grows with the card.
	local cost, currency: BuyText.Currency = "", "Robux"
	local words: string? = nil
	-- How many letters the longest small line has.
	local longest = 0
	local rows, isPlated = 1, false
	local function fit()
		local size = TvScale.size(button)
		name.TextSize = Ui.text(math.max(math.floor(math.min(size.X * 0.15, size.Y * 0.12)), 12))
		if sticker.Visible and sticker.Rotation ~= 0 then
			-- A ribbon across the corner covers the end of a long name.
			local fitting = size.X * BESIDE_RIBBON / math.max(TextPx.capitals(name.Text, 1), 1)
			name.TextSize = math.min(name.TextSize, Ui.text(math.max(fitting, 11), math.max(fitting, 11)))
		end
		price.TextSize = Ui.text(math.max(math.floor(math.min(size.Y * FOOT * 0.62, size.X * 0.2)), 14))
		if words then
			-- Long words, such as "NEXT SEASON", get smaller so they stay on the card.
			price.TextSize = math.min(price.TextSize, math.floor(size.X * 0.9 / (LETTER * #words)))
		end
		price.Text = words or BuyButton.price(cost, currency, price.TextSize)
		local letters = math.max(math.floor(math.min(size.X * 0.075, size.Y * 0.055)), 12)
		-- A long line gets a little smaller before it would leave the card.
		local fits = math.floor((size.X - 16) / (LETTER * math.max(longest, 1)))
		-- On a narrow card a single line breaks into two before it gets too small to read.
		local isBroken = rows == 1 and fits < SMALLEST
		if isBroken then
			fits = math.floor(fits * BROKEN)
		end
		detail.TextWrapped = isBroken
		detail.TextSize = Ui.text(math.max(math.min(letters, fits), 12))
		local lines = if isBroken then 2 else rows
		local high = math.max(size.Y * DETAIL, detail.TextSize * LINE)
		detail.Size = UDim2.new(1, if isPlated then -12 else 0, 0, math.ceil(high * lines))
		best.TextSize = math.max(math.floor(size.Y * BEST), Ui.text(11))
		local under = if ribbon.Visible then BEST else 0
		name.Position = UDim2.fromScale(0, under + 0.02)
		corner.Position = UDim2.fromScale(0, under)
	end
	button:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	name:GetPropertyChangedSignal("Text"):Connect(fit)

	local function drop(isDown: boolean)
		top.Position = UDim2.fromOffset(0, if isDown then LIP else 0)
	end
	local isOver, isOff = false, false
	local function hover(isOn: boolean)
		isOver = isOn
		TweenService:Create(grow, TweenInfo.new(HOVER_TIME), { Scale = if isOn then HOVER else 1 }):Play()
		HoverFlip.wipe(flipEdge, isOn and not isOff)
	end
	-- Paints the foot: in the green that sells, in white, or in grey with light letters.
	local function paintFoot(color: Color3, isGrey: boolean)
		top.BackgroundColor3 = color
		foot.BackgroundColor3 = if color == BuyButton.GREEN then BuyButton.LIP else color
		price.TextColor3 = if isGrey then OFF_TEXT else BuyButton.INK
		if isGrey ~= isOff then
			isOff = isGrey
			hover(isOver)
		end
		fit()
	end
	button.MouseButton1Down:Connect(function()
		drop(true)
	end)
	button.MouseButton1Up:Connect(function()
		drop(false)
	end)
	button.MouseLeave:Connect(function()
		drop(false)
	end)
	HoverFlip.watch(button, hover)
	button.Parent = parent
	local color, isTop = TINTS.Steel, false
	local function paint()
		local tier = if isTop then BEST_TIER else TIER
		ShopUi.paintArt(art, color, tier)
		ShopUi.glow(face, if isTop then color else nil, GLOW, false, GLOW_FADE)
	end
	paint()

	return {
		button = button,
		art = art,
		glow = glow,
		view = view,
		name = name,
		foot = foot,
		footScale = OfferMotion.scale(foot),
		starScale = OfferMotion.scale(corner),
		ribbonScale = OfferMotion.scale(ribbon),
		shine = shine,
		paint = function(tint: Tint)
			color = TINTS[tint]
			paint()
		end,
		setPrice = function(text: string, kind: BuyText.Currency)
			cost, currency, words = text, kind, nil
			paintFoot(BuyButton.GREEN, false)
		end,
		setWords = function(text: string, isFree: boolean)
			words = text
			paintFoot(if isFree then ON else BuyButton.GREY, not isFree)
		end,
		setDetail = function(text: string, onPlate: boolean?)
			detail.Text = text
			local lines = string.split(text, "\n")
			longest = 0
			for _, row in lines do
				longest = math.max(longest, #row)
			end
			rows, isPlated = #lines, onPlate == true
			fit()
			detail.BackgroundTransparency = if onPlate then DETAIL_FADE else 1
		end,
		setSticker = function(first: string?, second: string?)
			sticker.Visible = second ~= nil
			if second and first == SAVE then
				sticker.Text = `-{second}`
				ShopUi.dealTag(sticker)
			elseif second then
				sticker.Text = `{first or ""} {second}`
				ShopUi.countTag(sticker)
			end
			fit()
		end,
		setBest = function(isBest: boolean)
			if isBest ~= isTop then
				ribbon.Visible, isTop = isBest, isBest
				paint()
				fit()
			end
		end,
	}
end

return OfferCard
