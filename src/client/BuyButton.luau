--!strict
-- The green buy button Justin approved on 2026-12-21: a thick glossy plate with the price as its biggest text, which
-- drops onto its lower edge when pressed. It covers a plain button, so a screen still only sets the button's Text.
-- Roblox can't slant a frame, so the plate is a white image that Danny's agent made, tinted for each layer.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuyText = require(Shared:WaitForChild("BuyText"))
local UiText = require(Shared:WaitForChild("UiText"))
local OfferMotion = require(script.Parent:WaitForChild("OfferMotion"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local BuyButton = {}

export type Mode = "Can" | "Short"

-- The gloss: light green above a hard line in the middle, darker below it.
BuyButton.GLOSS = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromHex("#d6ff7a")),
	ColorSequenceKeypoint.new(0.46, Color3.fromHex("#9bf03f")),
	ColorSequenceKeypoint.new(0.5, Color3.fromHex("#5fd62c")),
	ColorSequenceKeypoint.new(1, Color3.fromHex("#34b52a")),
})
local GREY = ColorSequence.new(Color3.fromHex("#5a6c80"), Color3.fromHex("#46586c"))
-- The rim and the outline of the letters, and the lower edge.
BuyButton.RIM = Color3.fromHex("#072a0c")
local LIP_COLOR = Color3.fromHex("#0a5216")
local GREY_RIM, GREY_LIP = Color3.fromHex("#17212d"), Color3.fromHex("#263444")
-- The thin light line inside the rim.
local LINE, GREY_LINE = Color3.fromHex("#c4f59a"), Color3.fromHex("#8394a6")
-- The image of the plate: how tall it is, and its middle, which stretches. Its slanted ends keep their shape.
local IMAGE_TALL, IMAGE_MIDDLE = 128, Rect.new(16, 0, 240, 128)
local SHORT = Color3.fromHex("#ff7a7d")
local FONT = Font.new(Font.fromEnum(Enum.Font.TitilliumWeb).Family, Enum.FontWeight.Heavy)
-- How far it drops when pressed, and how thick the rim and the light line are, in pixels.
local LIP, RIM, LINE_THICK = 6, 2, 2
-- How much it grows under the pointer, and how long that takes in seconds.
local GROW, GROW_TIME = 1.05, 0.09
-- From this height, the price gets a line of its own under the words.
local TWO_LINES = 50
-- The size of the words and the price, as shares of the button's text size.
local WORDS, PRICE = 0.72, 1.15

function BuyButton.corner(item: GuiObject, radius: number)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, radius)
	corner.Parent = item
end

function BuyButton.gloss(item: GuiObject, colors: ColorSequence): UIGradient
	item.BackgroundColor3 = Color3.new(1, 1, 1)
	local gradient = Instance.new("UIGradient")
	gradient.Rotation = 90
	gradient.Color = colors
	gradient.Parent = item
	return gradient
end

-- White letters with a thick dark edge.
function BuyButton.letters(parent: Instance, size: number, edge: Color3): TextLabel
	local label = Ui.label(parent, "", size, FONT)
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.TextYAlignment = Enum.TextYAlignment.Center
	label.TextWrapped = false
	label.RichText = true
	local stroke = Instance.new("UIStroke")
	stroke.Color = edge
	stroke.Thickness = 2
	stroke.LineJoinMode = Enum.LineJoinMode.Round
	stroke.Parent = label
	return label
end

-- A price with its currency, for a RichText label.
function BuyButton.price(price: string, currency: BuyText.Currency, size: number): string
	return if currency == "Robux"
		then `{BuyText.ROBUX} {price}`
		else `{price} <font size="{math.round(size * 0.6)}">SCRAP</font>`
end

-- Where the plate belongs on its button, and how far to the right it starts when it slides in.
local HOME, AWAY = UDim2.fromScale(0.5, 0.5), UDim2.fromOffset(60, 0)

type Plate = {
	frame: Frame,
	-- Its size, and a light that crosses it.
	grow: UIScale,
	shine: () -> (),
	lip: ImageLabel,
	rims: { ImageLabel },
	line: ImageLabel,
	gradient: UIGradient,
	words: TextLabel,
	price: TextLabel,
	show: (mode: Mode) -> (),
}
local plates: { [TextButton]: Plate } = {}

-- One slanted layer that reaches `out` pixels past its parent on every side.
local function layer(parent: Instance, out: number): ImageLabel
	local image = Instance.new("ImageLabel")
	image.BackgroundTransparency = 1
	image.Image = UiImages.icon("BuyPlate") or ""
	image.ScaleType = Enum.ScaleType.Slice
	image.SliceCenter = IMAGE_MIDDLE
	image.Position = UDim2.fromOffset(-out, -out)
	image.Size = UDim2.new(1, 2 * out, 1, 2 * out)
	local function fit()
		image.SliceScale = math.max(TvScale.size(image).Y, 1) / IMAGE_TALL
	end
	image:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	image.Parent = parent
	fit()
	return image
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
	local base = Instance.new("Frame")
	base.Position = UDim2.fromOffset(0, LIP)
	base.Size = UDim2.new(1, 0, 1, -LIP)
	base.BackgroundTransparency = 1
	base.Parent = frame
	local baseRim, lip = layer(base, RIM), layer(base, 0)
	local face = Instance.new("Frame")
	face.Size = UDim2.new(1, 0, 1, -LIP)
	face.BackgroundTransparency = 1
	face.Parent = frame
	local faceRim, line = layer(face, RIM), layer(face, 0)
	local gradient = Instance.new("UIGradient")
	gradient.Rotation = 90
	gradient.Color = BuyButton.GLOSS
	gradient.Parent = layer(face, -LINE_THICK)
	local words = BuyButton.letters(face, 16, BuyButton.RIM)
	words.TextTruncate = Enum.TextTruncate.AtEnd
	local price = BuyButton.letters(face, 24, BuyButton.RIM)
	local shine = OfferMotion.band(layer(face, 0))

	local current: Mode = "Can"
	local function write()
		local offer = BuyText.read(button.Text)
		local isTall = TvScale.size(button).Y >= TWO_LINES and offer ~= nil
		local small, big = math.round(button.TextSize * WORDS), math.round(button.TextSize * PRICE)
		words.Visible = isTall
		words.Size, words.Position = UDim2.new(1, -20, 0.4, 0), UDim2.fromOffset(10, 3)
		words.TextSize = small
		price.Size = if isTall then UDim2.new(1, -20, 0.6, -2) else UDim2.new(1, -20, 1, 0)
		price.Position = if isTall then UDim2.new(0, 10, 0.4, 0) else UDim2.fromOffset(10, 0)
		price.TextSize = if isTall then big else button.TextSize
		price.TextColor3 = if current == "Short" then SHORT else Color3.new(1, 1, 1)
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
	local function hover(isOver: boolean)
		local goal = if isOver and current == "Can" then GROW else 1
		TweenService:Create(grow, TweenInfo.new(GROW_TIME), { Scale = goal }):Play()
	end
	button.MouseButton1Down:Connect(function()
		press(true)
	end)
	button.MouseButton1Up:Connect(function()
		press(false)
	end)
	button.MouseEnter:Connect(function()
		hover(true)
	end)
	button.MouseLeave:Connect(function()
		press(false)
		hover(false)
	end)
	-- The same for a gamepad.
	button.SelectionGained:Connect(function()
		hover(true)
	end)
	button.SelectionLost:Connect(function()
		hover(false)
	end)
	frame.Parent = button
	return {
		frame = frame,
		grow = grow,
		shine = shine,
		lip = lip,
		rims = { baseRim, faceRim },
		line = line,
		gradient = gradient,
		words = words,
		price = price,
		show = function(mode: Mode)
			current = mode
			write()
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
	plate.gradient.Color = if can then BuyButton.GLOSS else GREY
	for _, rim in plate.rims do
		rim.ImageColor3 = if can then BuyButton.RIM else GREY_RIM
	end
	plate.line.ImageColor3 = if can then LINE else GREY_LINE
	plate.lip.ImageColor3 = if can then LIP_COLOR else GREY_LIP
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
