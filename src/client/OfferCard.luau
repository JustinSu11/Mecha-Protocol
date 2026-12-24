--!strict
-- An offer: the whole card is the buy button, with a big picture, a name and a price at its foot. Justin approved it on
-- 2026-12-21, after the shops of Brawl Stars, Blade Ball and Pet Simulator 99. Slow sun rays turn behind
-- the picture. A screen moves the rest with OfferMotion.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local BuyText = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("BuyText"))
local ScreenColors = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ScreenColors"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local OfferCard = {}

export type Tint = "Steel" | "Blue" | "Gold" | "Teal" | "Red"
export type Offer = {
	button: TextButton,
	rays: ImageLabel,
	-- Holds the rays, a glow and the picture, and cuts off what falls in from above. PartPreview fills the view.
	art: Frame,
	glow: UIScale,
	view: ViewportFrame,
	name: TextLabel,
	-- The strip with the price.
	foot: Frame,
	-- For the animations: the sizes of the strip, the star and the ribbon, and a light that crosses the strip.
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
	-- The green star, such as "SAVE" and "24%". Nothing hides it. Only true numbers go on it.
	setSticker: (small: string?, big: string?) -> (),
	-- The one best offer on a screen: a green ribbon on top, and brighter rays.
	setBest: (isBest: boolean) -> (),
}

local TINTS: { [Tint]: { top: Color3, bottom: Color3, lip: Color3 } } = {
	Steel = { top = Color3.fromHex("#8d949e"), bottom = Color3.fromHex("#3d424a"), lip = Color3.fromHex("#1b1e22") },
	Blue = { top = Color3.fromHex("#35b4ff"), bottom = Color3.fromHex("#1256c9"), lip = Color3.fromHex("#0a2f78") },
	Gold = { top = Color3.fromHex("#ffd84a"), bottom = Color3.fromHex("#f07a10"), lip = Color3.fromHex("#8a3d02") },
	Teal = { top = Color3.fromHex("#36e6cf"), bottom = Color3.fromHex("#0b7c86"), lip = Color3.fromHex("#064148") },
	Red = { top = Color3.fromHex("#ff6a4d"), bottom = Color3.fromHex("#b3161f"), lip = Color3.fromHex("#5d0709") },
}
local INK = Color3.fromHex("#07090c")
local ON, OFF_TEXT = Color3.fromHex(ScreenColors.list.on), Color3.fromHex(ScreenColors.list.bone)
local FREE = ColorSequence.new(ON)
local STICKER = Color3.fromHex(ScreenColors.list.sell)
local LIP, CORNER, RIM = 8, 10, 3
-- The price at the foot takes this much of the card's height.
local FOOT = 0.235
-- How high one small line is, as a share of the card, and how see-through the plate behind it.
local DETAIL, DETAIL_FADE = 0.08, 0.38
-- How wide a letter is on average, as a share of the text size.
local LETTER = 0.52
-- The smallest a single small line gets before it breaks, and how much larger two lines may be.
local SMALLEST, BROKEN = 12, 1.6
-- How high a small line is for its text.
local LINE = 1.25
local HOVER, HOVER_TIME = 1.03, 0.09
-- Where the picture belongs on the card.
OfferCard.VIEW = UDim2.fromScale(0.5, 0.17)
-- The star is this wide, as a share of the card's width, and its middle is here, so the next card never covers it.
local STAR, STAR_AT = 0.36, 0.82
-- How see-through the rays are, and how many seconds one turn takes. They fade out before the edge of the card.
local RAYS_FADE, RAYS_TIME = 0.72, 24
local BEST_RAYS_FADE = 0.35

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
	local lip = box(plate, "Edge")
	lip.Position = UDim2.fromOffset(0, LIP)
	lip.Size = UDim2.new(1, 0, 1, -LIP)
	BuyButton.corner(lip, CORNER)
	Ui.stroke(lip, INK, RIM)
	local face = box(plate, "Face")
	face.Size = UDim2.new(1, 0, 1, -LIP)
	BuyButton.corner(face, CORNER)
	Ui.stroke(face, INK, RIM)
	local gradient = BuyButton.gloss(face, ColorSequence.new(Color3.new(1, 1, 1)))
	local art = box(face, "Art")
	art.Size = UDim2.fromScale(1, 1)
	art.BackgroundTransparency = 1
	art.ClipsDescendants = true
	local rays = OfferCard.rays(art, UDim2.fromScale(0.5, 0.45))
	local glow = OfferMotion.glow(art, UDim2.fromScale(0.5, 0.45), Enum.SizeConstraint.RelativeXX)
	glow.Scale = 0
	local line = box(face, "Line")
	line.Position = UDim2.fromOffset(2, 2)
	line.Size = UDim2.new(1, -4, 1, -4)
	line.BackgroundTransparency = 1
	BuyButton.corner(line, CORNER - 2)
	Ui.stroke(line, Color3.new(1, 1, 1), 2).Transparency = 0.62

	local view = Instance.new("ViewportFrame")
	view.BackgroundTransparency = 1
	view.AnchorPoint = Vector2.new(0.5, 0)
	view.Position = OfferCard.VIEW
	view.Size = UDim2.new(1, -4, 1 - FOOT - 0.17, 0)
	view.Ambient = Color3.fromHex("#c8d2dc")
	view.LightColor = Color3.new(1, 1, 1)
	view.Parent = art
	local name = BuyButton.letters(face, 20, INK)
	name.FontFace = Font.new(Font.fromEnum(Enum.Font.Oswald).Family, Enum.FontWeight.Bold)
	name.Position = UDim2.fromScale(0, 0.04)
	name.Size = UDim2.fromScale(1, 0.15)

	local detail = BuyButton.letters(face, 14, INK)
	detail.AnchorPoint = Vector2.new(0.5, 1)
	detail.Position = UDim2.new(0.5, 0, 1 - FOOT, -4)
	detail.Size = UDim2.fromScale(1, DETAIL)
	detail.BackgroundColor3 = INK
	BuyButton.corner(detail, 6)
	detail.ZIndex = 2
	local outline = detail:FindFirstChildOfClass("UIStroke")

	local foot = box(face, "Foot")
	foot.AnchorPoint = Vector2.new(0.5, 1)
	foot.Position = UDim2.fromScale(0.5, 1)
	foot.Size = UDim2.fromScale(1, FOOT)
	local footGloss = BuyButton.gloss(foot, BuyButton.GLOSS)
	BuyButton.corner(foot, CORNER)
	Ui.stroke(foot, BuyButton.RIM, 2)
	-- The white plate that wipes over the price while the player is on the card.
	local flip = box(foot, "Flip")
	flip.Size = UDim2.fromScale(1, 1)
	flip.BackgroundColor3 = ON
	BuyButton.corner(flip, CORNER)
	local flipEdge = HoverFlip.edge(flip)
	local price = BuyButton.letters(foot, 24)
	price.Size = UDim2.fromScale(1, 1)
	local shine = OfferMotion.shine(foot, CORNER)

	-- Three squares turned against each other make a star with twelve points.
	local star = box(plate, "Star")
	star.AnchorPoint = Vector2.new(0.5, 0.5)
	star.Position = UDim2.fromScale(STAR_AT, 0.33)
	star.Size = UDim2.fromScale(STAR, STAR)
	star.SizeConstraint = Enum.SizeConstraint.RelativeXX
	star.BackgroundTransparency = 1
	star.Visible = false
	for _, layer in { { share = 0.82, color = BuyButton.RIM }, { share = 0.72, color = STICKER } } do
		for turn = 0, 60, 30 do
			local square = box(star, "Point")
			square.AnchorPoint = Vector2.new(0.5, 0.5)
			square.Position = UDim2.fromScale(0.5, 0.5)
			square.Size = UDim2.fromScale(layer.share, layer.share)
			square.Rotation = turn + 9
			square.BackgroundColor3 = layer.color
		end
	end
	local said = BuyButton.letters(star, 14)
	said.Size = UDim2.fromScale(1, 1)
	said.Rotation = 9

	local ribbon = box(plate, "Ribbon")
	-- It sits on the card's upper edge, so it never covers the name, not even on the small cards of a phone.
	ribbon.AnchorPoint = Vector2.new(0.5, 1)
	ribbon.Position = UDim2.new(0.5, 0, 0, RIM)
	ribbon.Size = UDim2.new(1, 12, 0.1, 0)
	BuyButton.gloss(ribbon, BuyButton.GLOSS)
	BuyButton.corner(ribbon, 4)
	Ui.stroke(ribbon, BuyButton.RIM, 2)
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
	local small, big: string? = nil, nil
	local function fit()
		local size = TvScale.size(button)
		name.TextSize = Ui.text(math.max(math.floor(math.min(size.X * 0.15, size.Y * 0.12)), 12))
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
		best.TextSize = Ui.text(math.max(math.floor(size.Y * 0.06), 12))
		local wide = size.X * STAR
		said.Text = `<font size="{math.max(math.floor(wide * 0.18), 9)}">{small or ""}</font>\n`
			.. `<font size="{math.max(math.floor(wide * 0.28), 12)}">{big or ""}</font>`
	end
	button:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	name:GetPropertyChangedSignal("Text"):Connect(fit)

	local function drop(isDown: boolean)
		face.Position = UDim2.fromOffset(0, if isDown then LIP else 0)
	end
	local isOver, isOff = false, false
	local function hover(isOn: boolean)
		isOver = isOn
		TweenService:Create(grow, TweenInfo.new(HOVER_TIME), { Scale = if isOn then HOVER else 1 }):Play()
		HoverFlip.wipe(flipEdge, isOn and not isOff)
	end
	-- Paints the foot: with a gloss and dark letters, or in grey with light ones.
	local function paintFoot(gloss: ColorSequence, isGrey: boolean)
		footGloss.Color = gloss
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

	return {
		button = button,
		rays = rays,
		art = art,
		glow = glow,
		view = view,
		name = name,
		foot = foot,
		footScale = OfferMotion.scale(foot),
		starScale = OfferMotion.scale(star),
		ribbonScale = OfferMotion.scale(ribbon),
		shine = shine,
		paint = function(tint: Tint)
			local colors = TINTS[tint]
			gradient.Color = ColorSequence.new(colors.top, colors.bottom)
			lip.BackgroundColor3 = colors.lip
		end,
		setPrice = function(text: string, kind: BuyText.Currency)
			cost, currency, words = text, kind, nil
			paintFoot(BuyButton.GLOSS, false)
		end,
		setWords = function(text: string, isFree: boolean)
			words = text
			paintFoot(if isFree then FREE else BuyButton.GREY, not isFree)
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
			-- An outline makes such small letters run together, and the plate is dark enough without one.
			if outline then
				outline.Enabled = not onPlate
			end
		end,
		setSticker = function(first: string?, second: string?)
			small, big = first, second
			star.Visible = second ~= nil
			fit()
		end,
		setBest = function(isBest: boolean)
			ribbon.Visible = isBest
			rays.ImageTransparency = if isBest then BEST_RAYS_FADE else RAYS_FADE
		end,
	}
end

return OfferCard
