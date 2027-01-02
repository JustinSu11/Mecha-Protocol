--!strict
-- The green buy button from the page Justin picked on 2026-12-24: flat, in the one green that sells, with a darker lower
-- edge that it drops onto when pressed. It flips to white like every other button, but keeps that green edge. Every price
-- for sale is written the same way, here and on the cards: white digits with the nut or the Robux icon in front. It
-- covers a plain button, so a screen still only sets the button's Text.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuyText = require(Shared:WaitForChild("BuyText"))
local ScreenColors = require(Shared:WaitForChild("ScreenColors"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local UiText = require(Shared:WaitForChild("UiText"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local UiSparks = require(script.Parent:WaitForChild("UiSparks"))

local BuyButton = {}

export type Mode = "Can" | "Short"

local SELL, SELL_INK = Color3.fromHex(ScreenColors.list.sell), Color3.fromHex(ScreenColors.list.sellInk)
local WHITE, OFF = Color3.new(1, 1, 1), Color3.fromHex(ScreenColors.looks.Off.color)
-- What something for sale and something that can't be bought right now are painted in.
BuyButton.GREEN, BuyButton.GREY = SELL, OFF
-- The dark letters on the green, and the darker lower edge.
BuyButton.INK = SELL_INK
BuyButton.LIP = Color3.fromHex(ScreenColors.looks.Hot.lip)
local RIM = Color3.fromHex(ScreenColors.list.stroke)
local GREY_LIP = Color3.fromHex(ScreenColors.list.steel)
local SHORT = Color3.fromHex(ScreenColors.list.short)
local FONT = Font.new(Font.fromEnum(Enum.Font.Oswald).Family, Enum.FontWeight.SemiBold)
-- How thick the lower edge is, which is also how far the button drops, and how round its corners are, in pixels.
local LIP, CORNER = 5, 4
-- How much it grows under the pointer, and how long that takes in seconds.
local GROW, GROW_TIME = 1.03, 0.09
-- The price stands beside the words. Only where both don't fit, it gets a line of its own, from this height on.
local LEAST_TWO_LINES = 44
-- The size of the words beside or over a price, as a share of the price's.
local WORDS = 0.72
-- Words beside a price are never smaller than letters of 12, and the price stays this much bigger than them.
local LEAST_WORDS, OVER_WORDS = TextPx.size(12, false), 3
-- The nut in front of a price, as a share of its letters, and the gap between the words, the nut and the price.
local NUT, GAP = 1.14, 5
-- The room left and right of the text, together.
local SIDES = 16

function BuyButton.corner(item: GuiObject, radius: number)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, radius)
	corner.Parent = item
end

-- White letters with a black stroke, for the green and for words over a picture.
function BuyButton.letters(parent: Instance, size: number): TextLabel
	local label = Ui.label(parent, "", size, FONT)
	label.TextColor3 = WHITE
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.TextYAlignment = Enum.TextYAlignment.Center
	label.TextWrapped = false
	label.RichText = true
	return label
end

-- A price with its currency, for a RichText label.
function BuyButton.price(price: string, currency: BuyText.Currency, size: number): string
	return if currency == "Robux"
		then `{BuyText.ROBUX} {price}`
		else `{price} <font size="{math.round(size * 0.75)}">SCRAP</font>`
end

-- The gold nut that stands for Scrap, or nothing until it is uploaded.
function BuyButton.nut(parent: Instance, size: number): ImageLabel?
	local image = UiImages.icon("Scrap")
	if not image then
		return nil
	end
	local icon = Instance.new("ImageLabel")
	icon.Name = "Coin"
	icon.BackgroundTransparency = 1
	icon.AnchorPoint = Vector2.new(0, 0.5)
	icon.Size = UDim2.fromOffset(size, size)
	icon.Image = image
	icon.Parent = parent
	return icon
end

-- About how wide the words and the price are beside each other.
local function oneLine(offer: BuyText.Offer, words: number, price: number): number
	local letters = price / TextPx.LINE
	local icon = if offer.currency == "Scrap" then letters * NUT + GAP else letters * 1.3
	return TextPx.capitals(offer.words, words / TextPx.LINE) + GAP + icon + TextPx.number(offer.price, letters)
end

-- One flat layer as big as its parent, `under` pixels shorter.
local function layer(parent: Instance, name: string, under: number, order: number?): Frame
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.Size = UDim2.new(1, 0, 1, -under)
	frame.BorderSizePixel = 0
	frame.ZIndex = order or 1
	BuyButton.corner(frame, CORNER)
	frame.Parent = parent
	return frame
end

type Line = (offer: BuyText.Offer?, text: string, size: number, isShort: boolean, room: Vector2?) -> ()

-- The words and the price in the middle of `parent`. With `room`, a price that doesn't fit beside its words goes below
-- them. A price the player can't pay is red and has a lock, for who can't see the red.
local function line(parent: Instance, order: number): Line
	local over = BuyButton.letters(parent, 16)
	over.Name = "Words"
	over.TextTruncate = Enum.TextTruncate.AtEnd
	local row = Instance.new("Frame")
	row.Name = "Row"
	row.BackgroundTransparency = 1
	row.Parent = parent
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0, GAP)
	list.Parent = row
	local beside = BuyButton.letters(row, 16)
	beside.LayoutOrder = 1
	local nut = BuyButton.nut(row, 16)
	if nut then
		nut.LayoutOrder, nut.ZIndex = 2, order
	end
	local price = BuyButton.letters(row, 24)
	price.Name, price.LayoutOrder = "Price", 3
	-- The price starts right behind the nut, also while a label is still getting its width.
	price.TextXAlignment = Enum.TextXAlignment.Left
	for _, label in { beside, price } do
		label.Size = UDim2.fromScale(0, 1)
		label.AutomaticSize = Enum.AutomaticSize.X
	end
	over.ZIndex, row.ZIndex, beside.ZIndex, price.ZIndex = order, order, order, order
	return function(offer: BuyText.Offer?, text: string, size: number, isShort: boolean, room: Vector2?)
		local hasWords = offer ~= nil and offer.words ~= ""
		local small, big = math.round(size * WORDS), size
		if hasWords then
			small = math.max(small, LEAST_WORDS)
			big = math.max(big, small + OVER_WORDS)
		end
		local isTall = offer ~= nil
			and hasWords
			and room ~= nil
			and room.Y >= LEAST_TWO_LINES
			and oneLine(offer, small, big) > room.X - SIDES
		over.Visible, beside.Visible = isTall, hasWords and not isTall
		-- Two lines close together in the middle of the button.
		over.Size, over.Position = UDim2.new(1, -SIDES, 0, small), UDim2.new(0, SIDES / 2, 0.5, -(small + big) // 2 + 1)
		row.Size = if isTall then UDim2.new(1, 0, 0, big) else UDim2.fromScale(1, 1)
		row.Position = if isTall then UDim2.new(0, 0, 0.5, (small - big) // 2 - 1) else UDim2.new()
		over.TextSize, beside.TextSize, price.TextSize = small, small, big
		price.TextColor3 = if isShort then SHORT else WHITE
		local hasNut = nut ~= nil and offer ~= nil and offer.currency == "Scrap"
		if nut then
			local side = math.round(big / TextPx.LINE * NUT)
			nut.Visible, nut.Size = hasNut, UDim2.fromOffset(side, side)
		end
		local shown = UiText.escape(text)
		if offer then
			over.Text, beside.Text = UiText.escape(offer.words), UiText.escape(offer.words)
			shown = if hasNut then offer.price else BuyButton.price(offer.price, offer.currency, big)
		end
		price.Text = if isShort then `{shown} 🔒` else shown
	end
end

export type Tag = {
	frame: Frame,
	-- Writes the price in letters of `size`, on green, or on grey while the player can't pay.
	show: (offer: BuyText.Offer, size: number, isShort: boolean) -> (),
}

-- A buy button's look without the button, for a card that is pressed as a whole. `lip` is how thick its edge is.
function BuyButton.tag(parent: Instance, lip: number, order: number): Tag
	local edge = layer(parent, "BuyTag", 0, order)
	Ui.stroke(edge, RIM, 3)
	local face = layer(edge, "Face", lip, order)
	local write = line(face, order)
	return {
		frame = edge,
		show = function(offer: BuyText.Offer, size: number, isShort: boolean)
			face.BackgroundColor3 = if isShort then BuyButton.GREY else BuyButton.GREEN
			edge.BackgroundColor3 = if isShort then GREY_LIP else BuyButton.LIP
			write(offer, "", size, isShort)
		end,
	}
end

-- Where the plate belongs on its button, and how far to the right it starts when it slides in.
local HOME, AWAY = UDim2.fromScale(0.5, 0.5), UDim2.fromOffset(60, 0)

type Plate = {
	frame: Frame,
	-- Its size, and a light that crosses it.
	grow: UIScale,
	shine: () -> (),
	paint: (color: Color3, lip: Color3) -> (),
	show: (mode: Mode) -> (),
}
local plates: { [TextButton]: Plate } = {}

local function make(button: TextButton): Plate
	local behind = UiSparks.bed(button)
	local frame = Instance.new("Frame")
	frame.Name = "BuyPlate"
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = HOME
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundTransparency = 1
	local grow = Instance.new("UIScale")
	grow.Parent = frame
	-- The lower edge stays, and the face drops onto it.
	local lip = layer(frame, "Edge", 0)
	local rim = Ui.stroke(lip, RIM, 3)
	local face = layer(frame, "Face", LIP)
	face.ClipsDescendants = true
	-- The white plate that wipes over the green while the player is on the button.
	local white = layer(face, "White", 0, 0)
	white.BackgroundColor3 = Color3.fromHex(ScreenColors.list.on)
	local flip = HoverFlip.edge(white)
	local onFace = UiSparks.bed(face)
	local writeLine = line(face, 1)
	local light = layer(face, "Light", 0)
	light.BackgroundColor3 = Color3.new(1, 1, 1)
	local shine = OfferMotion.band(light)

	local current: Mode = "Can"
	local function write()
		writeLine(BuyText.read(button.Text), button.Text, button.TextSize, current == "Short", TvScale.size(button))
	end
	for _, name in { "Text", "TextSize", "AbsoluteSize" } do
		button:GetPropertyChangedSignal(name):Connect(write)
	end

	local function press(isDown: boolean)
		face.Position = UDim2.fromOffset(0, if isDown and current == "Can" then LIP else 0)
	end
	local isOver = false
	local function hover(isOn: boolean)
		isOver = isOn
		local isLit = isOn and current == "Can"
		TweenService:Create(grow, TweenInfo.new(GROW_TIME), { Scale = if isLit then GROW else 1 }):Play()
		HoverFlip.wipe(flip, isLit)
	end
	button.MouseButton1Down:Connect(function()
		press(true)
	end)
	button.MouseButton1Up:Connect(function()
		press(false)
	end)
	button.MouseLeave:Connect(function()
		press(false)
	end)
	HoverFlip.watch(button, hover)
	-- Sparks fly only where the press buys something: some green buttons have no price.
	button.Activated:Connect(function()
		if current == "Can" and frame.Visible and BuyText.read(button.Text) then
			UiSparks.press(behind, onFace, rim, RIM, TvScale.size(button))
		end
	end)
	frame.Parent = button
	-- Most screens draw by ZIndex alone. There the plate of a button that is above its card was behind the card's rays.
	local function lift()
		behind.ZIndex, frame.ZIndex = button.ZIndex, button.ZIndex
		for _, piece in frame:GetDescendants() do
			if piece:IsA("GuiObject") and piece ~= white then
				piece.ZIndex = button.ZIndex
			end
		end
	end
	lift()
	button:GetPropertyChangedSignal("ZIndex"):Connect(lift)
	return {
		frame = frame,
		grow = grow,
		shine = shine,
		paint = function(color: Color3, edge: Color3)
			face.BackgroundColor3, lip.BackgroundColor3 = color, edge
		end,
		show = function(mode: Mode)
			local isNew = mode ~= current
			current = mode
			write()
			if isNew then
				hover(isOver)
			end
		end,
	}
end

-- Shows the buy plate over the button, or the plain button again.
local function dress(button: TextButton, isOn: boolean)
	button.BackgroundTransparency = if isOn then 1 else 0
	button.TextTransparency = if isOn then 1 else 0
	for _, child in button:GetChildren() do
		if child:IsA("UIStroke") then
			child.Enabled = not isOn
		elseif child.Name == "Lip" and child:IsA("Frame") then
			child.Visible = not isOn
		end
	end
	local plate = plates[button]
	if plate then
		plate.frame.Visible = isOn
	end
end

-- Turns a button into a buy button, green or, while the player can't pay, grey with a red price. Without a mode it is a plain
-- button again.
function BuyButton.wear(button: TextButton, mode: Mode?)
	if not mode then
		if plates[button] then
			dress(button, false)
		end
		return
	end
	local plate = plates[button]
	if not plate then
		plate = make(button)
		plates[button] = plate
		button.Destroying:Connect(function()
			plates[button] = nil
		end)
	end
	local can = mode == "Can"
	plate.paint(if can then BuyButton.GREEN else BuyButton.GREY, if can then BuyButton.LIP else GREY_LIP)
	plate.show(mode)
	dress(button, true)
end

-- The animations of a buy button. They do nothing on a plain one, so they only ever point at something for sale.
function BuyButton.hide(button: TextButton)
	local plate = plates[button]
	if plate then
		plate.grow.Scale = 0
	end
end

function BuyButton.pop(button: TextButton)
	local plate = plates[button]
	if plate then
		OfferMotion.pop(plate.grow)
	end
end

function BuyButton.slide(button: TextButton)
	local plate = plates[button]
	if plate then
		plate.grow.Scale = 1
		OfferMotion.slide(plate.frame, HOME + AWAY, HOME)
	end
end

function BuyButton.beat(button: TextButton)
	local plate = plates[button]
	if plate then
		plate.shine()
		OfferMotion.beat(plate.grow)
	end
end

return BuyButton
