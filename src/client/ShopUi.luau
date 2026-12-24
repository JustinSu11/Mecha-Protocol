--!strict
-- The look of every screen: dark grey see-through panels with the world visible behind them, thin lines and flat square
-- buttons after Robocraft's screens, white for the picked thing, and one green that only means the shop, a deal or
-- buying. Justin picked the colors on 2026-12-24. See "Look of the screens" in docs/DESIGN.md and
-- src/shared/ScreenColors.luau. It has the same pieces as Ui, so a screen moves over by requiring this module in its place.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local Parts = require(Shared:WaitForChild("Parts"))
local ScreenColors = require(Shared:WaitForChild("ScreenColors"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local ShopUi = {}

-- Hot is the green buy button and is kept for spending. Main is the white button for the main thing to do on a
-- screen that costs nothing, such as Save, Fuse or Claim (DESIGN.md, Look of the screens). Picked is white too.
export type Look = "Plain" | "Hot" | "Main" | "Danger" | "Off" | "Picked"
export type Bar = Ui.Bar
export type Row = Ui.Row
export type Window = Ui.Window
export type Item = Ui.Item
export type Stat = Ui.Stat
export type Stand = {
	view: ViewportFrame,
	paint: (color: Color3) -> (),
	turn: (step: number) -> (),
}

local HEX = ScreenColors.list

-- What each one is for stands in ScreenColors.
ShopUi.colors = {
	ink = Color3.fromHex(HEX.ink),
	steel = Color3.fromHex(HEX.steel),
	plate = Color3.fromHex(HEX.plate),
	base = Color3.fromHex(HEX.base),
	picked = Color3.fromHex(HEX.picked),
	line = Color3.fromHex(HEX.line),
	raised = Color3.fromHex(HEX.raised),
	filling = Color3.fromHex(HEX.filling),
	bone = Color3.fromHex(HEX.bone),
	dim = Color3.fromHex(HEX.dim),
	head = Color3.fromHex(HEX.head),
	on = Color3.fromHex(HEX.on),
	meter = Color3.fromHex(HEX.meter),
	good = Color3.fromHex(HEX.good),
	warn = Color3.fromHex(HEX.warn),
	bad = Color3.fromHex(HEX.bad),
	short = Color3.fromHex(HEX.short),
	scrap = Color3.fromHex(HEX.scrap),
	well = Color3.fromHex(HEX.well),
	sell = Color3.fromHex(HEX.sell),
	sellInk = Color3.fromHex(HEX.sellInk),
	mine = Color3.fromHex(HEX.mine),
	others = Color3.fromHex(HEX.others),
	shield = Ui.colors.shield,
}

local function face(font: Enum.Font, weight: Enum.FontWeight): Font
	return Font.new(Font.fromEnum(font).Family, weight)
end

ShopUi.fonts = {
	-- Narrow and heavy, for headings and buttons.
	title = face(Enum.Font.Oswald, Enum.FontWeight.SemiBold),
	body = face(Enum.Font.TitilliumWeb, Enum.FontWeight.SemiBold),
	strong = face(Enum.Font.TitilliumWeb, Enum.FontWeight.Bold),
	number = face(Enum.Font.TitilliumWeb, Enum.FontWeight.Bold),
}

-- The tab row and the room around it.
ShopUi.TABS_HEIGHT = 46
ShopUi.CONTROL = Ui.CONTROL
-- How see-through a panel is, so the world stays visible behind it.
ShopUi.PANEL_FADE = 0.12
ShopUi.HEADER_HEIGHT = 52
-- A tab's height, and its width: room for its name at about this many pixels a letter.
ShopUi.tall = Ui.tall
local TAB_HEIGHT, TAB_ROOM, TAB_LETTER = Ui.tall(34), 26, 8.5
local TAB_TEXT, TAB_SIDES, TAB_GAP = 16, 10, 4
-- How small tabs get where they don't fit, as a share of their size. Their letters are 12 pixels then.
local TAB_LEAST = 0.75
-- The line under a window's heading, and the darker bottom edge of a button.
local RULE, LIP = 2, 3
-- Every corner is this round at most. Dots, coins and switches ask for ROUND or more and stay circles.
local CORNER, ROUND = 2, 900
-- On a phone, a line has at most this many cards, so the model and the price stay big.
local NARROW, NARROW_COLUMNS = 860, 3
-- A card: how tall, how wide at least, the gap between two, the strip with its grade, and how tall its picture is.
local ITEM_HEIGHT, ITEM_WIDTH, ITEM_GAP, ITEM_STRIP, ITEM_ART = 206, 150, 10, 20, 112
-- How long the shine takes to cross a card of the top grades, in seconds.
local SHINE_TIME = 2.8
-- A card's picture: dark at the top, turning into the grade's color, with a light of that color behind the model.
-- Each list is by tier, from 0 to 3: how much of the color the bottom has, and how see-through the light is.
local ART_TOP = Color3.fromHex(HEX.art)
local ART_COLOR = { 0.47, 0.6, 0.73, 0.87 }
local SPOT_FADE = { 0.8, 0.67, 0.47, 0.33 }
-- The smallest and biggest that light gets, and how many seconds it takes from one to the other.
local SWELL_FROM, SWELL_TO, SWELL_TIME = 0.8, 1.15, 1.6
-- Weapons lie on a diagonal, as on the RIVALS and Blade Ball cards, in degrees.
local WEAPON_TILT = -22
-- How much bigger than the picture the 3D window is, so the model fills it.
local VIEW_GROW = 0.24
-- How fast a picked thing turns by itself, in radians a second, and by hand, in radians a pixel.
local STAND_TURN, DRAG_TURN = 0.6, 0.01

-- The thin line around raised pieces, such as buttons.
local RAISED_LINE = Color3.fromHex(HEX.raised)

ShopUi.gradeColor = Ui.gradeColor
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
	corner.CornerRadius = UDim.new(0, if radius >= ROUND then radius else math.min(radius, CORNER))
	corner.Parent = item
	return corner
end

-- The thin line around everything.
function ShopUi.stroke(item: GuiObject, color: Color3?, thickness: number?): UIStroke
	return Ui.stroke(item, color or ShopUi.colors.line, thickness)
end

-- Room inside the edges. A button's bottom edge can't reach through that room, so it goes.
function ShopUi.pad(item: GuiObject, sides: number, ends: number?)
	ShopUi.flat(item)
	Ui.pad(item, sides, ends)
end

-- A dark edge around the letters, for text that floats over the world.
function ShopUi.outline(label: TextLabel | TextButton)
	label.TextStrokeColor3 = ShopUi.colors.ink
	label.TextStrokeTransparency = 0.3
end

-- Keeps a label in capitals, whatever a screen writes on it. Rich text stays as it is, or its tags would break.
local function capitals(label: TextLabel | TextButton)
	local function raise()
		local text = string.upper(label.Text)
		if not label.RichText and label.Text ~= text then
			label.Text = text
		end
	end
	label:GetPropertyChangedSignal("Text"):Connect(raise)
	raise()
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

-- A white plate with the name of a key on it, as wide as the name.
function ShopUi.key(parent: Instance, text: string, height: number): TextLabel
	local key = Ui.label(parent, text, height - 7, ShopUi.fonts.number)
	key.Size = UDim2.fromOffset(0, height)
	key.AutomaticSize = Enum.AutomaticSize.X
	key.TextXAlignment = Enum.TextXAlignment.Center
	key.TextWrapped = false
	key.TextColor3 = ShopUi.colors.ink
	key.BackgroundTransparency = 0
	key.BackgroundColor3 = ShopUi.colors.bone
	Ui.pad(key, 5, 0)
	ShopUi.corner(key, CORNER)
	return key
end

function ShopUi.tint(button: TextButton, look: Look)
	BuyButton.wear(button, if look == "Hot" then "Can" else nil)
	local colors = ScreenColors.looks[look]
	button:SetAttribute("Look", look)
	button.BackgroundColor3 = Color3.fromHex(colors.color)
	button.TextColor3 = Color3.fromHex(colors.text)
	local lip = button:FindFirstChild("Lip")
	if lip and lip:IsA("Frame") then
		lip.BackgroundColor3 = Color3.fromHex(colors.lip)
	end
end

-- A buy button. It turns grey with a red price while the player has less Scrap than `price`. Without a price it
-- costs Robux and stays green.
function ShopUi.tintBuy(button: TextButton, price: number?)
	local short = price ~= nil and ShopUi.scrap() < price
	button:SetAttribute("Look", "Hot")
	BuyButton.wear(button, if short then "Short" else "Can")
end

-- Takes a button's darker bottom edge off, so it shows one color of its own, such as a grade's.
function ShopUi.flat(button: GuiObject)
	local found = button:FindFirstChild("Lip")
	if found then
		found:Destroy()
	end
end

-- How much Scrap the player has.
function ShopUi.scrap(): number
	local held = Players.LocalPlayer:GetAttribute("Scrap")
	return if typeof(held) == "number" then held else 0
end

-- A flat button with a darker bottom edge, as wide as its parent and 44 pixels tall.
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
	capitals(button)
	ShopUi.corner(button, CORNER)
	ShopUi.stroke(button, RAISED_LINE)
	HoverFlip.add(button)
	local lip = Instance.new("Frame")
	lip.Name = "Lip"
	lip.AnchorPoint = Vector2.new(0, 1)
	lip.Position = UDim2.fromScale(0, 1)
	lip.Size = UDim2.new(1, 0, 0, LIP)
	lip.BorderSizePixel = 0
	lip.Parent = button
	ShopUi.tint(button, "Plain")
	button.Parent = parent
	return button
end

function ShopUi.panel(parent: Instance): Frame
	local panel = Instance.new("Frame")
	panel.BackgroundColor3 = ShopUi.colors.steel
	panel.BackgroundTransparency = ShopUi.PANEL_FADE
	panel.BorderSizePixel = 0
	ShopUi.corner(panel, CORNER)
	ShopUi.stroke(panel)
	panel.Parent = parent
	return panel
end

function ShopUi.bar(parent: Instance, color: Color3): Bar
	local bar = Ui.bar(parent, color)
	bar.frame.BackgroundColor3 = ShopUi.colors.well
	local stroke = bar.frame:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = ShopUi.colors.line
	end
	return bar
end

function ShopUi.scroll(parent: Instance, gap: number?, inset: number?): ScrollingFrame
	local scroll = Ui.scroll(parent, gap, inset)
	scroll.ScrollBarImageColor3 = ShopUi.colors.dim
	scroll.ScrollBarThickness = 6
	return scroll
end

-- A heading between groups, in capitals.
function ShopUi.section(parent: Instance, text: string, order: number): TextLabel
	local label = ShopUi.label(parent, text, 18, ShopUi.fonts.title)
	label.TextColor3 = ShopUi.colors.head
	capitals(label)
	-- One line high at least. A long heading takes more lines on a narrow phone.
	label.Size = UDim2.new(1, 0, 0, 28)
	label.AutomaticSize = Enum.AutomaticSize.Y
	label.LayoutOrder = order
	-- Some headings float over the hangar, where letters need a plate behind them. Inside a panel it blends in.
	label.BackgroundColor3 = ShopUi.colors.steel
	label.BackgroundTransparency = ShopUi.PANEL_FADE
	Ui.pad(label, 8, 0)
	return label
end

function ShopUi.row(parent: Instance, order: number, valueWidth: number?): Row
	local row = Ui.row(parent, order, valueWidth)
	row.button.BackgroundColor3 = ShopUi.colors.plate
	ShopUi.corner(row.button, CORNER)
	local stroke = row.button:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = ShopUi.colors.line
	end
	row.title.FontFace = ShopUi.fonts.title
	row.title.TextColor3 = ShopUi.colors.bone
	row.detail.FontFace = ShopUi.fonts.body
	row.detail.TextColor3 = ShopUi.colors.dim
	row.value.FontFace = ShopUi.fonts.number
	row.value.TextColor3 = ShopUi.colors.scrap
	HoverFlip.add(row.button)
	return row
end

-- Shows a row as picked, lighter and with a thick white line, or back to normal.
function ShopUi.pickRow(row: Row, picked: boolean)
	row.button.BackgroundColor3 = if picked then ShopUi.colors.picked else ShopUi.colors.plate
	local stroke = row.button:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = if picked then ShopUi.colors.head else ShopUi.colors.line
		stroke.Thickness = if picked then 2 else 1
	end
end

-- A thin line as wide as its parent, where the scrapyard look had hazard tape.
function ShopUi.tape(parent: Instance, height: number): Frame
	local tape = Instance.new("Frame")
	tape.Size = UDim2.new(1, 0, 0, height)
	tape.BackgroundColor3 = ShopUi.colors.line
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

-- A set width from the name's length: a dot sticking out would make an automatic width grow.
local function tabWidth(name: string): number
	return math.ceil(TAB_ROOM + TAB_LETTER * #name)
end

-- A row of tabs. Returns its buttons by name. The caller marks the open one with `pickTab`.
function ShopUi.tabs(parent: Instance, names: { string }): { [string]: TextButton }
	local row = Instance.new("ScrollingFrame")
	row.Name = "Tabs"
	row.Size = UDim2.new(1, 0, 0, ShopUi.TABS_HEIGHT)
	row.BackgroundTransparency = 1
	row.BorderSizePixel = 0
	row.ScrollingDirection = Enum.ScrollingDirection.X
	row.ScrollBarThickness = 0
	row.Selectable = false
	row.AutomaticCanvasSize = Enum.AutomaticSize.X
	row.CanvasSize = UDim2.new()
	Ui.pad(row, TAB_SIDES, (ShopUi.TABS_HEIGHT - TAB_HEIGHT) // 2)
	local layout = Ui.list(row, TAB_GAP, true)
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	row.Parent = parent
	local buttons: { [string]: TextButton } = {}
	for index, name in names do
		local tab = ShopUi.button(row, name, index)
		tab.Size = UDim2.fromOffset(tabWidth(name), TAB_HEIGHT)
		tab.TextSize = TAB_TEXT
		tab.TextWrapped = false
		-- The red dot for something new, on the tab's top right corner.
		local dot = Instance.new("Frame")
		dot.Name = "New"
		dot.AnchorPoint = Vector2.new(0.5, 0.5)
		-- A tall tab nearly fills its row, which would cut a dot that stands out above it.
		dot.Position = UDim2.new(1, -2, 0, if TAB_HEIGHT > 34 then 4 else 2)
		dot.Size = UDim2.fromOffset(10, 10)
		dot.BackgroundColor3 = ShopUi.colors.bad
		dot.Visible = false
		dot.ZIndex = 2
		ShopUi.corner(dot, 999)
		ShopUi.stroke(dot, ShopUi.colors.ink, 2)
		dot.Parent = tab
		buttons[name] = tab
	end
	return buttons
end

-- The least width that a row of these tabs needs to show all of them, with their smallest letters.
function ShopUi.leastTabs(names: { string }): number
	local needed = 2 * TAB_SIDES + (#names - 1) * TAB_GAP
	for _, name in names do
		needed += math.floor(tabWidth(name) * TAB_LEAST)
	end
	return needed
end

-- Makes the tabs smaller, letters too, where the ones that show don't fit side by side into `width`.
function ShopUi.fitTabs(buttons: { [string]: TextButton }, width: number)
	local room, needed = width - 2 * TAB_SIDES + TAB_GAP, 0
	for name, tab in buttons do
		if tab.Visible then
			room -= TAB_GAP
			needed += tabWidth(name)
		end
	end
	local share = math.clamp(room / needed, TAB_LEAST, 1)
	for name, tab in buttons do
		tab.Size = UDim2.fromOffset(math.floor(tabWidth(name) * share), TAB_HEIGHT)
		tab.TextSize = math.floor(TAB_TEXT * share)
	end
end

-- Shows a tab as the open one, white with dark text, or dark like the rest.
function ShopUi.pickTab(tab: TextButton, picked: boolean)
	ShopUi.tint(tab, if picked then "Picked" else "Plain")
end

-- Shows or hides the red dot that says a tab has something new.
function ShopUi.markNew(tab: TextButton, isNew: boolean)
	local dot = tab:FindFirstChild("New")
	if dot and dot:IsA("GuiObject") then
		dot.Visible = isNew
	end
end

-- A window: a see-through panel with its name in white, a dark button that closes it, a thin line, and room below
-- for the screen's own things in `body`. The close button turns into "BACK" whenever a screen sets its text to that.
function ShopUi.window(parent: Instance, name: string): Window
	local frame = ShopUi.panel(parent)
	frame.Active = true
	frame.ClipsDescendants = true
	local header = Instance.new("Frame")
	header.Size = UDim2.new(1, 0, 0, ShopUi.HEADER_HEIGHT)
	header.BorderSizePixel = 0
	header.BackgroundColor3 = ShopUi.colors.base
	header.BackgroundTransparency = 0.25
	header.Parent = frame
	local rule = ShopUi.tape(header, RULE)
	rule.AnchorPoint = Vector2.new(0, 1)
	rule.Position = UDim2.fromScale(0, 1)
	local title = ShopUi.label(header, name, 24, ShopUi.fonts.title)
	title.TextColor3 = ShopUi.colors.head
	capitals(title)
	title.Position = UDim2.fromOffset(14, 0)
	-- Room for the close button.
	title.Size = UDim2.new(1, -94, 1, -RULE)
	title.TextWrapped = false
	title.TextTruncate = Enum.TextTruncate.AtEnd
	local close = ShopUi.button(header, "CLOSE")
	close.AnchorPoint = Vector2.new(1, 0.5)
	close.Position = UDim2.new(1, -8, 0.5, -1)
	close.TextSize = 16
	local function shape()
		local isBack = close.Text == "BACK"
		close.Size = UDim2.fromOffset(if isBack then 72 else 44, Ui.tall(36))
		if not isBack and close.Text ~= "X" then
			close.Text = "X"
		end
	end
	close:GetPropertyChangedSignal("Text"):Connect(shape)
	shape()
	local body = Instance.new("Frame")
	body.Position = UDim2.fromOffset(0, ShopUi.HEADER_HEIGHT)
	body.Size = UDim2.new(1, 0, 1, -ShopUi.HEADER_HEIGHT)
	body.BackgroundTransparency = 1
	body.Parent = frame
	Pad.watch(frame, header, close)
	return { frame = frame, header = header, title = title, close = close, body = body }
end

-- A small box with the player's Scrap, for the window's heading.
function ShopUi.scrapPill(parent: Instance): TextLabel
	local pill = ShopUi.label(parent, "", 17, ShopUi.fonts.number)
	pill.BackgroundTransparency = 0
	pill.BackgroundColor3 = ShopUi.colors.well
	pill.TextColor3 = ShopUi.colors.scrap
	pill.TextWrapped = false
	pill.TextXAlignment = Enum.TextXAlignment.Center
	pill.AutomaticSize = Enum.AutomaticSize.X
	ShopUi.pad(pill, 10, 0)
	ShopUi.corner(pill, CORNER)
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
	layout.CellPadding = UDim2.fromOffset(ITEM_GAP, ITEM_GAP)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = grid
	local function fit()
		local width = TvScale.size(grid).X
		local columns = GridFit.columns(width, ITEM_WIDTH, ITEM_GAP)
		if width < NARROW then
			columns = math.min(columns, NARROW_COLUMNS)
		end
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
		grid.Size = UDim2.new(1, 0, 0, layout.AbsoluteContentSize.Y / TvScale.now() + 2)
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

-- A flat tag in a picture's corner, such as "-30%" or "x3". Hidden until a screen gives it words. Green is for a
-- deal, so a tag that counts something needs `ShopUi.countTag`.
local function tag(parent: Instance): TextLabel
	local label = ShopUi.label(parent, "", 14, ShopUi.fonts.title)
	label.AnchorPoint = Vector2.new(1, 0)
	label.Position = UDim2.new(1, 0, 0, ITEM_STRIP)
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, 22)
	label.BackgroundTransparency = 0
	label.BackgroundColor3 = ShopUi.colors.sell
	label.TextColor3 = ShopUi.colors.sellInk
	label.TextWrapped = false
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.ZIndex = 3
	label.Visible = false
	ShopUi.pad(label, 8, 0)
	return label
end

-- Colors a card's tag for a count, such as "x3", or for something that isn't for sale, such as "SOLD OUT".
function ShopUi.countTag(label: TextLabel)
	label.BackgroundColor3 = ShopUi.colors.on
	label.TextColor3 = ShopUi.colors.ink
end

-- Colors a card's tag for a deal, such as "-30%".
function ShopUi.dealTag(label: TextLabel)
	label.BackgroundColor3 = ShopUi.colors.sell
	label.TextColor3 = ShopUi.colors.sellInk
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

-- Puts the layers into a card's picture, back to front: the light behind the model and the thin edge. `paintArt`
-- colors them. The 3D window goes on top of these.
function ShopUi.art(art: Frame)
	art.ClipsDescendants = true
	local spot = oval(art, "Spot")
	spot.Position = UDim2.fromScale(0.5, 0.58)
	spot.Size = UDim2.fromScale(1, 0.9)
	-- The light swells and shrinks, so every card moves.
	local swell = Instance.new("UIScale")
	swell.Scale = if GuiService.ReducedMotionEnabled then 1 else SWELL_FROM
	swell.Parent = spot
	if not GuiService.ReducedMotionEnabled then
		TweenService:Create(
			swell,
			TweenInfo.new(SWELL_TIME, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
			{ Scale = SWELL_TO }
		):Play()
	end
	-- One pixel in, so the card's own edge doesn't cut it off.
	local edge = Instance.new("Frame")
	edge.Name = "Edge"
	edge.Position = UDim2.fromOffset(1, 1)
	edge.Size = UDim2.new(1, -2, 1, -2)
	edge.BackgroundTransparency = 1
	edge.ZIndex = 4
	ShopUi.stroke(edge)
	edge.Parent = art
end

-- Colors a picture made with `art` in `color`, louder for a higher `tier` (see `tier`).
function ShopUi.paintArt(art: Frame, color: Color3, tier: number)
	local step = tier + 1
	art.BackgroundTransparency = 0
	fade(art, ART_TOP, ART_TOP:Lerp(color, ART_COLOR[step]))
	local spot = art:FindFirstChild("Spot")
	if spot and spot:IsA("Frame") then
		spot.BackgroundColor3 = color
		spot.BackgroundTransparency = SPOT_FADE[step]
	end
	local edge = art:FindFirstChild("Edge")
	local stroke = edge and edge:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = color
	end
end

-- A picked thing's place on a page: it stands in the world itself, with no box, over a glow of its grade's color.
-- It turns slowly by itself, unless the player asked for less motion, and a drag turns it by hand. Call `turn` every frame while it shows.
function ShopUi.stand(parent: Instance): Stand
	local floor = oval(parent, "Floor")
	floor.Position = UDim2.fromScale(0.5, 0.82)
	floor.Size = UDim2.fromScale(0.8, 0.16)
	floor.BackgroundTransparency = 0.45
	local view = ShopUi.view(parent)
	view.Size = UDim2.new(1, 0, 1, -48)
	-- Dragging it must not turn the camera.
	view.Active = true
	local hint = ShopUi.label(parent, "Drag to turn", 14)
	hint.AnchorPoint = Vector2.new(0.5, 1)
	hint.Position = UDim2.new(0.5, 0, 1, -14)
	hint.Size = UDim2.fromOffset(120, 20)
	hint.TextXAlignment = Enum.TextXAlignment.Center
	hint.TextColor3 = ShopUi.colors.bone
	ShopUi.outline(hint)
	-- A controller can't drag.
	KeyNames.follow(hint, function()
		hint.Visible = not KeyNames.onPad()
	end)
	local angle = PartPreview.TURN
	local held: InputObject? = nil
	local lastX = 0
	view.InputBegan:Connect(function(input)
		if
			input.UserInputType == Enum.UserInputType.MouseButton1
			or input.UserInputType == Enum.UserInputType.Touch
		then
			held, lastX = input, input.Position.X
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		local isMouse = held ~= nil and held.UserInputType == Enum.UserInputType.MouseButton1
		if input == held or (isMouse and input.UserInputType == Enum.UserInputType.MouseMovement) then
			angle -= (input.Position.X - lastX) * DRAG_TURN
			lastX = input.Position.X
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input == held then
			held = nil
		end
	end)
	return {
		view = view,
		paint = function(color: Color3)
			floor.BackgroundColor3 = color
		end,
		turn = function(step: number)
			if not held and not GuiService.ReducedMotionEnabled then
				angle += step * STAND_TURN
			end
			PartPreview.aim(view, angle)
		end,
	}
end

-- One card for a grid from ShopUi.cards: a strip in the grade's color with its name, a picture tinted in that color,
-- a name, a line and the price. Color it with `grade`.
function ShopUi.item(parent: Instance, order: number): Item
	local button = Instance.new("TextButton")
	button.BorderSizePixel = 0
	button.Text = ""
	button.LayoutOrder = order
	button.ClipsDescendants = true
	button.BackgroundColor3 = ShopUi.colors.steel
	button.BackgroundTransparency = ShopUi.PANEL_FADE
	ShopUi.corner(button, CORNER)
	ShopUi.stroke(button)
	-- The picture stays, and the plate with the name and the price flips.
	HoverFlip.add(button, ITEM_STRIP + ITEM_ART)
	local strip = ShopUi.label(button, "", 13, ShopUi.fonts.title)
	strip.Name = "Grade"
	strip.Size = UDim2.new(1, 0, 0, ITEM_STRIP)
	strip.BackgroundTransparency = 0
	strip.BackgroundColor3 = ShopUi.colors.line
	strip.TextColor3 = ShopUi.colors.ink
	strip.TextWrapped = false
	capitals(strip)
	Ui.pad(strip, 8, 0)
	-- The picture's background. Screens used to color a thin stripe here, so it keeps that name.
	local stripe = Instance.new("Frame")
	stripe.Name = "Art"
	stripe.Position = UDim2.fromOffset(0, ITEM_STRIP)
	stripe.Size = UDim2.new(1, 0, 0, ITEM_ART)
	stripe.BackgroundColor3 = ShopUi.colors.plate
	stripe.BorderSizePixel = 0
	stripe.Parent = button
	ShopUi.art(stripe)
	-- Bigger than the picture, so the model fills it. The card cuts off what sticks out, so a tall part grows less.
	local view = ShopUi.view(stripe)
	view.AnchorPoint = Vector2.new(0.5, 0.5)
	view.Position = UDim2.fromScale(0.5, 0.5)
	view.Size = UDim2.fromScale(1 + VIEW_GROW, 1 + VIEW_GROW)
	view.ZIndex = 3
	view:GetAttributeChangedSignal("Shows"):Connect(function()
		local shows = view:GetAttribute("Shows")
		local part = typeof(shows) == "string" and Parts.list[shows]
		local isWeapon = part and part.kind == "Weapon"
		view.Rotation = if isWeapon then WEAPON_TILT else 0
		local most = 1 + VIEW_GROW
		local grow = if part and not isWeapon and typeof(shows) == "string" then PartPreview.grow(shows, most) else most
		view.Size = UDim2.fromScale(grow, grow)
	end)
	local corner = tag(button)
	local below = ITEM_STRIP + ITEM_ART
	local name = ShopUi.label(button, "", 16, ShopUi.fonts.title)
	name.Position = UDim2.fromOffset(8, below + 4)
	name.Size = UDim2.new(1, -14, 0, 22)
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	capitals(name)
	local detail = ShopUi.label(button, "", 13)
	detail.Position = UDim2.fromOffset(8, below + 26)
	detail.Size = UDim2.new(1, -14, 0, 16)
	detail.TextColor3 = ShopUi.colors.dim
	detail.TextWrapped = false
	detail.TextTruncate = Enum.TextTruncate.AtEnd
	local price = ShopUi.label(button, "", 15, ShopUi.fonts.number)
	price.AnchorPoint = Vector2.new(0, 1)
	price.Position = UDim2.new(0, 8, 1, -5)
	price.Size = UDim2.new(1, -14, 0, 22)
	price.TextColor3 = ShopUi.colors.scrap
	price.TextWrapped = false
	price.RichText = true
	-- An old and a new price with a lock are too long for the narrowest cards.
	price.TextScaled = true
	local priceLimit = Instance.new("UITextSizeConstraint")
	TvScale.limit(priceLimit, 15, 10)
	priceLimit.Parent = price
	button.Parent = parent
	return { button = button, stripe = stripe, view = view, tag = corner, name = name, detail = detail, price = price }
end

-- Colors a card by its grade, louder the higher it is: see `tier`. `muted` greys it out, for one that can't be had.
function ShopUi.grade(item: Item, grade: number, muted: boolean?)
	local color = if muted then ShopUi.colors.dim else ShopUi.gradeColor(grade)
	local tier = if muted then 0 else ShopUi.tier(grade)
	local art = item.stripe
	ShopUi.paintArt(art, color, tier)
	-- From grade 7, the edge of the card glows in its color.
	local edge = item.button:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Color = if tier >= 2 then color else ShopUi.colors.line
		item.button:SetAttribute("Edge", edge.Color)
	end
	local strip = item.button:FindFirstChild("Grade")
	if strip and strip:IsA("TextLabel") then
		strip.BackgroundColor3 = color
		strip.Text = Grades.names[grade] or ""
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
		if not GuiService.ReducedMotionEnabled then
			TweenService
				:Create(light, TweenInfo.new(SHINE_TIME, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1), {
					Offset = Vector2.new(1, 0),
				})
				:Play()
		end
	elseif tier ~= 3 and shine then
		shine:Destroy()
	end
	item.name.TextColor3 = if muted then ShopUi.colors.dim else ShopUi.colors.bone
end

-- Writes a price. One the player can't pay yet turns red and gets a lock, for who can't see the red.
function ShopUi.writePrice(label: TextLabel, text: string, canPay: boolean?)
	label.Text = if canPay == false then `🔒 {text}` else text
	label.TextColor3 = if canPay == false then ShopUi.colors.short else ShopUi.colors.scrap
end

function ShopUi.setPrice(item: Item, text: string, canPay: boolean?)
	ShopUi.writePrice(item.price, text, canPay)
end

-- Kept so screens built for Ui still work. The shop's tags sit on the picture, so nothing moves.
function ShopUi.clearTag(_item: Item) end

-- Shows a card as picked with a thick white edge, or back to normal.
function ShopUi.pickItem(item: Item, picked: boolean)
	local edge = item.button:FindFirstChildOfClass("UIStroke")
	if edge then
		local normal = item.button:GetAttribute("Edge")
		edge.Color = if picked
			then ShopUi.colors.head
			elseif typeof(normal) == "Color3" then normal
			else ShopUi.colors.line
		edge.Thickness = if picked then 2 else 1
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
	local stroke = stat.bar.frame:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = ShopUi.colors.line
	end
	return stat
end

return ShopUi
