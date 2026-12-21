--!strict
-- The shop's own look, which follows the top Roblox games instead of the scrapyard: a blue backdrop, chunky rounded
-- buttons with thick dark outlines, one green buy button and loud rarity colors. See "The shop's look" in
-- docs/DESIGN.md. Since 2026-12-21 every screen has this look. It has the same pieces as Ui, so a screen moves over by
-- requiring this module in its place.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local Parts = require(Shared:WaitForChild("Parts"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local ShopUi = {}

-- Hot is the green buy button and is kept for spending. Main is the gold button for the main thing to do on a
-- screen that costs nothing, such as Save, Fuse or Claim (DESIGN.md, Look of the screens).
export type Look = "Plain" | "Hot" | "Main" | "Danger" | "Off" | "Picked"
export type Bar = Ui.Bar
export type Row = Ui.Row
export type Window = Ui.Window
export type Item = Ui.Item
export type Stat = Ui.Stat

-- The same names as Ui.colors, so a screen can move between the two looks.
ShopUi.colors = {
	-- Outlines, and the text on white and yellow.
	ink = Color3.fromHex("#0a1233"),
	-- The background of windows.
	steel = Color3.fromHex("#15265f"),
	-- Cards, rows and plain buttons.
	plate = Color3.fromHex("#2a428a"),
	line = Color3.fromHex("#0a1233"),
	-- Picked things and counts. Green is kept for buying only.
	rust = Color3.fromHex("#ffcf2e"),
	-- Tags.
	hazard = Color3.fromHex("#ffe02e"),
	bone = Color3.fromHex("#ffffff"),
	dim = Color3.fromHex("#b8c6f0"),
	good = Color3.fromHex("#4fe864"),
	bad = Color3.fromHex("#ff4a4a"),
	shield = Ui.colors.shield,
	scrap = Color3.fromHex("#ffd257"),
	-- A price the player can't pay yet, readable on the dark pill behind it.
	short = Color3.fromHex("#ff6b6b"),
	-- Behind prices, timers and the Scrap count.
	well = Color3.fromHex("#0f1c4d"),
}

local function face(font: Enum.Font, weight: Enum.FontWeight): Font
	return Font.new(Font.fromEnum(font).Family, weight)
end

ShopUi.fonts = {
	-- Round and heavy, for headings and buttons.
	title = face(Enum.Font.FredokaOne, Enum.FontWeight.Bold),
	-- Roblox ships Montserrat as a font family without an Enum.Font of its own.
	body = Font.fromName("Montserrat", Enum.FontWeight.SemiBold),
	strong = Font.fromName("Montserrat", Enum.FontWeight.Bold),
	number = Font.fromName("Montserrat", Enum.FontWeight.ExtraBold),
}

-- The tab row: the pills and the room around them.
ShopUi.TABS_HEIGHT = 58
ShopUi.CONTROL = Ui.CONTROL
local HEADER_HEIGHT = 60
-- A tab's width: at least this, or room for its name at about this many pixels a letter.
local TAB_LEAST, TAB_ROOM, TAB_LETTER = 110, 36, 11
local OUTLINE = 3
-- A shop card: how tall, how wide at least, the gap between two, and how tall its picture is.
local ITEM_HEIGHT, ITEM_WIDTH, ITEM_GAP, ITEM_ART = 206, 150, 12, 116
-- How long the shine takes to cross a card of the top grades, in seconds.
local SHINE_TIME = 2.6
-- A card's picture, from the top-played games' shops (Justin asked on 2026-12-21 for "more pizazz" there, and for
-- every card to move): the grade's color fills it, dark at the top and bright at the bottom, with turning rays,
-- a light behind the model, a shadow under it and twinkling sparkles. Each list is by tier, from 0 to 3.
-- How many seconds the rays take to go around once. Higher grades turn faster.
local RAY_TURN = { 30, 22, 14, 9 }
-- How see-through the rays are, and the light behind the model.
local RAY_FADE = { 0.86, 0.8, 0.72, 0.68 }
local SPOT_FADE = { 0.8, 0.67, 0.35, 0.2 }
-- The dark color at the top of the picture.
local ART_TOP = { "#1d2f73", "#16245c", "#120f3a", "#120a2a" }
-- How many sparkles twinkle, and where, as shares of the picture.
local SPARKLES = { 1, 2, 3, 5 }
local SPARKLE_SPOTS = {
	Vector2.new(0.14, 0.18),
	Vector2.new(0.8, 0.24),
	Vector2.new(0.7, 0.7),
	Vector2.new(0.24, 0.64),
	Vector2.new(0.5, 0.12),
}
local SPARKLE_SIZE, SPARKLE_TIME = 14, 0.9
-- How many beams cross the middle. Each one makes two rays.
local BEAMS = 8
-- Weapons lie on a diagonal, as on the RIVALS and Blade Ball cards, in degrees.
local WEAPON_TILT = -22
-- How much bigger than the picture the 3D window is, so the model fills it.
local VIEW_GROW = 0.24

-- Top to bottom colors of each kind of button, and its text color.
local LOOKS: { [Look]: { top: Color3, bottom: Color3, text: Color3 } } = {
	Hot = { top = Color3.fromHex("#4fe864"), bottom = Color3.fromHex("#1fa832"), text = Color3.new(1, 1, 1) },
	Main = { top = Color3.fromHex("#ffe46b"), bottom = Color3.fromHex("#f0a800"), text = Color3.fromHex("#3a2400") },
	Plain = { top = Color3.fromHex("#5874cc"), bottom = Color3.fromHex("#3a529f"), text = Color3.new(1, 1, 1) },
	Danger = { top = Color3.fromHex("#ff6a6a"), bottom = Color3.fromHex("#e03131"), text = Color3.new(1, 1, 1) },
	Off = { top = Color3.fromHex("#7c87a8"), bottom = Color3.fromHex("#566081"), text = Color3.fromHex("#dfe4f2") },
	Picked = { top = Color3.new(1, 1, 1), bottom = Color3.fromHex("#e4eaff"), text = Color3.fromHex("#13235e") },
}

ShopUi.gradeColor = Ui.gradeColor
ShopUi.pad = Ui.pad
ShopUi.list = Ui.list
ShopUi.fillRow = Ui.fillRow
ShopUi.textWidth = Ui.textWidth
ShopUi.fitText = Ui.fitText
ShopUi.pop = Ui.pop

-- How loud a grade looks: 0 flat for 1 to 3, 1 a gradient for 4 to 6, 2 a glow for 7 to 9, 3 a glow and a moving
-- shine for 10 to 12.
function ShopUi.tier(grade: number): number
	return if grade <= 3 then 0 elseif grade <= 6 then 1 elseif grade <= 9 then 2 else 3
end

function ShopUi.corner(item: GuiObject, radius: number): UICorner
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, radius)
	corner.Parent = item
	return corner
end

-- The thick dark outline everything in the shop has.
function ShopUi.stroke(item: GuiObject, color: Color3?, thickness: number?): UIStroke
	return Ui.stroke(item, color or ShopUi.colors.ink, thickness or OUTLINE)
end

-- A dark outline around the letters, so white text reads on any color.
function ShopUi.outline(label: TextLabel | TextButton)
	label.TextStrokeColor3 = ShopUi.colors.ink
	label.TextStrokeTransparency = 0
end

-- A top to bottom color fade. `top` and `bottom` replace the ones it had.
local function fade(item: GuiObject, top: Color3, bottom: Color3, angle: number?): UIGradient
	local found = item:FindFirstChild("Fade")
	local gradient = if found and found:IsA("UIGradient") then found else Instance.new("UIGradient")
	gradient.Name = "Fade"
	gradient.Rotation = angle or 90
	gradient.Color = ColorSequence.new(top, bottom)
	gradient.Parent = item
	item.BackgroundColor3 = Color3.new(1, 1, 1)
	return gradient
end

function ShopUi.label(parent: Instance, text: string, size: number?, font: Font?): TextLabel
	local label = Ui.label(parent, text, size, font or ShopUi.fonts.body)
	label.TextColor3 = ShopUi.colors.bone
	return label
end

function ShopUi.tint(button: TextButton, look: Look)
	local colors = LOOKS[look]
	fade(button, colors.top, colors.bottom)
	button.TextColor3 = colors.text
	button.TextStrokeTransparency = if look == "Picked" or look == "Off" or look == "Main" then 1 else 0
end

-- A buy button. It turns grey with a red price while the player has less Scrap than `price`. Without a price it
-- costs Robux and stays green.
function ShopUi.tintBuy(button: TextButton, price: number?)
	local short = price ~= nil and ShopUi.scrap() < price
	ShopUi.tint(button, if short then "Off" else "Hot")
	if short then
		button.TextColor3 = ShopUi.colors.short
		button.TextStrokeTransparency = 0
	end
end

-- Takes a button's fade off, so it shows one color of its own, such as a grade's.
function ShopUi.flat(button: GuiObject)
	local found = button:FindFirstChild("Fade")
	if found then
		found:Destroy()
	end
end

-- How much Scrap the player has.
function ShopUi.scrap(): number
	local held = Players.LocalPlayer:GetAttribute("Scrap")
	return if typeof(held) == "number" then held else 0
end

-- A chunky rounded button as wide as its parent and 44 pixels tall.
function ShopUi.button(parent: Instance, text: string, order: number?): TextButton
	local button = Instance.new("TextButton")
	button.Size = UDim2.new(1, 0, 0, 44)
	button.BorderSizePixel = 0
	button.AutoButtonColor = true
	button.FontFace = ShopUi.fonts.title
	button.TextSize = 18
	button.TextWrapped = true
	button.Text = text
	button.LayoutOrder = order or 0
	button.TextStrokeColor3 = ShopUi.colors.ink
	ShopUi.corner(button, 12)
	ShopUi.stroke(button)
	ShopUi.tint(button, "Plain")
	button.Parent = parent
	return button
end

function ShopUi.panel(parent: Instance): Frame
	local panel = Instance.new("Frame")
	panel.BackgroundColor3 = ShopUi.colors.steel
	panel.BorderSizePixel = 0
	ShopUi.corner(panel, 14)
	ShopUi.stroke(panel)
	panel.Parent = parent
	return panel
end

function ShopUi.bar(parent: Instance, color: Color3): Bar
	local bar = Ui.bar(parent, color)
	bar.frame.BackgroundColor3 = ShopUi.colors.well
	ShopUi.corner(bar.frame, 999)
	ShopUi.corner(bar.fill, 999)
	local stroke = bar.frame:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color, stroke.Thickness = ShopUi.colors.ink, 2
	end
	return bar
end

function ShopUi.scroll(parent: Instance, gap: number?, inset: number?): ScrollingFrame
	local scroll = Ui.scroll(parent, gap, inset)
	scroll.ScrollBarImageColor3 = ShopUi.colors.dim
	scroll.ScrollBarThickness = 8
	return scroll
end

-- A heading between groups, in big outlined letters.
function ShopUi.section(parent: Instance, text: string, order: number): TextLabel
	local label = ShopUi.label(parent, text, 22, ShopUi.fonts.title)
	label.Size = UDim2.new(1, 0, 0, 30)
	label.TextYAlignment = Enum.TextYAlignment.Bottom
	label.TextTruncate = Enum.TextTruncate.AtEnd
	label.LayoutOrder = order
	ShopUi.outline(label)
	return label
end

function ShopUi.row(parent: Instance, order: number, valueWidth: number?): Row
	local row = Ui.row(parent, order, valueWidth)
	row.button.BackgroundColor3 = ShopUi.colors.plate
	ShopUi.corner(row.button, 10)
	local stroke = row.button:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color, stroke.Thickness = ShopUi.colors.ink, 2
	end
	row.stripe.Size = UDim2.new(0, 6, 1, 0)
	ShopUi.corner(row.stripe, 4)
	row.title.FontFace = ShopUi.fonts.title
	row.title.TextColor3 = ShopUi.colors.bone
	row.detail.FontFace = ShopUi.fonts.body
	row.detail.TextColor3 = ShopUi.colors.dim
	row.value.FontFace = ShopUi.fonts.number
	row.value.TextColor3 = ShopUi.colors.scrap
	return row
end

-- Shows a row as picked, with a gold outline, or back to normal.
function ShopUi.pickRow(row: Row, picked: boolean)
	row.button.BackgroundColor3 = if picked then Color3.fromHex("#3a5bc4") else ShopUi.colors.plate
	local stroke = row.button:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = if picked then ShopUi.colors.rust else ShopUi.colors.ink
		stroke.Thickness = if picked then OUTLINE else 2
	end
end

-- A gold strip as wide as its parent, where the scrapyard look had hazard tape.
function ShopUi.tape(parent: Instance, height: number): Frame
	local tape = Instance.new("Frame")
	tape.Size = UDim2.new(1, 0, 0, height)
	tape.BackgroundColor3 = ShopUi.colors.rust
	tape.BorderSizePixel = 0
	tape.Parent = parent
	return tape
end

-- A box of text that is as tall as its words. The text reads color and bold tags, so run anything a player wrote
-- through UiText.escape first. Hide the box, not the label.
function ShopUi.card(parent: Instance, order: number): (TextLabel, Frame)
	local card = ShopUi.panel(parent)
	card.BackgroundColor3 = ShopUi.colors.well
	card.Size = UDim2.fromScale(1, 0)
	card.AutomaticSize = Enum.AutomaticSize.Y
	card.LayoutOrder = order
	ShopUi.pad(card, 12, 10)
	local label = ShopUi.label(card, "", 15)
	label.Size = UDim2.new(1, 0, 0, 20)
	label.RichText = true
	label.TextYAlignment = Enum.TextYAlignment.Top
	ShopUi.fitText(label)
	return label, card
end

-- A grid of buttons to choose between, `perRow` to a line. Returns the box to put `count` of them in.
ShopUi.grid = Ui.grid

-- A row of pill tabs. Returns its buttons by name. The caller marks the open one with `pickTab`.
function ShopUi.tabs(parent: Instance, names: { string }): { [string]: TextButton }
	local row = Instance.new("ScrollingFrame")
	row.Size = UDim2.new(1, 0, 0, ShopUi.TABS_HEIGHT)
	row.BackgroundTransparency = 1
	row.BorderSizePixel = 0
	row.ScrollingDirection = Enum.ScrollingDirection.X
	row.ScrollBarThickness = 0
	row.AutomaticCanvasSize = Enum.AutomaticSize.X
	row.CanvasSize = UDim2.new()
	ShopUi.pad(row, 16, 8)
	local layout = Ui.list(row, 10, true)
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	row.Parent = parent
	local buttons: { [string]: TextButton } = {}
	for index, name in names do
		local tab = ShopUi.button(row, name, index)
		-- A set width from the name's length: a dot sticking out would make an automatic width grow.
		tab.Size = UDim2.fromOffset(math.max(TAB_LEAST, TAB_ROOM + TAB_LETTER * #name), 40)
		tab.TextSize = 18
		tab.TextWrapped = false
		-- The red dot for something new, on the tab's top right corner.
		local dot = Instance.new("Frame")
		dot.Name = "New"
		dot.AnchorPoint = Vector2.new(0.5, 0.5)
		dot.Position = UDim2.new(1, -4, 0, 4)
		dot.Size = UDim2.fromOffset(16, 16)
		dot.BackgroundColor3 = ShopUi.colors.bad
		dot.Visible = false
		dot.ZIndex = 2
		ShopUi.corner(dot, 999)
		ShopUi.stroke(dot, nil, 2)
		dot.Parent = tab
		buttons[name] = tab
	end
	return buttons
end

-- Shows a tab as the open one: white with dark text, or blue like the rest.
function ShopUi.pickTab(tab: TextButton, picked: boolean)
	ShopUi.tint(tab, if picked then "Picked" else "Plain")
	if not picked then
		tab.TextColor3 = Color3.fromHex("#d6e0ff")
		tab.TextStrokeTransparency = 1
	end
end

-- Shows or hides the red dot that says a tab has something new.
function ShopUi.markNew(tab: TextButton, isNew: boolean)
	local dot = tab:FindFirstChild("New")
	if dot and dot:IsA("GuiObject") then
		dot.Visible = isNew
	end
end

-- The shop window: a blue heading with the title, room at the right for the Scrap count, a round red button that
-- closes it, and room below for the screen's own things in `body`. The close button turns into a blue "BACK" pill
-- whenever a screen sets its text to "BACK".
function ShopUi.window(parent: Instance, name: string): Window
	local frame = ShopUi.panel(parent)
	frame.Active = true
	frame.ClipsDescendants = true
	fade(frame, Color3.fromHex("#1c3078"), ShopUi.colors.steel)
	ShopUi.corner(frame, 22)
	local edge = frame:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Thickness = 4
	end
	local header = Instance.new("Frame")
	header.Size = UDim2.new(1, 0, 0, HEADER_HEIGHT)
	header.BorderSizePixel = 0
	fade(header, Color3.fromHex("#2c4bb3"), Color3.fromHex("#203a93"))
	header.Parent = frame
	local rule = Instance.new("Frame")
	rule.AnchorPoint = Vector2.new(0, 1)
	rule.Position = UDim2.fromScale(0, 1)
	rule.Size = UDim2.new(1, 0, 0, 4)
	rule.BackgroundColor3 = ShopUi.colors.ink
	rule.BorderSizePixel = 0
	rule.Parent = header
	local title = ShopUi.label(header, name, 32, ShopUi.fonts.title)
	title.Position = UDim2.fromOffset(20, 0)
	-- Room for the close button. The shop makes more for its Scrap.
	title.Size = UDim2.new(1, -84, 1, -4)
	title.TextWrapped = false
	title.TextTruncate = Enum.TextTruncate.AtEnd
	ShopUi.outline(title)
	local close = ShopUi.button(header, "CLOSE")
	close.AnchorPoint = Vector2.new(1, 0.5)
	close.Position = UDim2.new(1, -10, 0.5, -2)
	local corner = close:FindFirstChildOfClass("UICorner")
	local function shape()
		local isBack = close.Text == "BACK"
		ShopUi.tint(close, if isBack then "Plain" else "Danger")
		close.Size = if isBack then UDim2.fromOffset(96, 44) else UDim2.fromOffset(44, 44)
		close.TextSize = if isBack then 18 else 22
		if corner then
			corner.CornerRadius = UDim.new(if isBack then 0 else 1, if isBack then 12 else 0)
		end
		if close.Text ~= "BACK" and close.Text ~= "X" then
			close.Text = "X"
		end
	end
	close:GetPropertyChangedSignal("Text"):Connect(shape)
	shape()
	local body = Instance.new("Frame")
	body.Position = UDim2.fromOffset(0, HEADER_HEIGHT)
	body.Size = UDim2.new(1, 0, 1, -HEADER_HEIGHT)
	body.BackgroundTransparency = 1
	body.Parent = frame
	return { frame = frame, header = header, title = title, close = close, body = body }
end

-- A pill with a coin and the player's Scrap, for the window's heading.
function ShopUi.scrapPill(parent: Instance): TextLabel
	local pill = ShopUi.label(parent, "", 19, ShopUi.fonts.number)
	pill.BackgroundTransparency = 0
	pill.BackgroundColor3 = ShopUi.colors.well
	pill.TextColor3 = ShopUi.colors.scrap
	pill.TextWrapped = false
	pill.TextXAlignment = Enum.TextXAlignment.Center
	pill.AutomaticSize = Enum.AutomaticSize.X
	ShopUi.pad(pill, 14, 0)
	ShopUi.corner(pill, 999)
	ShopUi.stroke(pill)
	return pill
end

-- A 3D window with no background of its own, so the color behind it shows. PartPreview fills it.
function ShopUi.view(parent: Instance): ViewportFrame
	local view = Ui.view(parent)
	view.BackgroundTransparency = 1
	return view
end

-- A grid of shop cards that is as tall as its cards. As many fit on a line as the width allows, and at least two.
-- With `isEven`, it uses fewer columns if that fills every line.
function ShopUi.cards(parent: Instance, order: number, isEven: boolean?): Frame
	local grid = Instance.new("Frame")
	grid.Size = UDim2.new(1, 0, 0, ITEM_HEIGHT)
	grid.BackgroundTransparency = 1
	grid.LayoutOrder = order
	local layout = Instance.new("UIGridLayout")
	-- Room under each card for its dark lip.
	layout.CellPadding = UDim2.fromOffset(ITEM_GAP, ITEM_GAP + 4)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = grid
	local function fit()
		local width = grid.AbsoluteSize.X
		local columns = GridFit.columns(width, ITEM_WIDTH, ITEM_GAP)
		if isEven then
			local count = 0
			for _, card in grid:GetChildren() do
				count += if card:IsA("GuiObject") and card.Visible then 1 else 0
			end
			columns = if count > 0 then GridFit.even(count, columns) else columns
		end
		layout.CellSize = UDim2.fromOffset(GridFit.cell(width, columns, ITEM_GAP), ITEM_HEIGHT)
	end
	grid:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	layout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		grid.Size = UDim2.new(1, 0, 0, layout.AbsoluteContentSize.Y + 4)
	end)
	if isEven then
		grid.ChildAdded:Connect(function(card)
			if card:IsA("GuiObject") then
				card:GetPropertyChangedSignal("Visible"):Connect(fit)
				fit()
			end
		end)
	end
	grid.Parent = parent
	fit()
	return grid
end

-- A tilted tag in a card's corner, such as "-30%" or "x3". Hidden until a screen gives it words.
local function tag(parent: Instance): TextLabel
	local label = ShopUi.label(parent, "", 15, ShopUi.fonts.title)
	label.AnchorPoint = Vector2.new(1, 0)
	label.Position = UDim2.new(1, -6, 0, 6)
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, 24)
	label.BackgroundTransparency = 0
	label.BackgroundColor3 = ShopUi.colors.hazard
	label.TextColor3 = ShopUi.colors.ink
	label.TextWrapped = false
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.Rotation = 4
	label.ZIndex = 3
	label.Visible = false
	ShopUi.pad(label, 8, 0)
	ShopUi.corner(label, 9)
	ShopUi.stroke(label, nil, 2)
	return label
end

-- Every picture with rays, so one loop turns them all.
local turning: { [Frame]: number } = {}
local turner: RBXScriptConnection? = nil

-- Whether a picture can be seen: it and every frame around it are shown.
local function isShown(item: GuiObject): boolean
	local at: Instance? = item
	while at and at:IsA("GuiObject") do
		if not at.Visible then
			return false
		end
		at = at.Parent
	end
	return at ~= nil and at:IsA("ScreenGui") and at.Enabled
end

-- A soft oval: bright in the middle and gone at its edges.
local function oval(parent: Instance, name: string): Frame
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.BorderSizePixel = 0
	ShopUi.corner(frame, 9999)
	local soft = Instance.new("UIGradient")
	soft.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.5, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	soft.Parent = frame
	frame.Parent = parent
	return frame
end

-- Puts the layers into a card's picture, back to front: rays, the light behind the model, the shadow under it,
-- sparkles and the inner edge. `paintArt` colors them. The 3D window goes on top of these.
function ShopUi.art(art: Frame)
	art.ClipsDescendants = true
	local rays = Instance.new("Frame")
	rays.Name = "Rays"
	rays.AnchorPoint = Vector2.new(0.5, 0.5)
	rays.Position = UDim2.fromScale(0.5, 0.58)
	rays.Size = UDim2.fromScale(1, 1)
	rays.BackgroundTransparency = 1
	rays.Parent = art
	for at = 1, BEAMS do
		local beam = Instance.new("Frame")
		beam.AnchorPoint = Vector2.new(0.5, 0.5)
		beam.Position = UDim2.fromScale(0.5, 0.5)
		beam.Size = UDim2.new(0, 16, 2.6, 0)
		beam.SizeConstraint = Enum.SizeConstraint.RelativeXX
		beam.BackgroundColor3 = Color3.new(1, 1, 1)
		beam.BorderSizePixel = 0
		beam.Rotation = (at - 1) * 180 / BEAMS
		-- Fades toward its ends, so the rays come from the middle.
		local ends = Instance.new("UIGradient")
		ends.Rotation = 90
		ends.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.5, 0),
			NumberSequenceKeypoint.new(1, 1),
		})
		ends.Parent = beam
		beam.Parent = rays
	end
	local spot = oval(art, "Spot")
	spot.Position = UDim2.fromScale(0.5, 0.58)
	spot.Size = UDim2.fromScale(1.1, 1)
	spot.BackgroundColor3 = Color3.new(1, 1, 1)
	local floor = oval(art, "Floor")
	floor.Position = UDim2.fromScale(0.5, 0.88)
	floor.Size = UDim2.fromScale(0.62, 0.11)
	floor.BackgroundColor3 = ShopUi.colors.ink
	floor.BackgroundTransparency = 0.45
	for at, place in SPARKLE_SPOTS do
		local sparkle = Instance.new("Frame")
		sparkle.Name = `Sparkle{at}`
		sparkle.AnchorPoint = Vector2.new(0.5, 0.5)
		sparkle.Position = UDim2.fromScale(place.X, place.Y)
		sparkle.Size = UDim2.fromOffset(SPARKLE_SIZE, SPARKLE_SIZE)
		sparkle.BackgroundTransparency = 1
		sparkle.ZIndex = 4
		sparkle.Visible = false
		-- A four-pointed star: two thin bars across each other.
		for _, turn in { 0, 90 } do
			local bar = Instance.new("Frame")
			bar.AnchorPoint = Vector2.new(0.5, 0.5)
			bar.Position = UDim2.fromScale(0.5, 0.5)
			bar.Size = UDim2.fromScale(0.22, 1)
			bar.Rotation = turn
			bar.BackgroundColor3 = Color3.new(1, 1, 1)
			bar.BorderSizePixel = 0
			ShopUi.corner(bar, 9999)
			bar.Parent = sparkle
		end
		local size = Instance.new("UIScale")
		size.Scale = 0.3
		size.Parent = sparkle
		sparkle.Parent = art
		-- Each one twinkles on its own beat.
		task.delay((at - 1) * 0.35, function()
			TweenService:Create(
				size,
				TweenInfo.new(SPARKLE_TIME, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
				{ Scale = 1 }
			):Play()
		end)
	end
	-- The inner edge in the grade's color, 3 pixels in, so the card's own edge doesn't cut it off.
	local edge = Instance.new("Frame")
	edge.Name = "Edge"
	edge.Position = UDim2.fromOffset(OUTLINE, OUTLINE)
	edge.Size = UDim2.new(1, -2 * OUTLINE, 1, -2 * OUTLINE)
	edge.BackgroundTransparency = 1
	edge.ZIndex = 4
	edge.Visible = false
	ShopUi.stroke(edge, nil, OUTLINE)
	edge.Parent = art
	turning[rays] = 0
	if not turner then
		turner = RunService.PreRender:Connect(function(step)
			for frame, speed in turning do
				if not frame.Parent then
					turning[frame] = nil
				elseif speed > 0 and isShown(frame) then
					frame.Rotation = (frame.Rotation + step * speed) % 360
				end
			end
		end)
	end
end

-- Colors a picture made with `art` in `color`, louder for a higher `tier` (see `tier`). Without `lively`, nothing
-- moves, for a card that can't be had.
function ShopUi.paintArt(art: Frame, color: Color3, tier: number, lively: boolean)
	local step = tier + 1
	art.BackgroundTransparency = 0
	fade(art, Color3.fromHex(ART_TOP[step]), color)
	local found = art:FindFirstChild("Fade")
	if found and found:IsA("UIGradient") then
		-- Grades 1 to 3 stay a little calmer at the bottom.
		found.Transparency = NumberSequence.new(0, if tier == 0 then 0.4 else 0)
	end
	local rays = art:FindFirstChild("Rays")
	if rays and rays:IsA("Frame") then
		for _, beam in rays:GetChildren() do
			if beam:IsA("Frame") then
				beam.BackgroundTransparency = RAY_FADE[step]
			end
		end
		turning[rays] = if lively then 360 / RAY_TURN[step] else 0
	end
	local spot = art:FindFirstChild("Spot")
	if spot and spot:IsA("Frame") then
		spot.BackgroundTransparency = SPOT_FADE[step]
	end
	for at = 1, #SPARKLE_SPOTS do
		local sparkle = art:FindFirstChild(`Sparkle{at}`)
		if sparkle and sparkle:IsA("Frame") then
			sparkle.Visible = lively and at <= SPARKLES[step]
		end
	end
	local edge = art:FindFirstChild("Edge")
	if edge and edge:IsA("Frame") then
		-- From grade 4, the picture has an edge in the grade's color.
		edge.Visible = tier >= 1
		local stroke = edge:FindFirstChildOfClass("UIStroke")
		if stroke then
			stroke.Color = color
		end
	end
end

-- One card for a grid from ShopUi.cards: a picture with the grade's color behind it, a name, the grade and a line,
-- and the price at the bottom. Color it with `grade`.
function ShopUi.item(parent: Instance, order: number): Item
	local button = Instance.new("TextButton")
	button.BorderSizePixel = 0
	button.Text = ""
	button.LayoutOrder = order
	button.ClipsDescendants = true
	fade(button, Color3.fromHex("#2f4aa2"), Color3.fromHex("#243c88"))
	ShopUi.corner(button, 16)
	ShopUi.stroke(button)
	-- The picture's background. Screens used to color a thin stripe here, so it keeps that name.
	local stripe = Instance.new("Frame")
	stripe.Name = "Art"
	stripe.Size = UDim2.new(1, 0, 0, ITEM_ART)
	stripe.BackgroundColor3 = ShopUi.colors.plate
	stripe.BorderSizePixel = 0
	stripe.Parent = button
	local rule = Instance.new("Frame")
	rule.Position = UDim2.fromOffset(0, ITEM_ART)
	rule.Size = UDim2.new(1, 0, 0, OUTLINE)
	rule.BackgroundColor3 = ShopUi.colors.ink
	rule.BorderSizePixel = 0
	rule.Parent = button
	ShopUi.art(stripe)
	-- Bigger than the picture, so the model fills it. The card cuts off what sticks out.
	local view = ShopUi.view(stripe)
	view.AnchorPoint = Vector2.new(0.5, 0.5)
	view.Position = UDim2.fromScale(0.5, 0.5)
	view.Size = UDim2.fromScale(1 + VIEW_GROW, 1 + VIEW_GROW)
	view.ZIndex = 3
	view:GetAttributeChangedSignal("Shows"):Connect(function()
		local shows = view:GetAttribute("Shows")
		local part = typeof(shows) == "string" and Parts.list[shows]
		view.Rotation = if part and part.kind == "Weapon" then WEAPON_TILT else 0
	end)
	local corner = tag(button)
	local name = ShopUi.label(button, "", 18, ShopUi.fonts.title)
	name.Position = UDim2.fromOffset(10, ITEM_ART + 8)
	name.Size = UDim2.new(1, -18, 0, 22)
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	-- The grade's name on a pill of its color, before the line under the name.
	local pill = ShopUi.label(button, "", 12, ShopUi.fonts.title)
	pill.Name = "Grade"
	pill.Position = UDim2.fromOffset(10, ITEM_ART + 33)
	pill.AutomaticSize = Enum.AutomaticSize.X
	pill.Size = UDim2.fromOffset(0, 18)
	pill.BackgroundTransparency = 0
	pill.TextColor3 = ShopUi.colors.ink
	pill.TextWrapped = false
	pill.Visible = false
	ShopUi.pad(pill, 7, 0)
	ShopUi.corner(pill, 8)
	ShopUi.stroke(pill, nil, 2)
	local detail = ShopUi.label(button, "", 12)
	detail.Position = UDim2.fromOffset(10, ITEM_ART + 34)
	detail.Size = UDim2.new(1, -18, 0, 16)
	detail.TextColor3 = ShopUi.colors.dim
	detail.TextWrapped = false
	detail.TextTruncate = Enum.TextTruncate.AtEnd
	local function place()
		local room = if pill.Visible then pill.AbsoluteSize.X + 8 else 0
		detail.Position = UDim2.fromOffset(10 + room, ITEM_ART + 34)
		detail.Size = UDim2.new(1, -18 - room, 0, 16)
	end
	pill:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	pill:GetPropertyChangedSignal("Visible"):Connect(place)
	local price = ShopUi.label(button, "", 16, ShopUi.fonts.number)
	price.AnchorPoint = Vector2.new(0, 1)
	price.Position = UDim2.new(0, 8, 1, -8)
	price.AutomaticSize = Enum.AutomaticSize.X
	price.Size = UDim2.fromOffset(0, 26)
	price.TextColor3 = ShopUi.colors.scrap
	price.TextWrapped = false
	price.RichText = true
	ShopUi.pad(price, 4, 0)
	ShopUi.corner(price, 999)
	button.Parent = parent
	return { button = button, stripe = stripe, view = view, tag = corner, name = name, detail = detail, price = price }
end

-- Colors a card by its grade, louder the higher it is: see `tier`. `muted` greys it out, for one that can't be had.
function ShopUi.grade(item: Item, grade: number, muted: boolean?)
	local color = if muted then ShopUi.colors.dim else ShopUi.gradeColor(grade)
	local tier = if muted then 0 else ShopUi.tier(grade)
	local art = item.stripe
	ShopUi.paintArt(art, color, tier, not muted)
	-- From grade 7, the edge of the card glows in its color.
	local edge = item.button:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Color = if tier >= 2 then color else ShopUi.colors.ink
		item.button:SetAttribute("Edge", edge.Color)
	end
	local pill = item.button:FindFirstChild("Grade")
	if pill and pill:IsA("TextLabel") then
		pill.Visible = not muted
		pill.BackgroundColor3 = color
		pill.Text = Grades.names[grade] or ""
	end
	-- From grade 10, a band of light sweeps across the picture.
	local shine = art:FindFirstChild("Shine")
	if tier == 3 and not shine then
		local band = Instance.new("Frame")
		band.Name = "Shine"
		band.Size = UDim2.fromScale(1, 1)
		band.BackgroundColor3 = Color3.new(1, 1, 1)
		band.BorderSizePixel = 0
		-- Over the model too, like light crossing glass.
		band.ZIndex = 4
		local light = Instance.new("UIGradient")
		light.Rotation = 25
		light.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.42, 1),
			NumberSequenceKeypoint.new(0.5, 0.65),
			NumberSequenceKeypoint.new(0.58, 1),
			NumberSequenceKeypoint.new(1, 1),
		})
		light.Offset = Vector2.new(-1, 0)
		light.Parent = band
		band.Parent = art
		TweenService:Create(light, TweenInfo.new(SHINE_TIME, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1), {
			Offset = Vector2.new(1, 0),
		}):Play()
	elseif tier ~= 3 and shine then
		shine:Destroy()
	end
	item.name.TextColor3 = if muted then ShopUi.colors.dim else ShopUi.colors.bone
end

-- Sets a card's price. A price the player can't pay yet turns red on a dark pill.
function ShopUi.setPrice(item: Item, text: string, canPay: boolean?)
	local short = canPay == false
	item.price.Text = text
	item.price.TextColor3 = if short then ShopUi.colors.short else ShopUi.colors.scrap
	item.price.BackgroundTransparency = if short then 0 else 1
	item.price.BackgroundColor3 = ShopUi.colors.well
end

-- Kept so screens built for Ui still work. The shop's tags sit on the picture, so nothing moves.
function ShopUi.clearTag(_item: Item) end

-- Shows a card as picked with a thick gold edge, or back to normal.
function ShopUi.pickItem(item: Item, picked: boolean)
	local edge = item.button:FindFirstChildOfClass("UIStroke")
	if edge then
		local normal = item.button:GetAttribute("Edge")
		edge.Color = if picked
			then ShopUi.colors.rust
			elseif typeof(normal) == "Color3" then normal
			else ShopUi.colors.ink
		edge.Thickness = if picked then 5 else OUTLINE
	end
end

function ShopUi.stat(parent: Instance, order: number): Stat
	local stat = Ui.stat(parent, order)
	stat.frame.Size = UDim2.new(1, 0, 0, 24)
	stat.name.FontFace = ShopUi.fonts.strong
	stat.name.TextColor3 = ShopUi.colors.dim
	stat.value.FontFace = ShopUi.fonts.number
	stat.value.TextColor3 = ShopUi.colors.bone
	stat.bar.frame.BackgroundColor3 = ShopUi.colors.well
	stat.bar.frame.Size = UDim2.new(1, -156, 0, 12)
	ShopUi.corner(stat.bar.frame, 999)
	ShopUi.corner(stat.bar.fill, 999)
	local stroke = stat.bar.frame:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color, stroke.Thickness = ShopUi.colors.ink, 2
	end
	return stat
end

return ShopUi
