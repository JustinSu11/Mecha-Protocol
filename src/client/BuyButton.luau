--!strict
-- The green buy button from the page Justin picked on 2026-12-24: flat, in the one green that sells, with a darker lower
-- edge that it drops onto when pressed. It flips to white like every other button, but keeps that green edge. On a tall
-- button the price gets a line of its own. It covers a plain button, so a screen still only sets the button's Text.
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
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local BuyButton = {}

export type Mode = "Can" | "Short"

local SELL, SELL_INK = Color3.fromHex(ScreenColors.list.sell), Color3.fromHex(ScreenColors.list.sellInk)
local WHITE, OFF = Color3.new(1, 1, 1), Color3.fromHex(ScreenColors.looks.Off.color)
-- What something for sale and something that can't be bought right now are painted in.
BuyButton.GREEN, BuyButton.GREY = SELL, OFF
-- The dark letters on the green, and the darker lower edge.
BuyButton.INK = SELL_INK
BuyButton.LIP = Color3.fromHex(ScreenColors.looks.Hot.lip)
local GREY_LIP = Color3.fromHex(ScreenColors.list.steel)
local SHORT = Color3.fromHex(ScreenColors.list.short)
local FONT = Font.new(Font.fromEnum(Enum.Font.Oswald).Family, Enum.FontWeight.SemiBold)
-- How thick the lower edge is, which is also how far the button drops, and how round its corners are, in pixels.
local LIP, CORNER = 5, 4
-- How much it grows under the pointer, and how long that takes in seconds.
local GROW, GROW_TIME = 1.03, 0.09
-- From this height, the price gets a line of its own under the words. A lower button splits too, down to the least a
-- finger gets, when both don't fit beside each other.
local TWO_LINES, LEAST_TWO_LINES = 56, 44
-- The size of the words and the price on two lines, as shares of the button's text size.
local WORDS, PRICE = 0.72, 1
-- Words beside a price are never smaller than letters of 12, and the price stays this much bigger than them.
local LEAST_WORDS, OVER_WORDS = TextPx.size(12, false), 3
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

-- About how wide the words and the price are beside each other.
local function oneLine(offer: BuyText.Offer, words: number, price: number): number
	local currency = if offer.currency == "Robux"
		then price / TextPx.LINE
		else TextPx.capitals("SCRAP", 0.75 * price / TextPx.LINE)
	return TextPx.capitals(offer.words, words / TextPx.LINE)
		+ TextPx.number(offer.price, price / TextPx.LINE)
		+ currency
		+ price / 2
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

-- One flat layer as big as its parent, `under` pixels shorter.
local function layer(parent: Instance, name: string, under: number): Frame
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.Size = UDim2.new(1, 0, 1, -under)
	frame.BorderSizePixel = 0
	BuyButton.corner(frame, CORNER)
	frame.Parent = parent
	return frame
end

local function make(button: TextButton): Plate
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
	Ui.stroke(lip, Color3.fromHex(ScreenColors.list.stroke), 3)
	local face = layer(frame, "Face", LIP)
	-- The white plate that wipes over the green while the player is on the button.
	local white = layer(face, "White", 0)
	white.BackgroundColor3 = Color3.fromHex(ScreenColors.list.on)
	local flip = HoverFlip.edge(white)
	local words = BuyButton.letters(face, 16)
	words.TextTruncate = Enum.TextTruncate.AtEnd
	local price = BuyButton.letters(face, 24)
	local light = layer(face, "Light", 0)
	light.BackgroundColor3 = Color3.new(1, 1, 1)
	local shine = OfferMotion.band(light)

	local current: Mode = "Can"
	local function write()
		local offer = BuyText.read(button.Text)
		local small, big = math.round(button.TextSize * WORDS), math.round(button.TextSize * PRICE)
		local isTall = false
		if offer then
			local room = TvScale.size(button)
			local hasWords = offer.words ~= ""
			if hasWords then
				small = math.max(small, LEAST_WORDS)
				big = math.max(big, small + OVER_WORDS)
			end
			isTall = room.Y >= TWO_LINES
				or (hasWords and room.Y >= LEAST_TWO_LINES and oneLine(offer, small, big) > room.X - SIDES)
		end
		words.Visible = isTall
		-- Two lines close together in the middle of the button.
		words.Size, words.Position = UDim2.new(1, -16, 0, small), UDim2.new(0, 8, 0.5, -(small + big) // 2 + 1)
		words.TextSize = small
		price.Size = UDim2.new(1, -16, if isTall then 0 else 1, if isTall then big else 0)
		price.Position = if isTall then UDim2.new(0, 8, 0.5, (small - big) // 2 - 1) else UDim2.fromOffset(8, 0)
		price.TextSize = if offer then big else button.TextSize
		words.TextColor3 = WHITE
		price.TextColor3 = if current == "Short" then SHORT else WHITE
		if not offer then
			price.Text = UiText.escape(button.Text)
			return
		end
		local said = UiText.escape(offer.words)
		local cost = BuyButton.price(offer.price, offer.currency, price.TextSize)
		words.Text = said
		price.Text = if isTall or said == "" then cost else `<font size="{small}">{said}</font>  {cost}`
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
	frame.Parent = button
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
