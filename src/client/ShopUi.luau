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
local BuyText = require(Shared:WaitForChild("BuyText"))
local Grades = require(Shared:WaitForChild("Grades"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local ScreenColors = require(Shared:WaitForChild("ScreenColors"))
local TextColor = require(Shared:WaitForChild("TextColor"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local UiText = require(Shared:WaitForChild("UiText"))
local BuyButton = require(script.Parent:WaitForChild("BuyButton"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("Ui"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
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
	stroke = Color3.fromHex(HEX.stroke),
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

-- A phone's frames have smaller letters and less room around them than a PC's.
local IS_PHONE = TvScale.isPhone()
local function pick(pc: number, phone: number): number
	return if IS_PHONE then phone else pc
end
ShopUi.pick = pick
ShopUi.text = Ui.text
ShopUi.tall = Ui.tall

-- The bar at the top of a window, and the tab row where it has a line of its own.
ShopUi.HEADER_HEIGHT = pick(52, 50)
ShopUi.TABS_HEIGHT = 46
ShopUi.CONTROL = Ui.CONTROL
-- How see-through a panel is, so the world stays visible behind it.
ShopUi.PANEL_FADE = 0.12
-- How much of the hangar shows behind a list of parts.
ShopUi.BACK_FADE = 0.4
-- A tab's height, the room at each side of its name, and the gap to the next.
local TAB_HEIGHT, TAB_ROOM, TAB_GAP = Ui.tall(34), pick(13, 9), pick(4, 3)
-- The letters of a tab, and of the key beside its name. The room around a row of tabs.
local TAB_TEXT, TAB_KEY, TAB_SIDES = pick(16, 13), 12, 0
-- How small tabs get where they don't fit, as a share of their size.
local TAB_LEAST = 0.75
-- The line under a window's heading, and the darker bottom edge of a button.
local RULE, LIP = 2, 3
-- The room above and below the text in a box of text, and how high a heading between groups is at least.
local CARD_ENDS, SECTION_HEIGHT = 10, 30
-- Every corner is this round at most. Dots, coins and switches ask for ROUND or more and stay circles.
local CORNER, ROUND = 2, 900
-- A card: how wide at least, the gap between two, and the most on a line of a phone.
local ITEM_WIDTH, ITEM_GAP, PHONE_COLUMNS = pick(220, 150), pick(10, 5), 4
-- Its strip with the grade, and its plate with the name, a line and the price. The picture takes what is left.
local ITEM_STRIP, ITEM_PLATE = pick(22, 20), pick(96, 74)
-- How tall the picture is in a list, as a share of the card's width.
local ITEM_ART = pick(0.81, 0.45)
-- The room at the sides of the plate, and from its top to the name, the second line and the price.
local PLATE_SIDE, NAME_TOP, DETAIL_TOP, PRICE_TOP = pick(8, 5), pick(4, 2), pick(29, 22), pick(55, 44)
-- The button with the price at a card's foot: how high it is, and its lower edge.
local PRICE_TALL, PRICE_LIP = pick(34, 25), pick(4, 3)
-- The nut in front of a price, as a share of its letters, how far they are behind it, and the gap after an old price.
local COIN_SHARE, COIN_GAP, OLD_GAP = 1.14, 5, 6
-- The red line through an old price: how steep it is, in degrees, and how far it sticks out at both ends.
local SLASH_TILT, SLASH_OUT = -20, 0
-- How much lower than the line beside it the smaller old price starts, so both stand on one line.
local OLD_DROP = 1
-- The player's Scrap in a heading: its letters, the nut, and the room at each side. Without the nut it says "SCRAP ",
-- which is this many times as wide as its letters are tall.
local SCRAP_TEXT, SCRAP_ICON, SCRAP_SIDE, SCRAP_WORD = pick(17, 14), pick(19, 14), pick(10, 6), 3.11
-- How long the shine takes to cross a card of the top grades, in seconds.
local SHINE_TIME = 2.8
-- A card's picture: how see-through the light behind the model and its rays are, how big the rays are as a share of its
-- width, and how much of the grade's color the plate below it has.
local SPOT_FADE, RAYS_FADE, RAYS_SIZE, PLATE_COLOR = 0.25, 0.78, 2, 0.42
-- The smallest and biggest that light gets, and how many seconds it takes from one to the other.
local SWELL_FROM, SWELL_TO, SWELL_TIME = 0.92, 1.12, 1.6
-- From grade 7, how far the grade's color glows into the picture and out of the card, in pixels.
local GLOW_IN, GLOW_OUT, GLOW_FADE = 18, 14, 0.47
-- Weapons lie on a diagonal, as on the RIVALS and Blade Ball cards, in degrees.
local WEAPON_TILT = -22
-- How much bigger than the picture the 3D window is, so the model fills it.
local VIEW_GROW = 0.24
-- How fast a picked thing turns by itself, in radians a second, and by hand, in radians a pixel.
local STAND_TURN, DRAG_TURN = 0.6, 0.01

-- The thin line around raised pieces, such as buttons.
local RAISED_LINE = Color3.fromHex(HEX.stroke)

ShopUi.gradeColor = Ui.gradeColor
ShopUi.list = Ui.list
ShopUi.fillRow = Ui.fillRow
ShopUi.textRoom = Ui.textRoom
ShopUi.textWidth = Ui.textWidth
ShopUi.fitText = Ui.fitText
ShopUi.hug = Ui.hug
ShopUi.pop = Ui.pop

-- A grade's color for words on a panel, light enough to read also with a white wall of the hangar behind the panel.
local BRIGHTEST = ShopUi.colors.steel:Lerp(Color3.new(1, 1, 1), ShopUi.PANEL_FADE):ToHex()
function ShopUi.gradeText(grade: number): Color3
	return Color3.fromHex(TextColor.on(Grades.colors[grade], HEX.bone, BRIGHTEST))
end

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
	return Ui.stroke(item, color or ShopUi.colors.stroke, thickness or 2)
end

-- Room inside the edges. A button's bottom edge can't reach through that room, so it goes.
function ShopUi.pad(item: GuiObject, sides: number, ends: number?)
	ShopUi.flat(item)
	Ui.pad(item, sides, ends)
end

-- A soft dark shadow around the letters, for text that floats over the world.
function ShopUi.outline(label: TextLabel | TextButton)
	for _, look in { { drop = 1, blur = 3 }, { drop = 0, blur = 2 } } do
		local shadow = Instance.new("UIShadow")
		shadow.Mode = Enum.ApplyShadowMode.Text
		shadow.Color = Color3.new()
		shadow.Transparency = 0
		shadow.Offset = UDim2.fromOffset(0, look.drop)
		shadow.BlurRadius = UDim.new(0, look.blur)
		shadow.Parent = label
	end
end

-- A glow in `color` that reaches `reach` pixels into an item or out of it. Calling it again changes the color, and
-- without a color the glow goes.
function ShopUi.glow(item: GuiObject, color: Color3?, reach: number, isInside: boolean, fadeBy: number?)
	local name = if isInside then "GlowIn" else "GlowOut"
	local found = item:FindFirstChild(name)
	if not color then
		if found then
			found:Destroy()
		end
		return
	end
	local shadow = if found and found:IsA("UIShadow") then found else Instance.new("UIShadow")
	shadow.Name = name
	shadow.Inset = isInside
	shadow.ShowBehindParent = false
	shadow.Offset = UDim2.new()
	shadow.BlurRadius = UDim.new(0, reach)
	shadow.Color = color
	shadow.Transparency = fadeBy or 0
	shadow.Parent = item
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
function ShopUi.fade(item: GuiObject, top: Color3, bottom: Color3, angle: number?): UIGradient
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

-- Puts a dark plate behind words that float over the hangar, whose busy walls make them hard to read. With `fits` the
-- plate is only as wide as the words, and the label's position is the edge that its anchor names.
function ShopUi.plate(label: TextLabel, fits: boolean?)
	label.BackgroundColor3 = ShopUi.colors.steel
	label.BackgroundTransparency = ShopUi.PANEL_FADE
	ShopUi.pad(label, 8, 0)
	if fits then
		label.TextWrapped = false
		label.AutomaticSize = Enum.AutomaticSize.X
		label.Size = UDim2.new(0, 0, label.Size.Y.Scale, label.Size.Y.Offset)
	end
end

-- The name of a part, a crate or a look at the top of its page, as rich text: heavy capitals, 24 pixels high on a PC.
function ShopUi.headline(name: string, hex: string?): string
	local raised =
		`<font face="Oswald" weight="600" size="{ShopUi.text(24)}">{UiText.escape(string.upper(name))}</font>`
	return if hex then UiText.colored(raised, hex) else raised
end

-- What a part does, as rich text: one line, then its strength with a plus and its weakness with a minus.
function ShopUi.brief(id: string): string
	local does, good, bad = PartInfo.brief(id)
	local lines = { `<b>{UiText.escape(does)}</b>` }
	if good then
		table.insert(lines, UiText.colored(`+ {UiText.escape(good)}`, "8df0a0"))
	end
	if bad then
		table.insert(lines, UiText.colored(`– {UiText.escape(bad)}`, string.sub(HEX.short, 2)))
	end
	return table.concat(lines, "\n")
end

-- A white plate with the name of a key on it, as wide as the name and at least a square.
function ShopUi.key(parent: Instance, text: string, height: number): TextLabel
	local key = Ui.label(parent, text, 13, ShopUi.fonts.number)
	key.TextSize = height
	key.Size = UDim2.fromOffset(0, height)
	key.AutomaticSize = Enum.AutomaticSize.X
	local least = Instance.new("UISizeConstraint")
	least.MinSize = Vector2.new(height, height)
	least.Parent = key
	key.TextXAlignment = Enum.TextXAlignment.Center
	key.TextWrapped = false
	key.TextColor3 = ShopUi.colors.ink
	key.BackgroundTransparency = 0
	key.BackgroundColor3 = ShopUi.colors.bone
	Ui.pad(key, 4, 0)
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
	-- Only a quiet button has a line around it.
	local line = button:FindFirstChild("Line")
	if line and line:IsA("UIStroke") then
		line.Enabled = true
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
	button.TextSize = ShopUi.text(16)
	button.TextWrapped = true
	button.Text = text
	button.LayoutOrder = order or 0
	capitals(button)
	Ui.letters(button)
	ShopUi.corner(button, CORNER)
	ShopUi.stroke(button, RAISED_LINE).Name = "Line"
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
		stroke.Color = ShopUi.colors.stroke
		stroke.Thickness = 2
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
	local label = ShopUi.label(parent, text, 16, ShopUi.fonts.title)
	label.TextColor3 = ShopUi.colors.head
	capitals(label)
	-- One line high at least. A long heading takes more lines on a narrow phone.
	label.Size = UDim2.new(1, 0, 0, SECTION_HEIGHT)
	label.LayoutOrder = order
	-- Some headings float over the hangar, where letters need a plate behind them. Inside a panel it blends in.
	label.BackgroundColor3 = ShopUi.colors.steel
	label.BackgroundTransparency = ShopUi.PANEL_FADE
	Ui.pad(label, 8, 0)
	ShopUi.fitText(label, SECTION_HEIGHT)
	return label
end

function ShopUi.row(parent: Instance, order: number, valueWidth: number?): Row
	local row = Ui.row(parent, order, valueWidth)
	row.button.BackgroundColor3 = ShopUi.colors.plate
	ShopUi.corner(row.button, CORNER)
	local stroke = row.button:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = ShopUi.colors.stroke
		stroke.Thickness = 2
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
		stroke.Color = if picked then ShopUi.colors.head else ShopUi.colors.stroke
		stroke.Thickness = if picked then 3 else 2
	end
end

-- A thin line as wide as its parent, where the scrapyard look had hazard tape.
function ShopUi.tape(parent: Instance, height: number): Frame
	local tape = Instance.new("Frame")
	tape.Size = UDim2.new(1, 0, 0, height)
	tape.BackgroundColor3 = ShopUi.colors.stroke
	tape.BorderSizePixel = 0
	tape.Parent = parent
	return tape
end

-- A box of text that is as tall as its words. The text reads color and bold tags, so run anything a player wrote
-- through UiText.escape first. Hide the box, not the label.
function ShopUi.card(parent: Instance, order: number): (TextLabel, Frame)
	local card = ShopUi.panel(parent)
	card.BackgroundColor3 = ShopUi.colors.well
	card.LayoutOrder = order
	ShopUi.pad(card, 12, CARD_ENDS)
	local label = ShopUi.label(card, "", 15)
	label.Size = UDim2.new(1, 0, 0, 20)
	label.RichText = true
	label.TextYAlignment = Enum.TextYAlignment.Top
	ShopUi.fitText(label)
	Ui.hugText(card, label, CARD_ENDS)
	return label, card
end

-- A grid of buttons to choose between, `perRow` to a line. Returns the box to put `count` of them in.
ShopUi.grid = Ui.grid

-- What a tab says, with the key that opens it in smaller letters. In rich text, which `capitals` leaves alone.
local function tabText(name: string, key: string?): string
	local raised = string.upper(name)
	return if key then `{raised}  <font size="{ShopUi.text(TAB_KEY)}" transparency="0.3">[{key}]</font>` else raised
end

-- A set width from the name's length: a dot sticking out would make an automatic width grow.
local function tabWidth(name: string, key: string?): number
	return 2 * TAB_ROOM + TextPx.capitals(name, TAB_TEXT) + if key then 2 * TAB_KEY else 0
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
	Ui.pad(row, TAB_SIDES, 0)
	local layout = Ui.list(row, TAB_GAP, true)
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	row.Parent = parent
	local buttons: { [string]: TextButton } = {}
	for index, name in names do
		local tab = ShopUi.button(row, "", index)
		tab.Name = name
		tab.RichText = true
		tab.Text = tabText(name)
		tab.Size = UDim2.fromOffset(tabWidth(name), TAB_HEIGHT)
		tab.TextSize = ShopUi.text(TAB_TEXT, TAB_TEXT)
		tab.TextWrapped = false
		-- Roblox's own darker color can stay on after the pointer left, which turned the white tab grey in Studio. The
		-- flip already shows what the player is on.
		tab.AutoButtonColor = false
		tab:AddTag(HoverFlip.PRESSABLE)
		-- The red dot for something new, on the tab's top right corner.
		local dot = Instance.new("Frame")
		dot.Name = "New"
		dot.AnchorPoint = Vector2.new(0.5, 0.5)
		-- A tall tab nearly fills its row, which would cut a dot that stands out above it.
		dot.Position = UDim2.new(1, -1, 0, if TAB_HEIGHT > 34 then 4 else 1)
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

-- The width that a row of these tabs needs with letters of their full size.
function ShopUi.wholeTabs(names: { string }): number
	local needed = 2 * TAB_SIDES + (#names - 1) * TAB_GAP
	for _, name in names do
		needed += tabWidth(name)
	end
	return needed
end

-- Makes the tabs smaller, letters too, where the ones that show don't fit side by side into `width`. With `keys`, each
-- one also names the key that opens it, unless there is no room for that.
function ShopUi.fitTabs(buttons: { [string]: TextButton }, width: number, keys: { [string]: string }?)
	local room, bare, whole = width - 2 * TAB_SIDES + TAB_GAP, 0, 0
	for name, tab in buttons do
		if tab.Visible then
			room -= TAB_GAP
			bare += tabWidth(name)
			whole += tabWidth(name, if keys then keys[name] else nil)
		end
	end
	local shown = if keys and whole <= room then keys else nil
	local share = math.clamp(room / bare, TAB_LEAST, 1)
	for name, tab in buttons do
		local key = if shown then shown[name] else nil
		tab.Size = UDim2.fromOffset(math.floor(tabWidth(name, key) * share), TAB_HEIGHT)
		tab.TextSize = math.floor(ShopUi.text(TAB_TEXT, TAB_TEXT) * share)
		tab.Text = tabText(name, key)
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
	header.BackgroundTransparency = 0
	ShopUi.fade(header, ShopUi.colors.base, ShopUi.colors.base).Transparency = NumberSequence.new(0.05, 0.2)
	header.Parent = frame
	local rule = ShopUi.tape(header, RULE)
	rule.AnchorPoint = Vector2.new(0, 1)
	rule.Position = UDim2.fromScale(0, 1)
	local title = ShopUi.label(header, name, 24, ShopUi.fonts.title)
	title.TextSize = ShopUi.text(24, 16)
	title.TextColor3 = ShopUi.colors.head
	capitals(title)
	title.Position = UDim2.fromOffset(pick(16, 8), 0)
	-- Room for the close button.
	title.Size = UDim2.new(1, -pick(96, 88), 1, -RULE)
	title.TextWrapped = false
	title.TextTruncate = Enum.TextTruncate.AtEnd
	local close = ShopUi.button(header, "CLOSE")
	close.AnchorPoint = Vector2.new(1, 0.5)
	close.Position = UDim2.new(1, -pick(16, 8), 0.5, -RULE / 2)
	close.TextSize = ShopUi.text(15, 13)
	local function shape()
		local isBack = close.Text == "BACK"
		close.Size = UDim2.fromOffset(if isBack then 72 else 44, Ui.tall(34))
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

-- The gold nut that stands for Scrap, or nothing until it is uploaded.
local function nut(parent: Instance, size: number): ImageLabel?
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

-- About how wide the panel of `ShopUi.scrapPill` is with this amount. The nut is narrower than the word.
function ShopUi.scrapWidth(amount: number): number
	local before = if UiImages.icon("Scrap") then SCRAP_ICON + COIN_GAP else SCRAP_WORD * SCRAP_TEXT
	return 2 * SCRAP_SIDE + math.ceil(before) + TextPx.number(UiText.number(amount), SCRAP_TEXT)
end

-- A small panel with the nut and the player's Scrap. Call `show` with the amount.
function ShopUi.scrapPill(parent: Instance): (TextLabel, (amount: number) -> ())
	local pill = ShopUi.label(parent, "", 17, ShopUi.fonts.number)
	pill.TextSize = ShopUi.text(SCRAP_TEXT, SCRAP_TEXT)
	pill.BackgroundTransparency = ShopUi.PANEL_FADE
	pill.BackgroundColor3 = ShopUi.colors.steel
	pill.TextColor3 = ShopUi.colors.scrap
	pill.TextWrapped = false
	pill.AutomaticSize = Enum.AutomaticSize.X
	local icon = nut(pill, SCRAP_ICON)
	local room = Instance.new("UIPadding")
	room.PaddingLeft = UDim.new(0, SCRAP_SIDE + if icon then SCRAP_ICON + COIN_GAP else 0)
	room.PaddingRight = UDim.new(0, SCRAP_SIDE)
	room.Parent = pill
	if icon then
		icon.Position = UDim2.new(0, -SCRAP_ICON - COIN_GAP, 0.5, 0)
	end
	ShopUi.corner(pill, CORNER)
	ShopUi.stroke(pill)
	return pill,
		function(amount: number)
			pill.Text = if icon then UiText.number(amount) else `SCRAP {UiText.number(amount)}`
		end
end

-- A 3D window with no background of its own, so the color behind it shows. PartPreview fills it.
function ShopUi.view(parent: Instance): ViewportFrame
	local view = Ui.view(parent)
	view.BackgroundTransparency = 1
	return view
end

-- Makes the cells of `layout` fill the whole width of `grid`. `tall` gives their height. The cells and the gaps are
-- shares of the width that come to whole real pixels, so on a scaled screen too the last one stays on its line.
function ShopUi.fill(
	grid: GuiObject,
	layout: UIGridLayout,
	columns: number,
	gap: number,
	tall: (wide: number) -> number
)
	local wide, between = GridFit.shares(grid.AbsoluteSize.X, columns, gap * TvScale.now())
	layout.CellPadding = UDim2.new(between, 0, 0, gap)
	layout.CellSize = UDim2.new(wide, 0, 0, tall(wide * TvScale.size(grid).X))
end

-- A grid of shop cards that is as tall as its cards. As many fit on a line as the width allows, and at least two.
-- With `isEven`, it uses fewer columns if that fills every line.
function ShopUi.cards(parent: Instance, order: number, isEven: boolean?, least: number?, art: number?): Frame
	local grid = Instance.new("Frame")
	grid.Size = UDim2.new(1, 0, 0, ITEM_STRIP + ITEM_PLATE)
	grid.BackgroundTransparency = 1
	grid.LayoutOrder = order
	local layout = Instance.new("UIGridLayout")
	layout.CellPadding = UDim2.fromOffset(ITEM_GAP, ITEM_GAP)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = grid
	local function fit()
		local width = TvScale.size(grid).X
		local columns = GridFit.columns(width, least or ITEM_WIDTH, ITEM_GAP)
		if IS_PHONE then
			columns = math.min(columns, PHONE_COLUMNS)
		end
		if isEven then
			local count = 0
			for _, card in grid:GetChildren() do
				count += if card:IsA("GuiObject") and card.Visible then 1 else 0
			end
			columns = if count > 0 then GridFit.even(count, columns) else columns
		end
		ShopUi.fill(grid, layout, columns, ITEM_GAP, function(wide)
			return ITEM_STRIP + math.floor(wide * (art or ITEM_ART)) + ITEM_PLATE
		end)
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

-- The ribbon across a card's corner for a deal: the size of its square, its letters, and how far the middle of its
-- words is from the picture's top and right edge.
local RIBBON, RIBBON_TEXT, RIBBON_AT = pick(74, 52), pick(18, 13), pick(28.4, 20)
ShopUi.RIBBON = RIBBON
-- Where on the square's diagonal the ribbon's shadow and the ribbon start, and where it ends, as shares.
local RIBBON_SHADOW, RIBBON_FROM, RIBBON_TO = 0.477, 0.503, 0.73

-- A tag in a picture's corner, such as "-30%" or "x3". Hidden until a screen gives it words. A deal gets a green ribbon
-- across the corner, and anything else is a white tag: see `dealTag` and `countTag`.
-- `top` is where the picture starts on its card, in pixels.
function ShopUi.tag(parent: Instance, top: number): TextLabel
	-- The ribbon is a square that shows only a band across it, so nothing of it sticks out of the card.
	local band = Instance.new("Frame")
	band.Name = "Ribbon"
	band.AnchorPoint = Vector2.new(1, 0)
	band.Position = UDim2.new(1, 0, 0, top)
	band.Size = UDim2.fromOffset(RIBBON, RIBBON)
	band.BackgroundColor3 = Color3.new(1, 1, 1)
	band.BorderSizePixel = 0
	band.ZIndex = 3
	band.Visible = false
	local cut = Instance.new("UIGradient")
	cut.Rotation = -45
	cut.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.new()),
		ColorSequenceKeypoint.new(RIBBON_FROM - 0.001, Color3.new()),
		ColorSequenceKeypoint.new(RIBBON_FROM, ShopUi.colors.sell),
		ColorSequenceKeypoint.new(RIBBON_TO, ShopUi.colors.sell),
		ColorSequenceKeypoint.new(RIBBON_TO + 0.001, Color3.new()),
		ColorSequenceKeypoint.new(1, Color3.new()),
	})
	cut.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(RIBBON_SHADOW, 1),
		NumberSequenceKeypoint.new(RIBBON_SHADOW + 0.001, 0),
		NumberSequenceKeypoint.new(RIBBON_TO + 0.026, 0),
		NumberSequenceKeypoint.new(RIBBON_TO + 0.027, 1),
		NumberSequenceKeypoint.new(1, 1),
	})
	cut.Parent = band
	band.Parent = parent
	local label = ShopUi.label(parent, "", RIBBON_TEXT, ShopUi.fonts.title)
	label.Name = "Tag"
	label:SetAttribute("Top", top)
	label.TextSize = ShopUi.text(RIBBON_TEXT, RIBBON_TEXT)
	label.TextWrapped = false
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.ZIndex = 4
	label.Visible = false
	local function showBand()
		band.Visible = label.Visible and label.Rotation ~= 0
	end
	label:GetPropertyChangedSignal("Visible"):Connect(showBand)
	label:GetPropertyChangedSignal("Rotation"):Connect(showBand)
	ShopUi.dealTag(label)
	return label
end

local function tagTop(label: TextLabel): number
	local top = label:GetAttribute("Top")
	return if typeof(top) == "number" then top else 0
end

-- Makes a card's tag a white one, for a count such as "x3" or for something that isn't for sale, such as "SOLD OUT".
function ShopUi.countTag(label: TextLabel)
	label.Rotation = 0
	label.AnchorPoint = Vector2.new(1, 0)
	label.Position = UDim2.new(1, 0, 0, tagTop(label))
	label.Size = UDim2.fromOffset(
		TextPx.capitals(label.Text, RIBBON_TEXT) + 2 * PLATE_SIDE,
		ShopUi.text(RIBBON_TEXT, RIBBON_TEXT) + 2
	)
	label.BackgroundTransparency = 0
	label.BackgroundColor3 = ShopUi.colors.on
	label.TextColor3 = ShopUi.colors.ink
end

-- Makes a card's tag the green ribbon of a deal, such as "-30%".
function ShopUi.dealTag(label: TextLabel)
	label.Rotation = 45
	label.AnchorPoint = Vector2.new(0.5, 0.5)
	label.Position = UDim2.new(1, -RIBBON_AT, 0, tagTop(label) + RIBBON_AT)
	label.Size = UDim2.fromOffset(RIBBON, ShopUi.text(RIBBON_TEXT, RIBBON_TEXT))
	label.BackgroundTransparency = 1
	label.TextColor3 = ShopUi.colors.head
end

-- The same deal as a flat green tag, for a card too low for the ribbon.
function ShopUi.flatDealTag(label: TextLabel)
	ShopUi.countTag(label)
	ShopUi.dealPlate(label)
end

-- A plain plate in the green that sells, for the words of a deal, and a white one for words that sell nothing.
function ShopUi.dealPlate(label: TextLabel)
	label.BackgroundColor3, label.TextColor3 = ShopUi.colors.sell, ShopUi.colors.head
end

function ShopUi.countPlate(label: TextLabel)
	label.BackgroundColor3, label.TextColor3 = ShopUi.colors.on, ShopUi.colors.ink
end

-- Where the light behind a model is, and how big, as shares of the picture.
local SPOT_AT, SPOT_SIZE = UDim2.fromScale(0.5, 0.6), UDim2.fromScale(0.9, 0.825)

-- A soft oval light: bright in the middle and gone at its edges.
local function oval(parent: Instance, name: string): Frame
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.BorderSizePixel = 0
	local soft = Instance.new("UIGradient")
	soft.Type = Enum.GradientType.Elliptical
	soft.Transparency = NumberSequence.new(0, 1)
	soft.Parent = frame
	frame.Parent = parent
	return frame
end

-- Puts the layers into a card's picture, back to front: the light behind the model and the thin edge. `paintArt`
-- colors them. The 3D window goes on top of these.
function ShopUi.art(art: Frame)
	art.ClipsDescendants = true
	local spot = oval(art, "Spot")
	spot.Position = SPOT_AT
	spot.Size = SPOT_SIZE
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
	ShopUi.stroke(edge, nil, 1)
	edge.Parent = art
end

-- Colors a picture made with `art` in `color`, louder for a higher `tier` (see `tier`). From grade 7 it also glows.
function ShopUi.paintArt(art: Frame, color: Color3, tier: number)
	art.BackgroundTransparency = 0
	-- The whole picture in the grade's color, light in its middle, with rays behind the model.
	ShopUi.fade(art, color:Lerp(Color3.new(1, 1, 1), 0.12), color:Lerp(Color3.new(), 0.45))
	if not art:FindFirstChild("Rays") then
		local rays = Instance.new("ImageLabel")
		rays.Name = "Rays"
		rays.BackgroundTransparency = 1
		rays.AnchorPoint = Vector2.new(0.5, 0.5)
		rays.Position = UDim2.fromScale(0.5, 0.5)
		rays.Size = UDim2.fromScale(RAYS_SIZE, RAYS_SIZE)
		rays.SizeConstraint = Enum.SizeConstraint.RelativeXX
		rays.Image = UiImages.icon("OfferRays") or ""
		rays.ImageTransparency = RAYS_FADE
		rays.Parent = art
	end
	ShopUi.glow(art, if tier >= 2 then color else nil, GLOW_IN, true)
	local spot = art:FindFirstChild("Spot")
	if spot and spot:IsA("Frame") then
		spot.BackgroundColor3 = color:Lerp(Color3.new(1, 1, 1), 0.6)
		spot.BackgroundTransparency = SPOT_FADE
	end
	local edge = art:FindFirstChild("Edge")
	local stroke = edge and edge:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = color
	end
end

-- Lets a mouse or a finger turn what a view shows. `turn` gets how far each drag goes, in radians. Returns a function that
-- says whether the view is being dragged right now.
function ShopUi.drag(view: GuiObject, turn: (by: number) -> ()): () -> boolean
	-- Dragging it must not turn the camera.
	view.Active = true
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
			turn((lastX - input.Position.X) * DRAG_TURN)
			lastX = input.Position.X
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input == held then
			held = nil
		end
	end)
	return function()
		return held ~= nil
	end
end

-- A picked thing's place on a page: it stands in the world itself, with no box, over a glow of its grade's color.
-- It turns slowly by itself, unless the player asked for less motion, and a drag turns it by hand. Call `turn` every frame while it shows.
-- A pilot shows their face instead: `aim` points the camera at one, and only a controller, which can't drag, turns it.
function ShopUi.stand(parent: Instance, aim: ((view: ViewportFrame, turn: number) -> ())?): Stand
	local floor = oval(parent, "Floor")
	floor.Position = UDim2.fromScale(0.5, 0.82)
	floor.Size = UDim2.fromScale(0.8, 0.16)
	floor.BackgroundTransparency = 0.45
	local view = ShopUi.view(parent)
	view.Size = UDim2.new(1, 0, 1, -48)
	local hint = ShopUi.label(parent, "Drag to turn", 13)
	hint.AnchorPoint = Vector2.new(0.5, 1)
	hint.Position = UDim2.new(0.5, 0, 1, -14)
	hint.Size = UDim2.fromOffset(0, ShopUi.pick(26, 22))
	ShopUi.plate(hint, true)
	-- A controller can't drag.
	KeyNames.follow(hint, function()
		hint.Visible = not KeyNames.onPad()
	end)
	local angle = if aim then 0 else PartPreview.TURN
	local isHeld = ShopUi.drag(view, function(by)
		angle += by
	end)
	return {
		view = view,
		paint = function(color: Color3)
			floor.BackgroundColor3 = color
		end,
		turn = function(step: number)
			if not isHeld() and not GuiService.ReducedMotionEnabled and (not aim or KeyNames.onPad()) then
				angle += step * STAND_TURN
			end
			if aim then
				aim(view, angle)
			else
				PartPreview.aim(view, angle)
			end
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
	HoverFlip.add(button, ITEM_PLATE)
	local strip = ShopUi.label(button, "", 13, ShopUi.fonts.title)
	strip.Name = "Grade"
	strip.TextSize = ShopUi.text(13, 13)
	strip.Size = UDim2.new(1, 0, 0, ITEM_STRIP)
	strip.BackgroundTransparency = 0
	strip.BackgroundColor3 = ShopUi.colors.line
	strip.TextColor3 = ShopUi.colors.on
	strip.TextWrapped = false
	capitals(strip)
	Ui.pad(strip, 7, 0)
	-- The picture's background. Screens used to color a thin stripe here, so it keeps that name.
	local stripe = Instance.new("Frame")
	stripe.Name = "Art"
	stripe.Position = UDim2.fromOffset(0, ITEM_STRIP)
	stripe.Size = UDim2.new(1, 0, 1, -ITEM_STRIP - ITEM_PLATE)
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
	-- Black lines between the strip, the picture and the plate.
	for _, seamAt in { UDim2.fromOffset(0, ITEM_STRIP - 2), UDim2.new(0, 0, 1, -ITEM_PLATE) } do
		local seam = Instance.new("Frame")
		seam.Name = "Seam"
		seam.Position = seamAt
		seam.Size = UDim2.new(1, 0, 0, 2)
		seam.BackgroundColor3 = ShopUi.colors.stroke
		seam.BorderSizePixel = 0
		seam.ZIndex = 4
		seam.Parent = button
	end
	local corner = ShopUi.tag(button, ITEM_STRIP)
	local function line(top: number, letters: number, phone: number, font: Font): TextLabel
		local label = ShopUi.label(button, "", letters, font)
		label.TextSize = ShopUi.text(letters, phone)
		label.Position = UDim2.new(0, PLATE_SIDE, 1, top - ITEM_PLATE)
		label.Size = UDim2.new(1, -2 * PLATE_SIDE, 0, label.TextSize)
		label.TextWrapped = false
		label.TextTruncate = Enum.TextTruncate.AtEnd
		return label
	end
	local name = line(NAME_TOP, 15, 13, ShopUi.fonts.title)
	capitals(name)
	local detail = line(DETAIL_TOP, 14, 14, ShopUi.fonts.strong)
	detail.TextColor3 = ShopUi.colors.bone
	local price = line(PRICE_TOP, 14, 11, ShopUi.fonts.number)
	price.TextColor3 = ShopUi.colors.scrap
	price.RichText = true
	price.Name = "Price"
	-- The price stands on a button of its own, green while the player can pay it.
	local plate = Instance.new("Frame")
	plate.Name = "PricePlate"
	plate.Position = UDim2.new(0, PLATE_SIDE, 1, PRICE_TOP - ITEM_PLATE)
	plate.Size = UDim2.new(1, -2 * PLATE_SIDE, 0, PRICE_TALL)
	plate.BorderSizePixel = 0
	plate.Visible = false
	ShopUi.corner(plate, CORNER)
	ShopUi.stroke(plate)
	local top = Instance.new("Frame")
	top.Name = "Top"
	top.Size = UDim2.new(1, 0, 1, -PRICE_LIP)
	top.BorderSizePixel = 0
	ShopUi.corner(top, CORNER)
	top.Parent = plate
	plate.Parent = button
	price.AnchorPoint = Vector2.new(0.5, 0.5)
	price.ZIndex = 2
	-- Smaller and dimmer than the price on the button, so it isn't read as the price.
	local was = line(DETAIL_TOP + OLD_DROP, 14, 13, ShopUi.fonts.number)
	was.Name = "Was"
	was.RichText = true
	was.TextXAlignment = Enum.TextXAlignment.Right
	was.TextColor3 = ShopUi.colors.dim
	button.Parent = parent
	return { button = button, stripe = stripe, view = view, tag = corner, name = name, detail = detail, price = price }
end

-- Colors a card by its grade, louder the higher it is: see `tier`. `muted` greys it out, for one that can't be had.
function ShopUi.grade(item: Item, grade: number, muted: boolean?)
	local color = if muted then ShopUi.colors.dim else ShopUi.gradeColor(grade)
	local tier = if muted then 0 else ShopUi.tier(grade)
	local art = item.stripe
	ShopUi.paintArt(art, color, tier)
	-- The plate with the words has the grade's color too, dark enough for white letters.
	item.button.BackgroundColor3 = ShopUi.colors.steel:Lerp(color, PLATE_COLOR)
	item.button.BackgroundTransparency = 0
	-- From grade 7, the edge of the card glows in its color.
	local edge = item.button:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Color = ShopUi.colors.stroke
		edge.Thickness = 3
		item.button:SetAttribute("Edge", edge.Color)
	end
	ShopUi.glow(item.button, if tier >= 2 then color else nil, GLOW_OUT, false, GLOW_FADE)
	local strip = item.button:FindFirstChild("Grade")
	if strip and strip:IsA("TextLabel") then
		strip.BackgroundColor3 = color
		strip.Text = Grades.shown[grade] or ""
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

-- Crosses out the number in a label with a red line, or takes the line off again. The letters' own black edge swallows the
-- thin line of <s>, and an old price without one reads as a second price.
local function cross(label: TextLabel, price: number?)
	local slash = label:FindFirstChild("Slash")
	if not price then
		if slash then
			slash:Destroy()
		end
		return
	end
	local line = if slash and slash:IsA("Frame") then slash else Instance.new("Frame")
	line.Name = "Slash"
	line.BackgroundColor3 = ShopUi.colors.bad
	line.BorderSizePixel = 0
	line.Rotation = SLASH_TILT
	local isRight = label.TextXAlignment == Enum.TextXAlignment.Right
	local side = if isRight then 1 else 0
	line.AnchorPoint = Vector2.new(side, 0.5)
	line.Position = UDim2.new(side, if isRight then SLASH_OUT else -SLASH_OUT, 0.5, 0)
	local wide = TextPx.number(UiText.number(price), label.TextSize / TextPx.LINE)
	line.Size = UDim2.fromOffset(wide + 2 * SLASH_OUT, 2)
	line.ZIndex = label.ZIndex + 1
	line.Parent = label
end

-- Writes a price, such as "14,400 SCRAP", with a nut instead of the word, and one in Robux in white with Roblox's own
-- icon. A crate can have both, with the Scrap first. `old` is the price it had before a deal. A price the player can't
-- pay yet turns red and gets a lock, for who can't see the red. Anything that is no price stays as it is written.
function ShopUi.writePrice(label: TextLabel, text: string, canPay: boolean?, old: number?)
	local offer = BuyText.read(text)
	local isRobux = offer ~= nil and offer.currency == "Robux" and offer.words == ""
	-- What a crate says after the number, where a nut can stand before it instead.
	local both = string.gsub(text, BuyText.SMALL_SCRAP, "")
	local isBoth = both ~= text
	local isScrap = isBoth or (offer ~= nil and offer.currency == "Scrap" and offer.words == "")
	local letters = label.TextSize / TextPx.LINE
	local was = label:FindFirstChild("Old")
	local icon = label:FindFirstChild("Coin")
	local left = 0
	if old then
		local crossed = if was and was:IsA("TextLabel") then was else ShopUi.label(label, "", nil, label.FontFace)
		crossed.Name = "Old"
		crossed.RichText = true
		crossed.TextWrapped = false
		crossed.TextSize = math.floor(label.TextSize * 0.93)
		crossed.TextColor3 = ShopUi.colors.dim
		crossed.Text = UiText.number(old)
		cross(crossed, old)
		left = TextPx.number(UiText.number(old), letters * 0.93) + OLD_GAP
	elseif was then
		was:Destroy()
	end
	local size = math.round(letters * COIN_SHARE)
	local coin = if icon and icon:IsA("ImageLabel") then icon elseif isScrap then nut(label, size) else nil
	if coin then
		coin.Visible = isScrap
		coin.Size = UDim2.fromOffset(size, size)
	end
	local room = label:FindFirstChildOfClass("UIPadding") or Instance.new("UIPadding")
	room.Parent = label
	local before = left + if coin and isScrap then size + COIN_GAP else 0
	room.PaddingLeft = UDim.new(0, before)
	if coin then
		coin.Position = UDim2.new(0, left - before, 0.5, 0)
	end
	local crossed = label:FindFirstChild("Old")
	if crossed and crossed:IsA("TextLabel") then
		crossed.Position = UDim2.fromOffset(-before, 0)
		crossed.Size = UDim2.new(0, left, 1, 0)
	end
	local shown = text
	if coin and isBoth then
		shown = both
	elseif offer and isRobux then
		shown = `{BuyText.ROBUX} {offer.price}`
	elseif offer and coin and isScrap then
		shown = offer.price
	end
	label.Text = if canPay == false then `{shown} 🔒` else shown
	label.TextColor3 = if canPay == false
		then ShopUi.colors.short
		elseif isRobux and not isBoth then ShopUi.colors.bone
		else ShopUi.colors.scrap
end

function ShopUi.setPrice(item: Item, text: string, canPay: boolean?, old: number?)
	local label = item.price
	-- A crate for Scrap or Robux has a button for each, so the one the player can pay stays green.
	local first, second = string.match(text, "^(.-</font></font>)  (.+)$")
	local robux = item.button:FindFirstChild("RobuxPlate")
	local isSplit = first ~= nil and second ~= nil
	local offer = BuyText.read(text)
	-- One price has the whole width, so it is bigger than each of two, and than words such as COMING SOON.
	label.TextSize = ShopUi.text(18, if offer and not isSplit then 15 else 13)
	if isSplit and not robux then
		local made = Instance.new("TextLabel")
		made.Name = "RobuxPlate"
		made.BorderSizePixel = 0
		made.RichText = true
		made.FontFace = ShopUi.fonts.number
		made.TextSize = label.TextSize
		made.TextColor3 = ShopUi.colors.head
		made.BackgroundColor3 = ShopUi.colors.sell
		made.Position = UDim2.new(0.5, 4, 1, PRICE_TOP - ITEM_PLATE)
		made.Size = UDim2.new(0.5, -4 - PLATE_SIDE, 0, PRICE_TALL - PRICE_LIP)
		ShopUi.corner(made, CORNER)
		ShopUi.stroke(made)
		Ui.letters(made)
		made.Parent = item.button
		robux = made
	end
	if robux and robux:IsA("TextLabel") then
		robux.Visible = isSplit
		robux.Text = second or ""
	end
	ShopUi.writePrice(label, if isSplit then `{string.match(first or "", "[%d,]+ ") or ""}SCRAP` else text, canPay)
	local isPrice = offer ~= nil
	local plate = item.button:FindFirstChild("PricePlate")
	local top = plate and plate:FindFirstChild("Top")
	if plate and plate:IsA("Frame") and top and top:IsA("Frame") then
		plate.Visible = isPrice
		plate.Size =
			UDim2.new(if isSplit then 0.5 else 1, if isSplit then -4 - PLATE_SIDE else -2 * PLATE_SIDE, 0, PRICE_TALL)
		local look = if canPay == false then ScreenColors.looks.Off else ScreenColors.looks.Hot
		top.BackgroundColor3 = Color3.fromHex(look.color)
		plate.BackgroundColor3 = if canPay == false then ShopUi.colors.steel else Color3.fromHex(look.lip)
	end
	label:SetAttribute(HoverFlip.STAYS, isPrice)
	-- Robux are white on the green. Scrap keeps its gold, so the two look different at a glance.
	if offer and offer.currency == "Robux" and canPay ~= false then
		label.TextColor3 = ShopUi.colors.head
	end
	-- The price stays in the middle of its button, with the nut beside it.
	label.TextTruncate = if isPrice then Enum.TextTruncate.None else Enum.TextTruncate.AtEnd
	label.AutomaticSize = if isPrice then Enum.AutomaticSize.X else Enum.AutomaticSize.None
	label.AnchorPoint = if isPrice then Vector2.new(0.5, 0.5) else Vector2.new(0, 0.5)
	label.Size = if isPrice
		then UDim2.fromOffset(0, label.TextSize)
		else UDim2.new(1, -2 * PLATE_SIDE, 0, label.TextSize)
	label.Position = UDim2.new(
		if isSplit then 0.25 elseif isPrice then 0.5 else 0,
		if isPrice then 0 else PLATE_SIDE,
		1,
		PRICE_TOP - ITEM_PLATE + (PRICE_TALL - PRICE_LIP) // 2
	)
	local was = item.button:FindFirstChild("Was")
	if was and was:IsA("TextLabel") then
		was.Text = if old then UiText.number(old) else ""
		cross(was, old)
	end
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
			else ShopUi.colors.stroke
		edge.Thickness = 3
	end
end

function ShopUi.stat(parent: Instance, order: number): Stat
	local stat = Ui.stat(parent, order)
	stat.frame.Size = UDim2.new(1, 0, 0, ShopUi.text(13, 11) + 2)
	stat.name.FontFace = ShopUi.fonts.strong
	stat.name.TextColor3 = ShopUi.colors.dim
	stat.value.FontFace = ShopUi.fonts.number
	stat.value.TextColor3 = ShopUi.colors.bone
	stat.bar.frame.BackgroundColor3 = ShopUi.colors.well
	local stroke = stat.bar.frame:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = ShopUi.colors.stroke
		stroke.Thickness = 2
	end
	return stat
end

return ShopUi
