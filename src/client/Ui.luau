--!strict
-- The look every screen shares: a prison scrapyard. Dark steel plates with hard edges, rust orange for what is picked
-- or pays out, hazard yellow for warnings, and tall stencil-like type. Screens build from these pieces instead of
-- styling their own, so they stay one family. Nothing here needs an uploaded image.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local TouchSize = require(Shared:WaitForChild("TouchSize"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local Ui = {}

Ui.colors = {
	-- Behind everything, and the text on bright buttons.
	ink = Color3.fromRGB(13, 14, 16),
	-- The background of windows.
	steel = Color3.fromRGB(24, 26, 29),
	-- Buttons and rows.
	plate = Color3.fromRGB(42, 45, 50),
	-- Edges.
	line = Color3.fromRGB(86, 90, 96),
	-- Picked, and the button that does the main thing.
	rust = Color3.fromRGB(230, 108, 36),
	-- Warnings.
	hazard = Color3.fromRGB(242, 194, 48),
	-- Text, and the quieter text under it.
	bone = Color3.fromRGB(238, 232, 218),
	dim = Color3.fromRGB(164, 158, 146),
	good = Color3.fromRGB(116, 214, 124),
	bad = Color3.fromRGB(238, 76, 62),
	shield = Color3.fromRGB(84, 204, 238),
	-- Scrap, the yard's money.
	scrap = Color3.fromRGB(222, 184, 116),
}

local function face(font: Enum.Font, weight: Enum.FontWeight): Font
	return Font.new(Font.fromEnum(font).Family, weight)
end

Ui.fonts = {
	-- Headings and buttons.
	title = face(Enum.Font.Oswald, Enum.FontWeight.SemiBold),
	-- Sentences.
	body = face(Enum.Font.RobotoCondensed, Enum.FontWeight.Regular),
	strong = face(Enum.Font.RobotoCondensed, Enum.FontWeight.Bold),
	-- Timers, prices and counts, so digits don't jump around as they change.
	number = face(Enum.Font.RobotoMono, Enum.FontWeight.Bold),
}

-- How a button looks: "Hot" is picked or the main action, "Off" can't be used right now.
export type Look = "Plain" | "Hot" | "Danger" | "Off"
export type Bar = { frame: Frame, fill: Frame, set: (share: number, color: Color3?) -> () }
-- One line in a list: a colored edge, a name, a quieter line under it and a number at the right.
export type Row = {
	button: TextButton,
	stripe: Frame,
	title: TextLabel,
	detail: TextLabel,
	value: TextLabel,
	valueWidth: number,
}
export type Window = { frame: Frame, header: Frame, title: TextLabel, close: TextButton, body: Frame }
-- A card for one thing in the shop: a 3D window, a name, a quieter line, a tag in the corner and a price strip.
export type Item = {
	button: TextButton,
	stripe: Frame,
	view: ViewportFrame,
	tag: TextLabel,
	name: TextLabel,
	detail: TextLabel,
	price: TextLabel,
}
-- One of a part's numbers: its name, a bar and the number.
export type Stat = { frame: Frame, name: TextLabel, bar: Bar, value: TextLabel }

local ROW_HEIGHT, STACKED_HEIGHT = 52, 72
local VALUE_WIDTH = 112
local DETAIL_LINE = 18
local HEADER_HEIGHT = 44
-- The room above and below the text in a box of text.
local CARD_ENDS = 8
-- How tall a row of tabs is.
Ui.TABS_HEIGHT = 38
-- The tag of buttons and marks that the marker of the first fight stays out of.
Ui.CONTROL = "Control"
local TAPE_HEIGHT = 4
-- A button's height. On a touch screen it is never less than a thumb can hit.
function Ui.tall(pixels: number): number
	return TouchSize.button(pixels, UserInputService.PreferredInput == Enum.PreferredInput.Touch)
end

-- The TextSize for letters of `design` pixels, as they stand in the design's PC frames. `phone` is for a phone whose
-- frame has a size of its own.
function Ui.text(design: number, phone: number?): number
	return TextPx.size(design, TvScale.isPhone(), phone)
end

local CHIP_HEIGHT, CHIP_GAP = Ui.tall(34), 6
-- A shop card: how tall it is, how wide it is at least, the gap between two, and how tall its 3D window is.
local ITEM_HEIGHT, ITEM_WIDTH, ITEM_GAP, ITEM_VIEW = 184, 140, 8, 100
local TAG_HEIGHT = 20
-- How far apart the black stripes of the hazard tape are, how thick they are, in pixels, and how far they lean.
local STRIPE_EVERY, STRIPE_WIDTH, STRIPE_LEAN = 20, 9, 35

function Ui.gradeColor(grade: number): Color3
	return Color3.fromHex(Grades.colors[grade] or Grades.colors[1])
end

-- A line around the edge. On text, Roblox would outline the letters instead without the mode.
function Ui.stroke(item: GuiObject, color: Color3?, thickness: number?): UIStroke
	local stroke = Instance.new("UIStroke")
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.Color = color or Ui.colors.line
	stroke.Thickness = thickness or 1
	stroke.Parent = item
	return stroke
end

function Ui.pad(item: GuiObject, sides: number, ends: number?)
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, sides)
	padding.PaddingRight = UDim.new(0, sides)
	padding.PaddingTop = UDim.new(0, ends or sides)
	padding.PaddingBottom = UDim.new(0, ends or sides)
	padding.Parent = item
end

function Ui.list(parent: Instance, gap: number, sideways: boolean?): UIListLayout
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = if sideways then Enum.FillDirection.Horizontal else Enum.FillDirection.Vertical
	layout.Padding = UDim.new(0, gap)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = parent
	return layout
end

-- Keeps a box as big as the list in it, across, down or both ways. Call it once the box has its padding. Roblox's own
-- AutomaticSize counts a UIScale twice: at a scale of 1.5 a box came out 1.5 times too tall in Studio.
function Ui.hug(box: GuiObject, list: UIListLayout, ways: Enum.AutomaticSize)
	local around = box:FindFirstChildOfClass("UIPadding")
	local function fit()
		local holds = list.AbsoluteContentSize / TvScale.of(box)
		local width, height = UDim.new(0, math.ceil(holds.X)), UDim.new(0, math.ceil(holds.Y))
		if around then
			width += around.PaddingLeft + around.PaddingRight
			height += around.PaddingTop + around.PaddingBottom
		end
		box.Size = UDim2.new(
			if ways == Enum.AutomaticSize.Y then box.Size.X else width,
			if ways == Enum.AutomaticSize.X then box.Size.Y else height
		)
	end
	list:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(fit)
	if around then
		around.Changed:Connect(fit)
	end
	fit()
end

-- How thick the black stroke around letters is, by the letters' height in pixels.
local function strokeFor(size: number): number
	return if size >= 54 then 4 elseif size >= 33 then 3 elseif size >= 20 then 2.5 else 2
end

-- A black stroke around light letters. Dark letters on a white or colored plate go without.
function Ui.letters(label: TextLabel | TextButton)
	local stroke = Instance.new("UIStroke")
	stroke.Name = "Letters"
	stroke.Color = Color3.fromHex("#07080a")
	stroke.LineJoinMode = Enum.LineJoinMode.Round
	local function fit()
		local color = label.TextColor3
		stroke.Enabled = color.R * 0.3 + color.G * 0.59 + color.B * 0.11 > 0.35 and label.TextTransparency < 1
		stroke.Thickness = strokeFor(label.TextSize)
	end
	for _, name in { "TextColor3", "TextSize", "TextTransparency" } do
		label:GetPropertyChangedSignal(name):Connect(fit)
	end
	fit()
	stroke.Parent = label
end

-- Plain text with no background. It wraps, and starts at the left.
function Ui.label(parent: Instance, text: string, size: number?, font: Font?): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.BorderSizePixel = 0
	label.FontFace = font or Ui.fonts.body
	label.TextSize = Ui.text(size or 15)
	label.TextColor3 = Ui.colors.bone
	label.TextWrapped = true
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.Text = text
	Ui.letters(label)
	label.Parent = parent
	return label
end

function Ui.tint(button: TextButton, look: Look)
	local colors = Ui.colors
	local stroke = button:FindFirstChildOfClass("UIStroke")
	if look == "Hot" then
		button.BackgroundColor3, button.TextColor3 = colors.rust, colors.ink
	elseif look == "Danger" then
		button.BackgroundColor3, button.TextColor3 = Color3.fromRGB(150, 42, 36), colors.bone
	elseif look == "Off" then
		button.BackgroundColor3, button.TextColor3 = colors.steel, colors.dim
	else
		button.BackgroundColor3, button.TextColor3 = colors.plate, colors.bone
	end
	if stroke then
		stroke.Color = if look == "Hot" then colors.rust else colors.line
	end
end

-- Dims a buy button while the player has less Scrap than `price`. Without a price it costs Robux and stays bright.
function Ui.tintBuy(button: TextButton, price: number?)
	local scrap = Players.LocalPlayer:GetAttribute("Scrap")
	local has = if typeof(scrap) == "number" then scrap else 0
	Ui.tint(button, if price and has < price then "Off" else "Hot")
end

-- A button as wide as its parent and 40 pixels tall.
function Ui.button(parent: Instance, text: string, order: number?): TextButton
	local button = Instance.new("TextButton")
	button.Size = UDim2.new(1, 0, 0, 40)
	button.BorderSizePixel = 0
	button.FontFace = Ui.fonts.title
	button.TextSize = Ui.text(17)
	button.TextWrapped = true
	button.Text = text
	button.LayoutOrder = order or 0
	Ui.stroke(button)
	Ui.tint(button, "Plain")
	button.Parent = parent
	return button
end

-- A dark plate with an edge, for anything that holds other things.
function Ui.panel(parent: Instance): Frame
	local panel = Instance.new("Frame")
	panel.BackgroundColor3 = Ui.colors.steel
	panel.BorderSizePixel = 0
	Ui.stroke(panel)
	panel.Parent = parent
	return panel
end

-- A strip of yellow and black hazard tape, as wide as its parent.
function Ui.tape(parent: Instance, height: number): Frame
	local tape = Instance.new("Frame")
	tape.Size = UDim2.new(1, 0, 0, height)
	tape.BackgroundColor3 = Ui.colors.hazard
	tape.BorderSizePixel = 0
	tape.ClipsDescendants = true
	local made = 0
	local function fill()
		while made * STRIPE_EVERY < TvScale.size(tape).X + STRIPE_EVERY do
			local stripe = Instance.new("Frame")
			stripe.AnchorPoint = Vector2.new(0.5, 0.5)
			stripe.Position = UDim2.new(0, made * STRIPE_EVERY, 0.5, 0)
			-- Long enough that its ends stay outside the tape.
			stripe.Size = UDim2.fromOffset(STRIPE_WIDTH, height * 2 + STRIPE_WIDTH)
			stripe.Rotation = STRIPE_LEAN
			stripe.BackgroundColor3 = Ui.colors.ink
			stripe.BorderSizePixel = 0
			stripe.Parent = tape
			made += 1
		end
	end
	tape:GetPropertyChangedSignal("AbsoluteSize"):Connect(fill)
	tape.Parent = parent
	fill()
	return tape
end

-- A bar that fills from the left. `set` takes a share from 0 to 1, and a new color if it changes with the amount.
function Ui.bar(parent: Instance, color: Color3): Bar
	local frame = Instance.new("Frame")
	frame.BackgroundColor3 = Ui.colors.ink
	frame.BorderSizePixel = 0
	Ui.stroke(frame)
	local fill = Instance.new("Frame")
	fill.BackgroundColor3 = color
	fill.BorderSizePixel = 0
	fill.Size = UDim2.fromScale(0, 1)
	fill.Parent = frame
	frame.Parent = parent
	local shown = -1
	return {
		frame = frame,
		fill = fill,
		set = function(share: number, newColor: Color3?)
			if newColor then
				fill.BackgroundColor3 = newColor
			end
			local wanted = math.clamp(share, 0, 1)
			if wanted == shown then
				return
			end
			-- The first amount shows at once. Later ones slide, so a hit can be seen.
			if shown < 0 then
				fill.Size = UDim2.fromScale(wanted, 1)
			else
				TweenService:Create(fill, TweenInfo.new(0.25), { Size = UDim2.fromScale(wanted, 1) }):Play()
			end
			shown = wanted
		end,
	}
end

-- A list that scrolls up and down. Give its children a LayoutOrder. `inset` is the room around the list.
function Ui.scroll(parent: Instance, gap: number?, inset: number?): ScrollingFrame
	local around = inset or 0
	local scroll = Instance.new("ScrollingFrame")
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	-- A controller picks the buttons in it, never the list itself.
	scroll.Selectable = false
	scroll.CanvasSize = UDim2.new()
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.ScrollBarThickness = 6
	scroll.ScrollBarImageColor3 = Ui.colors.rust
	-- Keeps the text clear of the scroll bar.
	scroll.VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	if around > 0 then
		Ui.pad(scroll, around)
	end
	local layout = Ui.list(scroll, gap or 6)
	-- Roblox's automatic size cut off the end of long lists on phones.
	layout:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		scroll.CanvasSize = UDim2.fromOffset(0, layout.AbsoluteContentSize.Y / TvScale.of(scroll) + 2 * around)
	end)
	scroll.Parent = parent
	return scroll
end

-- A small heading between groups of rows.
function Ui.section(parent: Instance, text: string, order: number): TextLabel
	local label = Ui.label(parent, string.upper(text), 13, Ui.fonts.strong)
	label.Size = UDim2.new(1, 0, 0, 20)
	label.TextColor3 = Ui.colors.dim
	label.TextYAlignment = Enum.TextYAlignment.Bottom
	label.LayoutOrder = order
	return label
end

-- `valueWidth` is for a list whose numbers are short and whose second lines are long.
function Ui.row(parent: Instance, order: number, valueWidth: number?): Row
	local button = Instance.new("TextButton")
	button.Size = UDim2.new(1, 0, 0, ROW_HEIGHT)
	button.BackgroundColor3 = Ui.colors.plate
	button.BorderSizePixel = 0
	button.Text = ""
	button.LayoutOrder = order
	Ui.stroke(button)
	local stripe = Instance.new("Frame")
	stripe.Size = UDim2.new(0, 4, 1, 0)
	stripe.BackgroundColor3 = Ui.colors.line
	stripe.BorderSizePixel = 0
	stripe.Parent = button
	local title = Ui.label(button, "", 17, Ui.fonts.title)
	title.TextWrapped = false
	title.TextTruncate = Enum.TextTruncate.AtEnd
	local detail = Ui.label(button, "", 14)
	detail.TextColor3 = Ui.colors.dim
	detail.TextWrapped = false
	detail.TextTruncate = Enum.TextTruncate.AtEnd
	local value = Ui.label(button, "", 15, Ui.fonts.number)
	value.AnchorPoint = Vector2.new(1, 0)
	value.Position = UDim2.new(1, -10, 0, 0)
	value.Size = UDim2.new(0, valueWidth or VALUE_WIDTH, 1, 0)
	value.TextColor3 = Ui.colors.scrap
	value.TextXAlignment = Enum.TextXAlignment.Right
	button.Parent = parent
	local row: Row = {
		button = button,
		stripe = stripe,
		title = title,
		detail = detail,
		value = value,
		valueWidth = valueWidth or VALUE_WIDTH,
	}
	Ui.fillRow(row, "", "", "")
	return row
end

-- Sets a row's three texts. Without a second line the name sits in the middle, and without a number the texts get
-- the whole width. With `stacked`, for narrow lists, the number gets its own line below the others.
function Ui.fillRow(row: Row, title: string, detail: string, value: string, stacked: boolean?)
	local width = if value == "" or stacked then -22 else -(row.valueWidth + 28)
	if stacked ~= nil then
		row.button.Size = UDim2.new(1, 0, 0, if stacked then STACKED_HEIGHT else ROW_HEIGHT)
		row.value.AnchorPoint = Vector2.new(if stacked then 0 else 1, 0)
		row.value.Position = if stacked then UDim2.fromOffset(12, 48) else UDim2.new(1, -10, 0, 0)
		row.value.Size = if stacked then UDim2.new(1, width, 0, 18) else UDim2.new(0, row.valueWidth, 1, 0)
		row.value.TextXAlignment = if stacked then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right
	end
	row.title.Text, row.detail.Text, row.value.Text = title, detail, value
	row.detail.Visible = detail ~= ""
	row.title.Position = UDim2.fromOffset(12, if detail == "" then 0 else 5)
	row.title.Size = if detail == "" then UDim2.new(1, width, 1, 0) else UDim2.new(1, width, 0, 22)
	row.detail.Position = UDim2.fromOffset(12, 28)
	-- A screen that lets the second line wrap makes room for it.
	row.detail.Size = UDim2.new(1, width, 0, if row.detail.TextWrapped then 3 * DETAIL_LINE else DETAIL_LINE)
end

-- Shows a row as picked, or back to normal.
function Ui.pickRow(row: Row, picked: boolean)
	row.button.BackgroundColor3 = if picked then Color3.fromRGB(84, 52, 30) else Ui.colors.plate
	local stroke = row.button:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = if picked then Ui.colors.rust else Ui.colors.line
	end
end

-- How much room text takes when it wraps at `wide`, in pixels, or nothing if it can't be measured. This can take a moment.
function Ui.textRoom(text: string, font: Font, size: number, wide: number): Vector2?
	local params = Instance.new("GetTextBoundsParams")
	params.Text = text
	params.Font = font
	params.Size = size
	params.Width = wide
	local ok, bounds = pcall(function()
		return TextService:GetTextBoundsAsync(params)
	end)
	return if ok then Vector2.new(math.ceil(bounds.X), math.ceil(bounds.Y)) else nil
end

-- How wide text is on one line, in pixels, or nothing if it can't be measured. This can take a moment.
function Ui.textWidth(text: string, font: Font, size: number): number?
	local room = Ui.textRoom(text, font, size, 10000)
	return room and room.X
end

-- Keeps a label as tall as its text, whenever the text or the width changes. AutomaticSize cuts long wrapped text
-- off, and more so under a UIScale. `least` keeps short ones big enough to tap. The label keeps its width.
function Ui.fitText(label: TextLabel | TextButton, least: number?)
	local latest, width = 0, 0
	local function widthOf(): number
		return label.AbsoluteSize.X / TvScale.of(label)
	end
	local function measure()
		latest += 1
		local this = latest
		width = widthOf()
		local around = label:FindFirstChildOfClass("UIPadding")
		local sides = if around then around.PaddingLeft.Offset + around.PaddingRight.Offset else 0
		local ends = if around then around.PaddingTop.Offset + around.PaddingBottom.Offset else 0
		local room = width - sides
		if room <= 0 then
			return
		end
		local params = Instance.new("GetTextBoundsParams")
		params.Text = label.Text
		params.Font = label.FontFace
		params.Size = label.TextSize
		params.Width = room
		params.RichText = label.RichText
		local ok, bounds = pcall(function()
			return TextService:GetTextBoundsAsync(params)
		end)
		-- Measuring takes a moment, and the text may have changed since.
		if ok and this == latest then
			local height = math.max(math.ceil(bounds.Y) + 4 + ends, least or 0)
			label.Size = UDim2.new(label.Size.X, UDim.new(0, height))
		end
	end
	label:GetPropertyChangedSignal("Text"):Connect(measure)
	label:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if widthOf() ~= width then
			measure()
		end
	end)
	task.spawn(measure)
end

-- Keeps a box as tall as the one label in it, which `fitText` sizes, with `ends` pixels above and below. See `Ui.hug`.
function Ui.hugText(box: GuiObject, label: TextLabel, ends: number)
	local function fit()
		box.Size = UDim2.new(1, 0, 0, label.Size.Y.Offset + 2 * ends)
	end
	label:GetPropertyChangedSignal("Size"):Connect(fit)
	fit()
end

-- A dark box of text that is as tall as its words, for explaining things. The text reads color and bold tags, so
-- run anything a player wrote through UiText.escape first. Hide the box, not the label.
function Ui.card(parent: Instance, order: number): (TextLabel, Frame)
	local card = Ui.panel(parent)
	card.BackgroundColor3 = Ui.colors.ink
	card.LayoutOrder = order
	Ui.pad(card, 10, CARD_ENDS)
	local label = Ui.label(card, "", 15)
	label.Size = UDim2.new(1, 0, 0, 20)
	label.RichText = true
	label.TextYAlignment = Enum.TextYAlignment.Top
	Ui.fitText(label)
	Ui.hugText(card, label, CARD_ENDS)
	return label, card
end

-- A grid of small buttons to choose between, `perRow` to a line. Returns the box to put `count` of them in.
function Ui.grid(parent: Instance, count: number, perRow: number, order: number): Frame
	local lines = math.ceil(count / perRow)
	local grid = Instance.new("Frame")
	grid.Size = UDim2.new(1, 0, 0, lines * CHIP_HEIGHT + (lines - 1) * CHIP_GAP)
	grid.BackgroundTransparency = 1
	grid.LayoutOrder = order
	local layout = Instance.new("UIGridLayout")
	layout.CellPadding = UDim2.fromOffset(CHIP_GAP, CHIP_GAP)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = grid
	local function fit()
		layout.CellSize = UDim2.fromOffset(GridFit.cell(TvScale.size(grid).X, perRow, CHIP_GAP), CHIP_HEIGHT)
	end
	grid:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	grid.Parent = parent
	fit()
	return grid
end

-- A row of tabs across the top of `parent`, `TABS_HEIGHT` tall. Returns its buttons by name. The caller tints
-- the open one "Hot" and puts its own things below the row.
function Ui.tabs(parent: Instance, names: { string }): { [string]: TextButton }
	local row = Instance.new("Frame")
	row.Size = UDim2.new(1, 0, 0, Ui.TABS_HEIGHT)
	row.BackgroundColor3 = Ui.colors.ink
	row.BorderSizePixel = 0
	row.Parent = parent
	local buttons: { [string]: TextButton } = {}
	for index, name in names do
		local tab = Ui.button(row, string.upper(name))
		tab.Size = UDim2.new(1 / #names, -2, 1, -6)
		tab.Position = UDim2.new((index - 1) / #names, 1, 0, 3)
		tab.TextSize = Ui.text(15)
		buttons[name] = tab
	end
	return buttons
end

-- A window: a heading with a rust block, a button at the right to close it, hazard tape, and room below for the
-- screen's own things in `body`. The caller sets where the frame goes and how big it is.
function Ui.window(parent: Instance, name: string): Window
	local frame = Ui.panel(parent)
	-- Taps that miss a button must not reach the game behind the window.
	frame.Active = true
	local header = Instance.new("Frame")
	header.Size = UDim2.new(1, 0, 0, HEADER_HEIGHT)
	header.BackgroundColor3 = Ui.colors.ink
	header.BorderSizePixel = 0
	header.Parent = frame
	local block = Instance.new("Frame")
	block.Size = UDim2.new(0, 6, 1, 0)
	block.BackgroundColor3 = Ui.colors.rust
	block.BorderSizePixel = 0
	block.Parent = header
	local title = Ui.label(header, string.upper(name), 24, Ui.fonts.title)
	title.Position = UDim2.fromOffset(16, 0)
	title.Size = UDim2.new(1, -116, 1, 0)
	title.TextWrapped = false
	title.TextTruncate = Enum.TextTruncate.AtEnd
	local close = Ui.button(header, "CLOSE")
	close.AnchorPoint = Vector2.new(1, 0.5)
	close.Position = UDim2.new(1, -7, 0.5, 0)
	close.Size = UDim2.fromOffset(84, 30)
	close.TextSize = Ui.text(15)
	local tape = Ui.tape(frame, TAPE_HEIGHT)
	tape.Position = UDim2.fromOffset(0, HEADER_HEIGHT)
	local body = Instance.new("Frame")
	body.Position = UDim2.fromOffset(0, HEADER_HEIGHT + TAPE_HEIGHT)
	body.Size = UDim2.new(1, 0, 1, -(HEADER_HEIGHT + TAPE_HEIGHT))
	body.BackgroundTransparency = 1
	body.Parent = frame
	return { frame = frame, header = header, title = title, close = close, body = body }
end

-- A 3D window on a dark plate, lit from the upper left like the hangar's work lamps. PartPreview fills it.
function Ui.view(parent: Instance): ViewportFrame
	local view = Instance.new("ViewportFrame")
	view.BackgroundColor3 = Ui.colors.ink
	view.BorderSizePixel = 0
	view.Ambient = Color3.fromRGB(170, 170, 170)
	view.LightColor = Color3.fromRGB(255, 244, 230)
	view.LightDirection = Vector3.new(-1, -1.5, -1)
	view.Parent = parent
	return view
end

-- A grid of shop cards that is as tall as its cards. As many fit on a line as the width allows, and at least two.
-- With `isEven`, it uses fewer columns if that fills every line.
function Ui.cards(parent: Instance, order: number, isEven: boolean?): Frame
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
		grid.Size = UDim2.new(1, 0, 0, layout.AbsoluteContentSize.Y / TvScale.of(grid))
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

-- One card for a grid from Ui.cards. The tag stays hidden until a screen gives it words.
function Ui.item(parent: Instance, order: number): Item
	local button = Instance.new("TextButton")
	button.BackgroundColor3 = Ui.colors.plate
	button.BorderSizePixel = 0
	button.Text = ""
	button.LayoutOrder = order
	button.ClipsDescendants = true
	Ui.stroke(button)
	local view = Ui.view(button)
	view.Position = UDim2.fromOffset(6, 9)
	view.Size = UDim2.new(1, -12, 0, ITEM_VIEW)
	local stripe = Instance.new("Frame")
	stripe.Size = UDim2.new(1, 0, 0, 3)
	stripe.BackgroundColor3 = Ui.colors.line
	stripe.BorderSizePixel = 0
	stripe.Parent = button
	local tag = Ui.label(button, "", 13, Ui.fonts.number)
	tag.AnchorPoint = Vector2.new(1, 0)
	tag.Position = UDim2.new(1, -6, 0, 9)
	tag.Size = UDim2.fromOffset(58, TAG_HEIGHT)
	tag.BackgroundTransparency = 0
	tag.BackgroundColor3 = Ui.colors.hazard
	tag.TextColor3 = Ui.colors.ink
	tag.TextWrapped = false
	tag.TextXAlignment = Enum.TextXAlignment.Center
	tag.Visible = false
	local name = Ui.label(button, "", 16, Ui.fonts.title)
	name.Position = UDim2.fromOffset(8, ITEM_VIEW + 13)
	name.Size = UDim2.new(1, -14, 0, 20)
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local detail = Ui.label(button, "", 13)
	detail.Position = UDim2.fromOffset(8, ITEM_VIEW + 33)
	detail.Size = UDim2.new(1, -14, 0, 16)
	detail.TextColor3 = Ui.colors.dim
	detail.TextWrapped = false
	detail.TextTruncate = Enum.TextTruncate.AtEnd
	local price = Ui.label(button, "", 15, Ui.fonts.number)
	price.AnchorPoint = Vector2.new(0, 1)
	price.Position = UDim2.fromScale(0, 1)
	price.Size = UDim2.new(1, 0, 0, 28)
	price.BackgroundTransparency = 0
	price.BackgroundColor3 = Ui.colors.ink
	price.TextColor3 = Ui.colors.scrap
	price.TextWrapped = false
	price.TextXAlignment = Enum.TextXAlignment.Center
	price.RichText = true
	button.Parent = parent
	return { button = button, stripe = stripe, view = view, tag = tag, name = name, detail = detail, price = price }
end

-- Keeps the 3D window of a card below its tag, so the tag never covers a tall part.
function Ui.clearTag(item: Item)
	item.view.Position = UDim2.fromOffset(6, 9 + TAG_HEIGHT)
	item.view.Size = UDim2.new(1, -12, 0, ITEM_VIEW - TAG_HEIGHT)
end

-- Shows a card as picked, or back to normal.
function Ui.pickItem(item: Item, picked: boolean)
	item.button.BackgroundColor3 = if picked then Color3.fromRGB(84, 52, 30) else Ui.colors.plate
	local stroke = item.button:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = if picked then Ui.colors.rust else Ui.colors.line
	end
end

-- One line with a name, a bar and a number, as wide as its parent.
function Ui.stat(parent: Instance, order: number): Stat
	local frame = Instance.new("Frame")
	frame.Size = UDim2.new(1, 0, 0, 20)
	frame.BackgroundTransparency = 1
	frame.LayoutOrder = order
	local name = Ui.label(frame, "", 13, Ui.fonts.strong)
	name.Size = UDim2.new(0, 84, 1, 0)
	name.TextColor3 = Ui.colors.dim
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local bar = Ui.bar(frame, Ui.colors.rust)
	bar.frame.AnchorPoint = Vector2.new(0, 0.5)
	bar.frame.Position = UDim2.new(0, 90, 0.5, 0)
	bar.frame.Size = UDim2.new(1, -156, 0, 8)
	local value = Ui.label(frame, "", 13, Ui.fonts.number)
	value.AnchorPoint = Vector2.new(1, 0)
	value.Position = UDim2.fromScale(1, 0)
	value.Size = UDim2.new(0, 60, 1, 0)
	value.TextWrapped = false
	value.TextXAlignment = Enum.TextXAlignment.Right
	frame.Parent = parent
	return { frame = frame, name = name, bar = bar, value = value }
end

-- A quick grow when something appears, so opening a window feels like a hatch, not a cut.
function Ui.pop(item: GuiObject)
	local found = item:FindFirstChild("Pop")
	local scale = if found and found:IsA("UIScale") then found else Instance.new("UIScale")
	scale.Name = "Pop"
	scale.Scale = 0.94
	scale.Parent = item
	TweenService:Create(scale, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 })
		:Play()
end

return Ui
