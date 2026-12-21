--!strict
-- The green buy button Justin approved on 2026-12-21: a thick glossy plate with the price as its biggest text, which
-- drops onto its lower edge when pressed. It covers a plain button, so a screen still only sets the button's Text.
-- The design slants it. Roblox can't slant a plate without an image, so it is straight until one is uploaded.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuyText = require(Shared:WaitForChild("BuyText"))
local UiText = require(Shared:WaitForChild("UiText"))
local Ui = require(script.Parent:WaitForChild("Ui"))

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
local SHORT = Color3.fromHex("#ff7a7d")
local FONT = Font.new(Font.fromEnum(Enum.Font.TitilliumWeb).Family, Enum.FontWeight.Heavy)
-- How far it drops when pressed, and the roundness of its corners, in pixels.
local LIP, CORNER = 6, 7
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

type Plate = {
	frame: Frame,
	lip: Frame,
	face: Frame,
	rim: UIStroke,
	gradient: UIGradient,
	words: TextLabel,
	price: TextLabel,
	show: (mode: Mode) -> (),
}
local plates: { [TextButton]: Plate } = {}

local function make(button: TextButton): Plate
	local frame = Instance.new("Frame")
	frame.Name = "BuyPlate"
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundTransparency = 1
	local grow = Instance.new("UIScale")
	grow.Parent = frame
	local lip = Instance.new("Frame")
	lip.Position = UDim2.fromOffset(0, LIP)
	lip.Size = UDim2.new(1, 0, 1, -LIP)
	lip.BorderSizePixel = 0
	BuyButton.corner(lip, CORNER)
	lip.Parent = frame
	local face = Instance.new("Frame")
	face.Size = UDim2.new(1, 0, 1, -LIP)
	face.BorderSizePixel = 0
	BuyButton.corner(face, CORNER)
	local gradient = BuyButton.gloss(face, BuyButton.GLOSS)
	local rim = Ui.stroke(face, BuyButton.RIM, 2)
	face.Parent = frame
	local line = Instance.new("Frame")
	line.Position = UDim2.fromOffset(2, 2)
	line.Size = UDim2.new(1, -4, 1, -4)
	line.BackgroundTransparency = 1
	BuyButton.corner(line, CORNER - 2)
	Ui.stroke(line, Color3.new(1, 1, 1), 1).Transparency = 0.45
	line.Parent = face
	local words = BuyButton.letters(face, 16, BuyButton.RIM)
	words.TextTruncate = Enum.TextTruncate.AtEnd
	local price = BuyButton.letters(face, 24, BuyButton.RIM)

	local current: Mode = "Can"
	local function write()
		local offer = BuyText.read(button.Text)
		local isTall = button.AbsoluteSize.Y >= TWO_LINES and offer ~= nil
		local small, big = math.round(button.TextSize * WORDS), math.round(button.TextSize * PRICE)
		words.Visible = isTall
		words.Size, words.Position = UDim2.new(1, -12, 0.4, 0), UDim2.fromOffset(6, 3)
		words.TextSize = small
		price.Size = if isTall then UDim2.new(1, -8, 0.6, -2) else UDim2.new(1, -8, 1, 0)
		price.Position = if isTall then UDim2.new(0, 4, 0.4, 0) else UDim2.fromOffset(4, 0)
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
		lip = lip,
		face = face,
		rim = rim,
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
	plate.rim.Color = if can then BuyButton.RIM else GREY_RIM
	plate.lip.BackgroundColor3 = if can then LIP_COLOR else GREY_LIP
	plate.show(mode)
	dress(button, true)
end

return BuyButton
