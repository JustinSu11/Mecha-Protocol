--!strict
-- The builder's screen, as in the two builder frames of the design: a bar with the tools across the very top, the mech's
-- numbers, the quick slots, and a part list like Robocraft's inventory. It only draws what the builder tells it and
-- reports what was pressed.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Brackets = require(Shared:WaitForChild("Brackets"))
local BuilderLayout = require(Shared:WaitForChild("BuilderLayout"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local BuildSummary = require(Shared:WaitForChild("BuildSummary"))
local FirstBuild = require(Shared:WaitForChild("FirstBuild"))
local Grades = require(Shared:WaitForChild("Grades"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local HudText = require(Shared:WaitForChild("HudText"))
local Inventory = require(Shared:WaitForChild("Inventory"))
local PadBuild = require(Shared:WaitForChild("PadBuild"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local StatBars = require(Shared:WaitForChild("StatBars"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local UiText = require(Shared:WaitForChild("UiText"))
local BlockRow = require(script.Parent:WaitForChild("BlockRow"))
local CardFill = require(script.Parent:WaitForChild("CardFill"))
local CardPictures = require(script.Parent:WaitForChild("CardPictures"))
local FilterBar = require(script.Parent:WaitForChild("FilterBar"))
local KindColumn = require(script.Parent:WaitForChild("KindColumn"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartCard = require(script.Parent:WaitForChild("PartCard"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TipRing = require(script.Parent:WaitForChild("TipRing"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local HoverFlip = require(script.Parent:WaitForChild("HoverFlip"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local BuilderUi = {}

export type Tool = "Build" | "Remove" | "Paint"
export type Calls = {
	tool: (tool: Tool) -> (),
	mirror: () -> (),
	rotate: () -> (),
	undo: () -> (),
	redo: () -> (),
	center: () -> (),
	archive: () -> (),
	save: () -> (),
	exit: () -> (),
	-- Drives the draft in the yard.
	test: () -> (),
	-- Queues for a match, or leaves the queue.
	fight: () -> (),
	skipTips: () -> (),
	-- Puts the lists away, to build through the crosshair.
	build: () -> (),
	-- Where a controller starts while painting.
	paintStart: () -> GuiButton?,
	pick: (id: string) -> (),
	tab: (kind: Parts.Kind?) -> (),
	filter: (filter: Inventory.Filter) -> (),
	redraw: () -> (),
	-- A kind of body block, such as "Heavy".
	block: (name: string) -> (),
	drawer: (drawer: BuilderLayout.Drawer) -> (),
}
-- `left` is how many copies of each owned part aren't on the mech. `notes` are extra lines about the mech.
export type View = {
	tool: Tool,
	mirror: boolean,
	canUndo: boolean,
	canRedo: boolean,
	unsaved: boolean,
	saving: boolean,
	picked: string?,
	kind: Parts.Kind?,
	block: string,
	entries: { Inventory.Entry },
	choices: Inventory.Choices,
	slots: { string },
	left: { [string]: number },
	summary: BuildSummary.Summary,
	notes: { string },
}
export type Choice = { text: string, look: Ui.Look, run: () -> () }
export type Screen = {
	-- Everything on the screen is in this.
	root: Frame,
	-- Where the paint panel goes.
	paint: Frame,
	arrange: (layout: BuilderLayout.Layout) -> (),
	-- Takes the filter for a type off.
	dropType: () -> (),
	render: (view: View) -> (),
	hint: (text: string, isWarning: boolean) -> (),
	-- A new player's tip, and the part it means. Without a tip it goes away.
	tip: (tip: FirstBuild.Tip?, part: string?) -> (),
	-- What the match is doing, such as the time to the next one. FIGHT takes its place where players can queue.
	clock: (text: string, fight: HudText.BarFight?) -> (),
	covers: (at: Vector2) -> boolean,
	-- Whether a question is waiting for an answer, so the mouse must be free to give one.
	asking: () -> boolean,
	confirm: (question: string, choices: { Choice }) -> (),
	destroy: () -> (),
}

type Slot = { button: TextButton, art: Frame, view: ViewportFrame, count: TextLabel, outline: UIStroke }
type CheckRow = { stripe: Frame, name: TextLabel, text: TextLabel }

-- The button under the picked part that shows all its facts, before a thumb makes it higher.
local MORE_INFO = 34
-- Between two buttons, and around the crosshair, in pixels.
local BUTTON_GAP, CROSS = BuilderLayout.BUTTON_GAP, 26
-- The small panels at the right, on a computer and on a phone: the strip with its title, a number's line, its name's
-- and its value's width, its bar, the text, the picked part's name, the room inside and between the lines.
type Fit = {
	strip: number,
	line: number,
	name: number,
	value: number,
	bar: number,
	text: number,
	title: number,
	inset: number,
	gap: number,
}
local BIG: Fit = { strip = 20, line = 20, name = 80, value = 52, bar = 8, text = 13, title = 24, inset = 10, gap = 7 }
local SMALL: Fit = { strip = 17, line = 17, name = 54, value = 40, bar = 6, text = 11, title = 15, inset = 6, gap = 3 }
-- The tools on the bar, on a computer and on a phone: their letters, the room at each side of a name and between two.
type Bar = { text: number, side: number, save: number, gap: number, title: number, power: number, meter: number }
local BIG_BAR: Bar = { text = 15, side = 12, save = 16, gap = 8, title = 24, power = 13, meter = 7 }
local SMALL_BAR: Bar = { text = 12, side = 9, save = 9, gap = 5, title = 16, power = 11, meter = 5 }
-- The letters of the key beside a tool's name.
local KEY_TEXT = 11
-- The color of a part's number, where it has its own. The rest are white.
local STAT_COLORS: { [string]: Color3 } = { Damage = Ui.colors.bad, Range = Ui.colors.shield }
-- How see-through the track of the Power bar is, the colored bottom of a quick slot and an empty slot.
local TRACK_FADE, SLOT_TOP_FADE, SLOT_FADE, EMPTY_FADE = 0.4, 0.15, 0.47, 0.3
-- How much of a part's color the bottom of its quick slot has.
local SLOT_COLOR = 0.53
-- The bars of the mech's numbers never run out: each is half full at this much, and fills ever slower.
local HALF_HEALTH, HALF_SPEED, HALF_DAMAGE = 10000, 60, 300
-- The Power on the bar also says the bracket once it is this wide.
local WIDE_POWER = 190
-- What to press, and what it does, which can be something else with the paint tool. A controller's buttons are named after the one that is connected.
type KeyLine = { keys: string | { Enum.KeyCode }, words: string, painting: string? }
local KEYS: { KeyLine } = {
	{ keys = "W A S D", words = "Fly" },
	{ keys = "Space  Shift", words = "Up, down" },
	{ keys = "Click", words = "Place", painting = "Paint this part" },
	{ keys = "Right click", words = "Remove", painting = "Paint every part" },
	{ keys = "Scroll", words = "Turn the part" },
	{ keys = "F", words = "Pick this part" },
	-- The mouse steers the camera, so nobody can click EXIT before this.
	{ keys = "Q", words = "Parts, save, exit" },
}
local PAD = PadBuild.BUTTONS
local PAD_KEYS: { KeyLine } = {
	{ keys = "Left stick", words = "Fly" },
	{ keys = "Right stick", words = "Look" },
	{ keys = { PAD.up, PAD.down }, words = "Up, down" },
	{ keys = { PAD.place }, words = "Place", painting = "Paint this part" },
	{ keys = { PAD.remove }, words = "Remove", painting = "Paint every part" },
	{ keys = { PAD.turnBack, PAD.turn }, words = "Turn the part" },
	{ keys = { PAD.pick }, words = "Pick this part" },
	{ keys = { PAD.parts }, words = "Parts, save, exit" },
	{ keys = "D-pad ◀ ▶", words = "Quick slots" },
	{ keys = { PAD.mirror }, words = "Mirror" },
	{ keys = { PAD.undo }, words = "Undo" },
	{ keys = { PAD.paint }, words = "Paint" },
	{ keys = { PAD.center }, words = "Center the view" },
}
-- A line of the list of keys with the room under it, and the panel's edge, in pixels.
local KEY_ROW, KEY_EDGE = 25, 14
-- How wide the button is that puts a new player's tips away.
local TIP_SKIP = 64
local NUMBERS = { "HEALTH", "SHIELD", "WEIGHT", "CARRIES", "SPEED", "TURNING", "FIREPOWER" }
-- Which of them is the weight.
local WEIGHT = 3

local function place(item: GuiObject, rect: BuilderLayout.Rect?)
	item.Visible = rect ~= nil
	if rect then
		item.Position = UDim2.fromOffset(rect.x, rect.y)
		item.Size = UDim2.fromOffset(rect.w, rect.h)
	end
end

local function inside(item: GuiObject, at: Vector2): boolean
	local from, size = item.AbsolutePosition, item.AbsoluteSize
	return item.Visible and at.X >= from.X and at.X <= from.X + size.X and at.Y >= from.Y and at.Y <= from.Y + size.Y
end

-- A box whose buttons share its room evenly.
type Grid = { frame: Frame, fit: (rect: BuilderLayout.Rect?, perRow: number, rows: number) -> () }
local function buttonGrid(parent: Instance): Grid
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.Active = true
	frame.Parent = parent
	local grid = Instance.new("UIGridLayout")
	grid.CellPadding = UDim2.fromOffset(BUTTON_GAP, BUTTON_GAP)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = frame
	return {
		frame = frame,
		fit = function(rect: BuilderLayout.Rect?, perRow: number, rows: number)
			place(frame, rect)
			if rect then
				local wide, tall = GridFit.cell(rect.w, perRow, BUTTON_GAP), GridFit.cell(rect.h, rows, BUTTON_GAP)
				grid.CellSize = TvScale.cell(wide, tall)
			end
		end,
	}
end

-- A number with its bar in one of the small panels.
local function fitStat(stat: Ui.Stat, fit: Fit)
	local size = Ui.text(fit.text, if fit == SMALL then fit.text else nil)
	stat.frame.Size = UDim2.new(1, 0, 0, fit.line)
	stat.name.FontFace = Ui.fonts.title
	stat.name.Size = UDim2.new(0, fit.name, 1, 0)
	stat.name.TextSize = size
	stat.bar.frame.Position = UDim2.new(0, fit.name + 8, 0.5, 0)
	stat.bar.frame.Size = UDim2.new(1, -fit.name - fit.value - 16, 0, fit.bar)
	-- The track has no line around it.
	local edge = stat.bar.frame:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Enabled = false
	end
	stat.value.Size = UDim2.new(0, fit.value, 1, 0)
	stat.value.TextSize = size
end

-- The colored strip at the top of a small panel.
local function stripOf(parent: Instance, color: Color3): TextLabel
	local strip = Ui.label(parent, "", 13, Ui.fonts.title)
	strip.BackgroundTransparency = 0
	strip.BackgroundColor3 = color
	strip.TextColor3 = Ui.colors.ink
	strip.TextWrapped = false
	strip.TextTruncate = Enum.TextTruncate.AtEnd
	Ui.pad(strip, 7, 0)
	return strip
end

-- A tool on the bar, as wide as `toolWidth` says.
local function tool(parent: Instance, name: string, order: number): TextButton
	local button = Ui.button(parent, name, order)
	button.TextWrapped = false
	button.RichText = true
	return button
end

local function toolWidth(name: string, key: string?, text: number, side: number): number
	-- A key of one letter takes the room of two, and a longer name, such as "Hold R3", what it needs.
	local beside = if not key then 0 elseif #key == 1 then 2 * text else TextPx.capitals(`[{key}]`, KEY_TEXT) + text
	return 2 * side + TextPx.capitals(name, text) + beside
end

-- Buttons side by side in `rect`, each as wide as its name needs, against the left end or the right one. Where they don't
-- all fit they get narrower, and their letters with them. With `isFull` they share all of the room. A finger needs a
-- taller button than the bar has on a computer.
type Named = { button: TextButton, name: string, key: string?, side: number }
local function placeTools(
	items: { Named },
	rect: BuilderLayout.Rect,
	bar: Bar,
	isPhoneSize: boolean,
	fromRight: boolean,
	isFull: boolean
)
	local widths: { number } = {}
	local whole, keyless = (#items - 1) * bar.gap, (#items - 1) * bar.gap
	for _, item in items do
		whole += toolWidth(item.name, item.key, bar.text, item.side)
		keyless += toolWidth(item.name, nil, bar.text, item.side)
	end
	-- The keys go before the letters get smaller.
	local hasKeys = whole <= rect.w
	local share = math.min(1, rect.w / if hasKeys then whole else keyless)
	local total = 0
	for at, item in items do
		local key = if hasKeys then item.key else nil
		local width = math.floor(toolWidth(item.name, key, bar.text, item.side) * share)
		if isFull then
			width = (rect.w - (#items - 1) * bar.gap) // #items
		end
		widths[at] = width
		total += width + if at > 1 then bar.gap else 0
	end
	local x = if fromRight then rect.x + rect.w - total else rect.x
	local tall = Ui.tall(rect.h)
	for at, item in items do
		local button = item.button
		button.Position = UDim2.fromOffset(x, rect.y + (rect.h - tall) // 2)
		button.Size = UDim2.fromOffset(widths[at], tall)
		local letters = bar.text * share
		button.TextSize = Ui.text(letters, if isPhoneSize then letters else nil)
		button.Text = if hasKeys and item.key
			then `{item.name}  <font size="{Ui.text(KEY_TEXT, KEY_TEXT)}" transparency="0.3">[{item.key}]</font>`
			else item.name
		x += widths[at] + bar.gap
	end
end

-- Buttons report who pressed them and how often, which the builder doesn't need.
local function onPress(button: TextButton, run: () -> ())
	button.Activated:Connect(function()
		run()
	end)
end

function BuilderUi.new(gui: ScreenGui, calls: Calls): Screen
	local root = Instance.new("Frame")
	root.Name = "BuilderScreen"
	root.Size = UDim2.fromScale(1, 1)
	root.BackgroundTransparency = 1
	root.Parent = gui

	-- With the panels put away, the part goes where this points, the way Robocraft built.
	local crosshair = Instance.new("Frame")
	crosshair.Name = "Crosshair"
	crosshair.AnchorPoint = Vector2.new(0.5, 0.5)
	crosshair.Position = UDim2.fromScale(0.5, 0.5)
	crosshair.Size = UDim2.fromOffset(CROSS, CROSS)
	crosshair.BackgroundTransparency = 1
	crosshair.Visible = false
	crosshair.Parent = root
	for _, arm in { { 0.5, 0, 2, 9 }, { 0.5, 1, 2, 9 }, { 0, 0.5, 9, 2 }, { 1, 0.5, 9, 2 }, { 0.5, 0.5, 3, 3 } } do
		local tick = Instance.new("Frame")
		tick.AnchorPoint = Vector2.new(arm[1], arm[2])
		tick.Position = UDim2.fromScale(arm[1], arm[2])
		tick.Size = UDim2.fromOffset(arm[3], arm[4])
		tick.BackgroundColor3 = Ui.colors.bone
		tick.BorderSizePixel = 0
		tick.Parent = crosshair
		Ui.stroke(tick, Color3.new(0, 0, 0), 1)
	end

	-- The bar across the top.
	local bar = Instance.new("Frame")
	bar.Name = "Bar"
	bar.BorderSizePixel = 0
	bar.Active = true
	bar.Parent = root
	Ui.fade(bar, Ui.colors.base, Ui.colors.base).Transparency = NumberSequence.new(0.05, 0.2)
	local rule = Ui.tape(bar, 2)
	rule.AnchorPoint = Vector2.new(0, 1)
	rule.Position = UDim2.fromScale(0, 1)
	local heading = Ui.label(root, "BUILD", 24, Ui.fonts.title)
	heading.TextColor3 = Ui.colors.head
	heading.TextWrapped = false
	local more = buttonGrid(root)
	local partsButton = tool(root, "PARTS", 1)
	local paintButton = tool(root, "PAINT", 2)
	local mirrorButton = tool(root, "MIRROR", 3)
	local undoButton = tool(root, "UNDO", 4)
	local testButton = tool(root, "TEST", 5)
	local exitButton = tool(root, "EXIT", 6)
	local saveButton = tool(root, "SAVE", 7)
	local fightButton = tool(root, "FIGHT", 8)
	fightButton.Name = "Fight"
	fightButton.Visible = false
	local removeButton = tool(more.frame, "REMOVE", 1)
	local rotateButton = tool(more.frame, "ROTATE", 2)
	local redoButton = tool(more.frame, "REDO", 3)
	local centerButton = tool(more.frame, "CENTER", 4)
	local archiveButton = tool(more.frame, "ARCHIVE", 5)
	-- The key of each button, on a computer.
	local keyed: { [TextButton]: { name: string, key: string } } = {
		[partsButton] = { name = "PARTS", key = "Q" },
		[paintButton] = { name = "PAINT", key = "P" },
		[mirrorButton] = { name = "MIRROR", key = "M" },
		[undoButton] = { name = "UNDO", key = "Z" },
		[removeButton] = { name = "REMOVE", key = "X" },
		[rotateButton] = { name = "ROTATE", key = "R" },
		[redoButton] = { name = "REDO", key = "Y" },
		[centerButton] = { name = "CENTER", key = "H" },
	}
	local shownTool: Tool = "Build"
	partsButton.Activated:Connect(function()
		calls.drawer("Parts")
	end)
	-- Pressing the tool in hand puts it away.
	for which: Tool, button in { Paint = paintButton, Remove = removeButton } :: { [Tool]: TextButton } do
		button.Activated:Connect(function()
			calls.tool(if shownTool == which then "Build" else which)
		end)
	end
	onPress(mirrorButton, calls.mirror)
	onPress(rotateButton, calls.rotate)
	onPress(undoButton, calls.undo)
	onPress(redoButton, calls.redo)
	onPress(centerButton, calls.center)
	onPress(archiveButton, calls.archive)
	onPress(saveButton, calls.save)
	onPress(exitButton, calls.exit)
	onPress(testButton, calls.test)
	onPress(fightButton, calls.fight)
	Ui.tint(exitButton, "Danger")

	-- The Power, against the most its bracket takes, and the match clock.
	local power = Instance.new("Frame")
	power.BackgroundTransparency = 1
	power.Parent = root
	local powerName = Ui.label(power, "POWER", 14, Ui.fonts.title)
	powerName.TextWrapped = false
	local powerValue = Ui.label(power, "", 14, Ui.fonts.number)
	powerValue.TextWrapped = false
	powerValue.TextXAlignment = Enum.TextXAlignment.Right
	local powerBar = Ui.bar(power, Ui.colors.meter)
	powerBar.frame.BackgroundColor3 = Color3.new(0, 0, 0)
	powerBar.frame.BackgroundTransparency = TRACK_FADE
	local powerEdge = powerBar.frame:FindFirstChildOfClass("UIStroke")
	if powerEdge then
		powerEdge.Enabled = false
	end
	local clock = Ui.label(root, "", 15, Ui.fonts.title)
	clock.TextColor3 = Ui.colors.head
	clock.BackgroundColor3 = Ui.colors.steel
	clock.TextXAlignment = Enum.TextXAlignment.Center
	clock.TextScaled = true
	local clockLimit = Instance.new("UITextSizeConstraint")
	TvScale.limit(clockLimit, Ui.text(15), 9)
	clockLimit.Parent = clock

	-- An upright phone shows the mech's state in one line. Pressing it opens the full numbers.
	local summaryButton = Ui.button(root, "", 0)
	summaryButton.TextSize = Ui.text(15)
	summaryButton.FontFace = Ui.fonts.strong
	summaryButton.TextScaled = true
	local summaryLimit = Instance.new("UITextSizeConstraint")
	TvScale.limit(summaryLimit, 15, 9)
	summaryLimit.Parent = summaryButton
	Ui.pad(summaryButton, 10, 3)
	-- The padding moves everything inside the button, so the stripe steps back out to the edge.
	local summaryStripe = Instance.new("Frame")
	summaryStripe.Position = UDim2.fromOffset(-10, -3)
	summaryStripe.Size = UDim2.new(0, 5, 1, 6)
	summaryStripe.BorderSizePixel = 0
	summaryStripe.Parent = summaryButton
	summaryButton.Activated:Connect(function()
		calls.drawer("Stats")
	end)

	-- The line of help, and whatever the builder has to say.
	local hintHolder = Instance.new("Frame")
	hintHolder.BackgroundTransparency = 1
	hintHolder.Parent = root
	local hintLabel = Ui.label(hintHolder, "", 14, Ui.fonts.strong)
	hintLabel.Size = UDim2.new(1, 0, 0, 24)
	hintLabel.BackgroundColor3 = Ui.colors.steel
	hintLabel.BackgroundTransparency = Ui.PANEL_FADE
	hintLabel.TextXAlignment = Enum.TextXAlignment.Center
	Ui.fitText(hintLabel, 24)

	-- A new player's tip takes the place of the line of help, and a ring marks what it says to press.
	local tipHolder = Instance.new("Frame")
	tipHolder.BackgroundTransparency = 1
	tipHolder.Parent = root
	local tipPlate = Instance.new("Frame")
	tipPlate.AnchorPoint = Vector2.new(0.5, 0)
	tipPlate.Position = UDim2.fromScale(0.5, 0)
	tipPlate.Size = UDim2.fromScale(0, 1)
	tipPlate.BackgroundTransparency = 1
	tipPlate.Visible = false
	tipPlate.Parent = tipHolder
	Ui.hug(tipPlate, Ui.list(tipPlate, 0, true), Enum.AutomaticSize.X)
	local tipStep = Ui.label(tipPlate, "", 17, Ui.fonts.number)
	tipStep.LayoutOrder = 1
	tipStep.BackgroundColor3 = Ui.colors.on
	tipStep.BackgroundTransparency = 0
	tipStep.TextColor3 = Ui.colors.ink
	local tipText = Ui.label(tipPlate, "", 17, Ui.fonts.strong)
	tipText.LayoutOrder = 2
	tipText.BackgroundColor3 = Ui.colors.steel
	tipText.BackgroundTransparency = Ui.PANEL_FADE
	for _, label in { tipStep, tipText } do
		label.Size = UDim2.fromScale(0, 1)
		label.AutomaticSize = Enum.AutomaticSize.X
		label.TextWrapped = false
		Ui.pad(label, 10, 0)
	end
	-- Only shows while the mouse is free to click it.
	local tipSkip = Ui.button(tipPlate, "SKIP", 3)
	tipSkip.Size = UDim2.new(0, TIP_SKIP, 1, 0)
	tipSkip.Activated:Connect(function()
		calls.skipTips()
	end)
	-- The row of a tip is too low for a thumb, so only the part that takes the tap is taller.
	local reach = Instance.new("TextButton")
	reach.BackgroundTransparency = 1
	reach.Text = ""
	reach.Selectable = false
	reach.AnchorPoint = Vector2.new(0, 0.5)
	reach.Position = UDim2.fromScale(0, 0.5)
	reach.Size = UDim2.new(1, 0, 0, Ui.tall(0))
	reach.Parent = tipSkip
	reach.Activated:Connect(function()
		calls.skipTips()
	end)
	local tipRing = TipRing.create()

	-- The name of the part in hand, above the quick slots.
	local tagHolder = Instance.new("Frame")
	tagHolder.BackgroundTransparency = 1
	tagHolder.Parent = root
	local tag = Ui.label(tagHolder, "", 16, Ui.fonts.title)
	tag.AnchorPoint = Vector2.new(0.5, 0)
	tag.Position = UDim2.fromScale(0.5, 0)
	tag.Size = UDim2.fromScale(0, 1)
	tag.AutomaticSize = Enum.AutomaticSize.X
	tag.BackgroundColor3 = Ui.colors.steel
	tag.BackgroundTransparency = Ui.PANEL_FADE
	tag.RichText = true
	tag.TextWrapped = false
	Ui.pad(tag, 12, 0)

	-- The keys, for as long as the mouse steers the camera.
	local help = Ui.panel(root)
	Ui.pad(help, 10, 9)
	Ui.list(help, 4)
	local helpRows: { Frame } = {}
	local function showKeys()
		for _, row in helpRows do
			row:Destroy()
		end
		table.clear(helpRows)
		for at, line in if KeyNames.onPad() then PAD_KEYS else KEYS do
			local keys = line.keys
			local names: { string } = {}
			if type(keys) == "string" then
				names[1] = keys
			else
				for _, key in keys do
					table.insert(names, KeyNames.pad(key))
				end
			end
			local row = Instance.new("Frame")
			row.BackgroundTransparency = 1
			row.Size = UDim2.new(1, 0, 0, KEY_ROW - 4)
			row.LayoutOrder = at
			row.Parent = help
			Ui.key(row, table.concat(names, "  "), 19)
			local words =
				Ui.label(row, if shownTool == "Paint" and line.painting then line.painting else line.words, 14)
			words.Position = UDim2.fromOffset(86, 0)
			words.Size = UDim2.new(1, -86, 0, 19)
			words.TextWrapped = false
			table.insert(helpRows, row)
		end
	end
	KeyNames.follow(root, showKeys)

	-- The parts. The hangar steps back behind them, so they are what stands out.
	local back = Instance.new("Frame")
	back.BackgroundColor3 = Ui.colors.well
	back.BackgroundTransparency = Ui.BACK_FADE
	back.BorderSizePixel = 0
	back.Size = UDim2.fromScale(1, 1)
	back.ZIndex = 0
	back.Visible = false
	back.Parent = root
	local kinds = KindColumn.create(root, calls.tab)
	local filters: FilterBar.Bar
	filters = FilterBar.create(root, function()
		calls.filter(filters.filter())
	end)
	local blocks = BlockRow.create(root, calls.block)
	local cardList = Instance.new("ScrollingFrame")
	cardList.Selectable = false
	cardList.BackgroundTransparency = 1
	cardList.BorderSizePixel = 0
	cardList.Active = true
	cardList.CanvasSize = UDim2.new()
	cardList.ScrollingDirection = Enum.ScrollingDirection.Y
	cardList.ScrollBarThickness = 6
	cardList.ScrollBarImageColor3 = Ui.colors.dim
	-- The white line around a picked card at the edge isn't cut off.
	Ui.pad(cardList, 2)
	cardList.Parent = root
	local cardGrid = Instance.new("UIGridLayout")
	cardGrid.SortOrder = Enum.SortOrder.LayoutOrder
	cardGrid.Parent = cardList
	cardGrid:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		cardList.CanvasSize = UDim2.fromOffset(0, cardGrid.AbsoluteContentSize.Y / TvScale.now() + 4)
	end)
	local empty = Ui.label(root, "", 14, Ui.fonts.strong)
	empty.BackgroundColor3 = Ui.colors.steel
	empty.BackgroundTransparency = Ui.PANEL_FADE
	empty.TextXAlignment = Enum.TextXAlignment.Center
	local cards: { [string]: PartCard.Card } = {}

	-- The picked part, beside the list.
	local detail = Ui.panel(root)
	detail.Active = true
	detail.ClipsDescendants = true
	local detailStrip = stripOf(detail, Ui.colors.line)
	local detailList = Ui.scroll(detail, 2)
	local detailPad = Instance.new("UIPadding")
	detailPad.Parent = detailList
	local detailRows = detailList:FindFirstChildOfClass("UIListLayout")
	local detailName = Ui.label(detailList, "", BIG.title, Ui.fonts.title)
	detailName.LayoutOrder = 1
	detailName.TextWrapped = false
	detailName.TextTruncate = Enum.TextTruncate.AtEnd
	local detailStats: { Ui.Stat } = {}
	for at = 1, StatBars.MOST do
		detailStats[at] = Ui.stat(detailList, 1 + at)
	end
	local detailText = Ui.label(detailList, "", BIG.text)
	detailText.LayoutOrder = 20
	detailText.Size = UDim2.new(1, 0, 0, 20)
	detailText.TextColor3 = Ui.colors.dim
	detailText.TextYAlignment = Enum.TextYAlignment.Top
	Ui.fitText(detailText)
	-- The long list of facts waits behind a button.
	local showsAll = false
	local moreInfo = Ui.button(detail, "")
	moreInfo.AnchorPoint = Vector2.new(0.5, 1)
	moreInfo.Activated:Connect(function()
		showsAll = not showsAll
		calls.redraw()
	end)

	-- The mech's main numbers. Pressing them opens all of them.
	local mech = Instance.new("TextButton")
	mech.Text = ""
	mech.AutoButtonColor = false
	mech:AddTag(HoverFlip.PRESSABLE)
	mech.BackgroundColor3 = Ui.colors.steel
	mech.BackgroundTransparency = Ui.PANEL_FADE
	mech.BorderSizePixel = 0
	Ui.stroke(mech)
	mech.Parent = root
	mech.Activated:Connect(function()
		calls.drawer("Stats")
	end)
	local mechStrip = stripOf(mech, Ui.colors.line)
	mechStrip.TextColor3 = Ui.colors.head
	mechStrip.Text = "YOUR MECH"
	local mechList = Instance.new("Frame")
	mechList.BackgroundTransparency = 1
	mechList.Parent = mech
	Ui.list(mechList, 0)
	local health, speed, damage = Ui.stat(mechList, 1), Ui.stat(mechList, 2), Ui.stat(mechList, 3)
	health.name.Text, speed.name.Text, damage.name.Text = "HEALTH", "SPEED", "DAMAGE"
	local readyLine = Ui.label(mechList, "", BIG.text, Ui.fonts.strong)
	readyLine.LayoutOrder = 4
	readyLine.TextWrapped = false
	readyLine.TextTruncate = Enum.TextTruncate.AtEnd

	local paint = Ui.panel(root)
	paint.Active = true

	-- The numbers.
	local stats = Ui.panel(root)
	stats.Active = true
	local statList = Ui.scroll(stats, 5, 8)
	statList.Size = UDim2.fromScale(1, 1)
	local head = Instance.new("Frame")
	head.Size = UDim2.new(1, 0, 0, 62)
	head.BackgroundTransparency = 1
	head.LayoutOrder = 1
	head.Parent = statList
	-- The bracket goes on the first line, and the Power under it next to whether the mech can fight.
	local powerTitle = Ui.label(head, "POWER", 13, Ui.fonts.strong)
	powerTitle.Size = UDim2.new(0.3, 0, 0, 18)
	powerTitle.TextColor3 = Ui.colors.dim
	local bracketLabel = Ui.label(head, "", 18, Ui.fonts.title)
	bracketLabel.AnchorPoint = Vector2.new(1, 0)
	bracketLabel.Position = UDim2.fromScale(1, 0)
	bracketLabel.Size = UDim2.new(0.7, 0, 0, 18)
	bracketLabel.TextColor3 = Ui.colors.head
	bracketLabel.TextXAlignment = Enum.TextXAlignment.Right
	bracketLabel.TextWrapped = false
	local powerLabel = Ui.label(head, "", 30, Ui.fonts.number)
	powerLabel.Position = UDim2.fromOffset(0, 18)
	powerLabel.Size = UDim2.new(0.6, 0, 0, 38)
	powerLabel.TextWrapped = false
	local readyLabel = Ui.label(head, "", 17, Ui.fonts.title)
	readyLabel.AnchorPoint = Vector2.new(1, 0)
	readyLabel.Position = UDim2.new(1, 0, 0, 26)
	readyLabel.Size = UDim2.new(0.4, 0, 0, 22)
	readyLabel.TextXAlignment = Enum.TextXAlignment.Right
	readyLabel.TextWrapped = false
	local headTape = Ui.tape(head, 3)
	headTape.Position = UDim2.new(0, 0, 1, -3)
	Ui.section(statList, "Checks", 2)
	local checkRows: { CheckRow } = {}
	local function checkRow(at: number): CheckRow
		local row = Instance.new("Frame")
		row.Size = UDim2.new(1, 0, 0, 40)
		row.BackgroundColor3 = Ui.colors.plate
		row.BorderSizePixel = 0
		row.LayoutOrder = 2 + at
		row.Parent = statList
		local stripe = Instance.new("Frame")
		stripe.Size = UDim2.new(0, 5, 1, 0)
		stripe.BorderSizePixel = 0
		stripe.Parent = row
		local name = Ui.label(row, "", 15, Ui.fonts.title)
		name.Position = UDim2.fromOffset(12, 2)
		name.Size = UDim2.new(1, -16, 0, 18)
		name.TextWrapped = false
		local text = Ui.label(row, "", 14)
		text.Position = UDim2.fromOffset(12, 20)
		text.Size = UDim2.new(1, -16, 0, 18)
		text.TextColor3 = Ui.colors.dim
		-- The longest reasons shrink a little instead of being cut off.
		text.TextScaled = true
		local limit = Instance.new("UITextSizeConstraint")
		TvScale.limit(limit, 14, 10)
		limit.Parent = text
		return { stripe = stripe, name = name, text = text }
	end
	Ui.section(statList, "Numbers", 20)
	local numberGrid = Ui.grid(statList, #NUMBERS, 2, 21)
	local numberLabels: { TextLabel } = {}
	for at, title in NUMBERS do
		local cell = Instance.new("Frame")
		cell.BackgroundColor3 = Ui.colors.plate
		cell.BorderSizePixel = 0
		cell.LayoutOrder = at
		cell.Parent = numberGrid
		local name = Ui.label(cell, title, 12, Ui.fonts.strong)
		-- The value gets the rest of the line. A very strong mech's shrinks instead of running into the name.
		local nameWidth = TextPx.boldCapitals(title, 12)
		name.Position = UDim2.fromOffset(6, 0)
		name.Size = UDim2.new(0, nameWidth, 1, 0)
		name.TextColor3 = Ui.colors.dim
		name.TextWrapped = false
		local value = Ui.label(cell, "", 15, Ui.fonts.number)
		value.Position = UDim2.fromOffset(10 + nameWidth, 0)
		value.Size = UDim2.new(1, -16 - nameWidth, 1, 0)
		value.TextXAlignment = Enum.TextXAlignment.Right
		value.TextScaled = true
		local limit = Instance.new("UITextSizeConstraint")
		TvScale.limit(limit, Ui.text(15), 9)
		limit.Parent = value
		numberLabels[at] = value
	end
	local pickedTitle = Ui.section(statList, "Picked part", 30)
	local pickedText, pickedCard = Ui.card(statList, 31)
	local notesTitle = Ui.section(statList, "About this mech", 40)
	local notesText, notesCard = Ui.card(statList, 41)

	-- The quick slots, one for each number key.
	local hotbar = Instance.new("Frame")
	hotbar.BackgroundTransparency = 1
	hotbar.Active = true
	hotbar.Parent = root
	Ui.list(hotbar, BuilderLayout.SLOT_GAP, true)
	local slots: { Slot } = {}
	local slotIds: { string } = {}
	for at = 1, Inventory.SLOTS do
		local button = Instance.new("TextButton")
		button.BackgroundColor3 = Ui.colors.steel
		button.BorderSizePixel = 0
		button.Text = ""
		button.LayoutOrder = at
		button.ClipsDescendants = true
		local outline = Ui.stroke(button, Ui.colors.raised)
		button.Parent = hotbar
		-- The picture is dark at the top and turns into the part's color.
		local art = Instance.new("Frame")
		art.Size = UDim2.fromScale(1, 1)
		art.BorderSizePixel = 0
		art.Parent = button
		local view = Ui.view(art)
		view.Size = UDim2.fromScale(1, 1)
		view.ZIndex = 3
		local key = Ui.label(button, tostring(at), 13, Ui.fonts.number)
		key.Position = UDim2.fromOffset(4, 0)
		key.Size = UDim2.fromOffset(12, 16)
		key.ZIndex = 5
		Ui.outline(key)
		local count = Ui.label(button, "", 12, Ui.fonts.number)
		count.AnchorPoint = Vector2.new(1, 1)
		count.Position = UDim2.new(1, -4, 1, -1)
		count.Size = UDim2.fromOffset(34, 14)
		count.TextXAlignment = Enum.TextXAlignment.Right
		count.ZIndex = 5
		Ui.outline(count)
		slots[at] = { button = button, art = art, view = view, count = count, outline = outline }
		button.Activated:Connect(function()
			if slotIds[at] then
				calls.pick(slotIds[at])
			end
		end)
	end

	-- A controller goes along the slots, not up to the nearest card.
	for at, slot in slots do
		if at > 1 then
			local before = slots[at - 1]
			slot.button.NextSelectionLeft, before.button.NextSelectionRight = before.button, slot.button
		end
	end

	-- A question that has to be answered before anything else.
	local shade = Instance.new("Frame")
	shade.Size = UDim2.fromScale(1, 1)
	shade.BackgroundColor3 = Color3.new(0, 0, 0)
	shade.BackgroundTransparency = 0.45
	shade.BorderSizePixel = 0
	shade.Active = true
	shade.Visible = false
	shade.ZIndex = 10
	shade.Parent = root
	local ask = Ui.panel(shade)
	ask.AnchorPoint = Vector2.new(0.5, 0.5)
	ask.Position = UDim2.fromScale(0.5, 0.5)
	ask.Size = UDim2.new(1, -24, 0, 0)
	ask.ZIndex = 10
	local askWidth = Instance.new("UISizeConstraint")
	askWidth.MaxSize = Vector2.new(360, math.huge)
	askWidth.Parent = ask
	Ui.pad(ask, 12)
	Ui.hug(ask, Ui.list(ask, 8), Enum.AutomaticSize.Y)
	local askText = Ui.label(ask, "", 16, Ui.fonts.strong)
	askText.Size = UDim2.new(1, 0, 0, 24)
	askText.ZIndex = 10
	Ui.fitText(askText, 24)
	local askButtons: { TextButton } = {}

	local shownLayout: BuilderLayout.Layout? = nil
	-- What SAVE says, which the bar puts back after it sizes its buttons.
	local saveWord = "SAVE"
	-- The parts of the list as the builder last gave them, in order, and the IDs of those that have their card by now. Only
	-- they build their 3D windows. Both happen only while the list is open.
	local entries: { Inventory.Entry } = {}
	local listed: { string } = {}
	local shownPick: string? = nil
	local isGone = false
	local drawPictures = CardPictures.create(cardList, function(id)
		cards[id].draw()
	end, function(id)
		return cards[id].isWaiting()
	end, function()
		local layout = shownLayout
		if isGone or not layout or not layout.cards then
			return nil, nil
		end
		return layout.columns, layout.card.h + layout.gap
	end)
	local function drawCards()
		if not (shownLayout and shownLayout.cards) then
			return
		end
		kinds.draw()
		if shownLayout.blocks then
			blocks.draw()
		end
		drawPictures(table.clone(listed))
	end
	-- Returns whether the card had to be made.
	local function showCard(id: string, at: number): boolean
		local entry, old = entries[at], cards[id]
		local card = old or PartCard.create(cardList, id)
		if not old then
			card.button.Activated:Connect(function()
				-- Pressing the part in hand again closes the list, to build with it.
				if shownPick == id then
					calls.drawer("Parts")
				else
					calls.pick(id)
				end
			end)
			card.resize(shownLayout ~= nil and shownLayout.compact)
			cards[id] = card
		end
		card.button.LayoutOrder = at
		card.button.Visible = true
		-- A part with no copies left is grey, but can still be picked to see what it does.
		card.setCount(if entry.left == math.huge then "FREE" else UiText.number(entry.left), entry.left > 0)
		card.pick(id == shownPick)
		return old == nil
	end
	local fillCards = CardFill.create(showCard, function()
		return not isGone and shownLayout ~= nil and shownLayout.cards ~= nil
	end, function(count: number)
		table.clear(listed)
		for at = 1, count do
			listed[at] = entries[at].id
		end
		drawCards()
	end)
	local function showCards()
		local ids: { string }, isShown: { [string]: boolean } = {}, {}
		for at, entry in entries do
			ids[at] = entry.id
			isShown[entry.id] = true
			-- Those that are there already keep to the order while the rest come.
			local card = cards[entry.id]
			if card then
				card.button.LayoutOrder = at
			end
		end
		for id, card in cards do
			if not isShown[id] then
				card.button.Visible = false
			end
		end
		fillCards(ids)
	end

	local screen = {} :: Screen
	screen.root = root
	screen.paint = paint
	screen.dropType = filters.dropType

	-- The picked part's panel is as tall as what is in it, up to the room it has.
	local function fitDetail()
		local layout = shownLayout
		local room = layout and layout.detail
		local rows = detailList:FindFirstChildOfClass("UIListLayout")
		if layout and room and rows then
			local fit = if layout.compact then SMALL else BIG
			local tall = fit.strip + rows.AbsoluteContentSize.Y / TvScale.now() + 3 * fit.inset + 2 + Ui.tall(MORE_INFO)
			detail.Size = UDim2.fromOffset(room.w, math.min(tall, room.h))
		end
	end
	if detailRows then
		detailRows:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(fitDetail)
	end

	-- The name and the number above the bar, together in the middle of the room. The number goes below the name where the
	-- two don't fit side by side, as on a small phone, so it always says the most too.
	local most = math.huge
	local function placePower()
		local layout = shownLayout
		if not layout then
			return
		end
		local top = if layout.compact then SMALL_BAR else BIG_BAR
		local size = Ui.text(top.power, if layout.compact then top.power else nil)
		local isStacked = most < math.huge and BuilderLayout.stacksPower(layout.power.w, most, size / TextPx.LINE)
		local block = (if isStacked then 2 * size else size) + 1 + top.meter
		for at, label in { powerName, powerValue } do
			label.TextSize = size
			label.Position = UDim2.new(0, 0, 0.5, -block // 2 + if isStacked and at == 2 then size else 0)
			label.Size = UDim2.new(1, 0, 0, size)
		end
		powerValue.TextXAlignment = if isStacked then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right
		powerBar.frame.Position = UDim2.new(0, 0, 0.5, block // 2 - top.meter)
		powerBar.frame.Size = UDim2.new(1, 0, 0, top.meter)
	end

	local hasPick, isEmpty = false, false
	local shownKind: Parts.Kind? = nil
	-- FIGHT stands in the clock's place, beside TEST and as tall as it, or below the bar on a small phone. Queued, it says
	-- the time to the match, and a press leaves the queue.
	local fight: HudText.BarFight? = nil
	local function placeFight()
		local layout, now = shownLayout, fight
		fightButton.Visible, clock.Visible = now ~= nil, now == nil and clock.Text ~= ""
		if not layout then
			return
		end
		-- Below the bar, the clock needs a plate of its own to be readable.
		local isBelow = layout.clock.y >= layout.bar.h
		clock.BackgroundTransparency = if isBelow then Ui.PANEL_FADE else 1
		if not now then
			return
		end
		local top = if layout.compact then SMALL_BAR else BIG_BAR
		local isFull = isBelow or layout.slot == 0
		local rect = table.clone(layout.clock)
		if not isFull then
			rect.y, rect.h = layout.ends.y, layout.ends.h
		end
		local item: Named = {
			button = fightButton,
			-- Every second is as wide, so the button stands still while it counts.
			name = if not now.isQueued then "FIGHT" elseif now.clock then "0:00  CANCEL" else "QUEUED  CANCEL",
			key = if KeyNames.onKeys() and not layout.compact and not now.isQueued then "Enter" else nil,
			side = top.save,
		}
		placeTools({ item }, rect, top, layout.compact, true, isFull)
		if now.isQueued then
			fightButton.Text = `{now.clock or "QUEUED"}  <font transparency="0.35">CANCEL</font>`
		end
		Ui.tint(fightButton, if now.isQueued then "Plain" else "Main")
	end
	function screen.arrange(layout: BuilderLayout.Layout)
		local wasOpen = shownLayout ~= nil and shownLayout.cards ~= nil
		shownLayout = layout
		local compact = layout.compact
		local fit = if compact then SMALL else BIG
		local top = if compact then SMALL_BAR else BIG_BAR
		-- The bar lies in the strip at the very top, beside Roblox's own buttons, so the screen reaches up into it.
		local strip = TopStrip.height()
		root.Position = UDim2.fromOffset(0, -strip)
		root.Size = UDim2.new(1, 0, 1, strip)
		place(bar, layout.bar)
		place(heading, layout.title)
		heading.TextSize = Ui.text(top.title, if compact then top.title else nil)
		-- An upright phone has no quick slots. Its tools have a line of their own and share all of it.
		local isUpright = layout.slot == 0
		local hasKeys = KeyNames.onKeys() and not compact
		local function named(button: TextButton, name: string, side: number): Named
			local words = keyed[button]
			return { button = button, name = name, key = if hasKeys and words then words.key else nil, side = side }
		end
		placeTools({
			named(partsButton, "PARTS", top.side),
			named(paintButton, "PAINT", top.side),
			named(mirrorButton, "MIRROR", top.side),
			named(undoButton, "UNDO", top.side),
		}, layout.tools, top, compact, false, isUpright)
		-- SAVE's word changes, and the longest keeps it from moving its neighbors.
		-- A controller holds the right stick down to test, and no other button says so.
		local testKey = if KeyNames.onPad() then `Hold {KeyNames.pad(PAD.center)}` elseif hasKeys then "T" else nil
		-- An upright phone has no room for the triangle beside the word.
		local test: Named =
			{ button = testButton, name = if isUpright then "TEST" else "▶ TEST", key = testKey, side = top.side }
		placeTools({
			test,
			named(exitButton, "EXIT", top.side),
			named(saveButton, "SAVE", top.save),
		}, layout.ends, top, compact, true, isUpright)
		saveButton.Text = saveWord
		more.fit(layout.more, layout.moreColumns, math.ceil(BuilderLayout.MORE / layout.moreColumns))
		for button, words in keyed do
			if button.Parent == more.frame then
				button.Text = if hasKeys
					then `{words.name}  <font size="{Ui.text(KEY_TEXT, KEY_TEXT)}" transparency="0.3">[{words.key}]</font>`
					else words.name
				button.TextSize = Ui.text(if compact then 12 else 14, if compact then 12 else nil)
			end
		end
		archiveButton.TextSize = removeButton.TextSize
		Ui.tint(partsButton, if layout.cards then "Picked" else "Plain")
		place(power, layout.power)
		place(clock, layout.clock)
		placeFight()
		placePower()
		crosshair.Position = UDim2.new(0.5, 0, 0.5, strip / 2)
		crosshair.Visible = layout.look
		place(summaryButton, layout.chip)
		place(hintHolder, layout.hint)
		Players.LocalPlayer:SetAttribute("ThanksTop", BuilderLayout.thanksTop(layout) - strip)
		-- On an upright phone the help hangs below the tools. Anywhere else it grows upward.
		local hangs = layout.chip ~= nil or (compact and layout.cards == nil)
		hintLabel.AnchorPoint = if hangs then Vector2.zero else Vector2.new(0, 1)
		hintLabel.Position = if hangs then UDim2.new() else UDim2.fromScale(0, 1)
		hintLabel.TextSize = Ui.text(if compact then 12 else 14, if compact then 12 else nil)
		place(tipHolder, BuilderLayout.tip(layout))
		tipText.TextSize = Ui.text(if compact then 14 elseif layout.look then 20 else 17)
		tipStep.TextSize = tipText.TextSize
		tipSkip.TextSize = tipText.TextSize
		tipSkip.Visible = not layout.look
		place(tagHolder, layout.tag)
		tag.TextSize = Ui.text(if compact then 13 else 16, if compact then 13 else nil)
		place(help, layout.help)
		local helpRoom = layout.help
		if helpRoom then
			-- It grows upward with its lines.
			local tall = KEY_EDGE + #helpRows * KEY_ROW
			help.Position = UDim2.fromOffset(helpRoom.x, helpRoom.y + helpRoom.h - tall)
			help.Size = UDim2.fromOffset(helpRoom.w + 24, tall)
		end
		back.Visible = layout.cards ~= nil
		place(kinds.frame, layout.kinds)
		kinds.resize(compact)
		local row, list = layout.blocks, layout.cards
		-- The choices of a filter open over the cards and the kinds of block.
		local over = if list and row then { x = list.x, y = row.y, w = list.w, h = list.y + list.h - row.y } else list
		filters.place(layout.search, over, compact)
		if filters.isOpen() then
			row, list = nil, nil
		end
		place(blocks.frame, row)
		if row then
			blocks.resize(compact, row.w, row.h, layout.blockColumns)
		end
		place(paint, layout.paint)
		place(stats, layout.stats)
		place(hotbar, layout.hotbar)
		for _, slot in slots do
			slot.button.Size = UDim2.fromOffset(layout.slot, layout.slot)
		end
		place(cardList, if list then { x = list.x - 2, y = list.y - 2, w = list.w + 4, h = list.h + 4 } else nil)
		cardGrid.CellSize = TvScale.cell(layout.card.w, layout.card.h)
		cardGrid.CellPadding = UDim2.fromOffset(layout.gap, layout.gap)
		for _, made in cards do
			made.resize(compact)
		end
		place(empty, if list and isEmpty then { x = list.x, y = list.y, w = list.w, h = 56 } else nil)

		local room = layout.detail
		-- Choosing a filter is one question, so the picked part doesn't stand beside it.
		place(detail, if hasPick and not filters.isOpen() then room else nil)
		detailStrip.Size = UDim2.new(1, 0, 0, fit.strip)
		local panelText = Ui.text(fit.text, if compact then fit.text else nil)
		detailStrip.TextSize = panelText
		detailList.Position = UDim2.fromOffset(0, fit.strip)
		detailList.Size = UDim2.new(1, 0, 1, -fit.strip - Ui.tall(MORE_INFO) - fit.inset)
		detailPad.PaddingLeft, detailPad.PaddingRight = UDim.new(0, fit.inset), UDim.new(0, fit.inset)
		detailPad.PaddingTop, detailPad.PaddingBottom = UDim.new(0, fit.inset), UDim.new(0, fit.inset)
		detailName.TextSize = Ui.text(fit.title, if compact then fit.title else nil)
		detailName.Size = UDim2.new(1, 0, 0, detailName.TextSize)
		if detailRows then
			detailRows.Padding = UDim.new(0, fit.gap)
		end
		detailText.TextSize = panelText
		moreInfo.Position = UDim2.new(0.5, 0, 1, -fit.inset)
		moreInfo.Size = UDim2.new(1, -2 * fit.inset, 0, Ui.tall(MORE_INFO))
		moreInfo.TextSize = panelText
		fitDetail()

		place(mech, layout.mech)
		mechStrip.Size = UDim2.new(1, 0, 0, fit.strip)
		mechStrip.TextSize = panelText
		mechList.Position = UDim2.fromOffset(fit.inset, fit.strip + 6)
		mechList.Size = UDim2.new(1, -2 * fit.inset, 1, -fit.strip - 6)
		readyLine.Size = UDim2.new(1, 0, 0, fit.line)
		readyLine.TextSize = panelText
		for _, group in { detailStats, { health, speed, damage } } do
			for _, stat in group do
				fitStat(stat, fit)
			end
		end
		if list and not wasOpen then
			showCards()
		end
	end

	function screen.render(view: View)
		local summary = view.summary
		local colors = Ui.colors
		if shownTool ~= view.tool then
			shownTool = view.tool
			showKeys()
		end
		Ui.tint(paintButton, if view.tool == "Paint" then "Picked" else "Plain")
		Ui.tint(removeButton, if view.tool == "Remove" then "Picked" else "Plain")
		Ui.tint(mirrorButton, if view.mirror then "Picked" else "Plain")
		Ui.tint(rotateButton, if view.tool == "Build" and view.picked then "Plain" else "Off")
		Ui.tint(undoButton, if view.canUndo then "Plain" else "Off")
		Ui.tint(redoButton, if view.canRedo then "Plain" else "Off")
		saveWord = if view.saving then "SAVING" elseif view.unsaved then "SAVE" else "SAVED"
		saveButton.Text = saveWord
		Ui.tint(saveButton, if view.saving or not view.unsaved then "Off" else "Main")

		local fixes = 0
		for _, check in summary.checks do
			fixes += if check.ok then 0 else 1
		end
		local state = if summary.ready then "READY" elseif fixes == 1 then "1 TO FIX" else `{fixes} TO FIX`
		summaryButton.Text =
			`{UiText.number(summary.power)} POWER   {string.upper(summary.bracket)}   {summary.parts}/{BuildRules.MAX_PARTS} PARTS   {state}`
		summaryStripe.BackgroundColor3 = if summary.ready then colors.good else colors.bad

		most = Brackets.limit(summary.bracket) or math.huge
		local room = if shownLayout then shownLayout.power.w else 0
		powerName.Text = if room >= WIDE_POWER then `POWER · {string.upper(summary.bracket)}` else "POWER"
		-- The highest bracket has no most.
		powerValue.Text = UiText.number(summary.power) .. if most < math.huge then ` / {UiText.number(most)}` else ""
		placePower()
		powerBar.set(if most < math.huge then summary.power / most else 1)
		local function show(stat: Ui.Stat, value: number, half: number, color: Color3)
			stat.value.Text = UiText.number(math.round(value))
			stat.bar.set(value / (value + half), color)
		end
		show(health, summary.health, HALF_HEALTH, colors.meter)
		show(speed, summary.speed, HALF_SPEED, colors.shield)
		show(damage, summary.firepower, HALF_DAMAGE, colors.bad)
		readyLine.Text = if summary.ready
			then "Ready to fight"
			elseif fixes == 1 then "1 thing to fix"
			else `{fixes} things to fix`
		readyLine.TextColor3 = if summary.ready then colors.good else colors.short

		powerLabel.Text = UiText.number(summary.power)
		bracketLabel.Text = string.upper(summary.bracket)
		readyLabel.Text = if summary.ready then "READY" else "NOT READY"
		readyLabel.TextColor3 = if summary.ready then colors.good else colors.short
		for at, check in summary.checks do
			local row = checkRows[at] or checkRow(at)
			checkRows[at] = row
			row.stripe.BackgroundColor3 = if check.ok then colors.good else colors.bad
			row.name.Text = `{if check.ok then "✓" else "✕"} {string.upper(check.name)}`
			row.text.Text = check.text
			row.text.TextColor3 = if check.ok then colors.dim else colors.bone
		end
		local numbers = {
			UiText.number(summary.health),
			UiText.stat(summary.shield),
			UiText.stat(summary.weight),
			UiText.stat(summary.carry),
			UiText.stat(summary.speed),
			UiText.stat(summary.turnRate),
			UiText.stat(summary.firepower),
		}
		for at, label in numberLabels do
			label.Text = numbers[at]
		end
		-- A mech that weighs more than it carries is slower than its parts.
		numberLabels[WEIGHT].TextColor3 = if summary.weight > summary.carry then colors.short else colors.bone

		local picked = view.picked
		pickedTitle.Visible, pickedCard.Visible = picked ~= nil, picked ~= nil
		hasPick = picked ~= nil
		if picked then
			local part = Parts.list[picked]
			local grade = Ui.gradeColor(part.grade)
			local left = view.left[picked] or 0
			-- "SpiderLeg" reads as two words.
			local job = string.gsub(Parts.jobs[picked], "(%l)(%u)", "%1 %2")
			-- A body block has a kind instead of a grade.
			local block = Parts.block[picked]
			local rank = if block then `{block} block` else Grades.shown[part.grade]
			local rankColor = if block then colors.dim:ToHex() else Ui.gradeText(part.grade):ToHex()
			detailStrip.BackgroundColor3 = grade
			detailStrip.Text = string.upper(if block then rank else `{rank} · {job}`)
			detailName.Text = string.upper(part.name)
			local bars = StatBars.of(picked)
			for at, stat in detailStats do
				local shown = bars[at]
				stat.frame.Visible = shown ~= nil
				if shown then
					stat.name.Text = string.upper(shown.name)
					stat.value.Text = PartInfo.number(shown.value)
					stat.bar.set(shown.share, STAT_COLORS[shown.name] or colors.meter)
				end
			end
			local about = if showsAll then PartInfo.lines(picked) else PartInfo.brief(picked)
			moreInfo.Text = if showsAll then "Less info" else "More info"
			table.insert(
				about,
				1,
				if left == math.huge
					then `Free.{if part.counts
						then ` Each one counts as {part.counts} parts.`
						else " Place as many as you need."}`
					else `{UiText.number(left)} left to place.`
			)
			detailText.Text = table.concat(about, "\n")
			tag.Text = `{UiText.escape(string.upper(part.name))}  <font size="{Ui.text(12)}">`
				.. UiText.colored(`{rank} · {if left == math.huge then "free" else `{left} left`}`, rankColor)
				.. "</font>"
			local name = UiText.colored(`<b>{UiText.escape(string.upper(part.name))}</b>`, rankColor)
			local lines = { name }
			for _, line in PartInfo.lines(picked) do
				table.insert(lines, UiText.escape(line))
			end
			pickedText.Text = table.concat(lines, "\n")
		end
		local notes: { string } = {}
		for _, problem in summary.problems do
			table.insert(notes, UiText.colored(UiText.escape(problem), colors.short:ToHex()))
		end
		for _, note in view.notes do
			table.insert(notes, UiText.escape(note))
		end
		notesTitle.Visible, notesCard.Visible = #notes > 0, #notes > 0
		notesText.Text = table.concat(notes, "\n")

		shownKind = view.kind
		kinds.pick(view.kind)
		blocks.pick(view.block)
		isEmpty = #view.entries == 0
		filters.show(view.kind, view.choices)
		empty.Text = if filters.isOn()
			then "None of your parts match. Press CLEAR to see them all."
			else "Nothing here yet. Fights, crates and the shop give parts."
		entries = view.entries
		shownPick = picked
		tag.Visible = picked ~= nil and view.tool == "Build"
		showCards()

		table.clear(slotIds)
		for at, slot in slots do
			local id = view.slots[at]
			slotIds[at] = id
			slot.art.Visible = id ~= nil
			slot.button.BackgroundTransparency = if id then 1 else EMPTY_FADE
			slot.count.Text = ""
			if id then
				local left = view.left[id] or 0
				local grade = Parts.list[id].grade
				local color = if left > 0 then Ui.gradeColor(grade) else colors.dim
				Ui.fade(slot.art, colors.steel, colors.steel:Lerp(color, SLOT_COLOR)).Transparency =
					NumberSequence.new(SLOT_TOP_FADE, SLOT_FADE)
				PartPreview.part(slot.view, id)
				slot.count.Text = if left == math.huge then "FREE" else UiText.number(left)
				slot.count.TextColor3 = if left > 0 then colors.bone else colors.short
			end
			local isPicked = id ~= nil and id == picked
			slot.outline.Color = if isPicked then colors.head else colors.raised
			slot.outline.Thickness = if isPicked then 2 else 1
		end
		-- The picked part's panel and the empty list come and go with what is shown.
		if shownLayout then
			screen.arrange(shownLayout)
		end
	end

	function screen.hint(text: string, isWarning: boolean)
		hintLabel.Text = text
		hintLabel.TextColor3 = if isWarning then Ui.colors.short else Ui.colors.bone
		hintLabel.Visible = text ~= ""
	end

	function screen.tip(tip: FirstBuild.Tip?, part: string?)
		tipPlate.Visible = tip ~= nil
		local marked: GuiObject? = nil
		if tip then
			tipStep.Text, tipText.Text = `{tip.step}/{FirstBuild.STEPS}`, tip.text
			local card = cards[part or ""]
			if tip.mark == "Parts" then
				marked = partsButton
			elseif tip.mark == "Save" then
				marked = saveButton
			elseif tip.mark == "Card" and card then
				marked = card.button
			end
		end
		tipRing.mark(marked)
	end

	function screen.clock(text: string, now: HudText.BarFight?)
		clock.Text = string.upper(text)
		clock.Visible = now == nil and text ~= ""
		local before = fight
		fight = now
		if
			(before ~= nil) ~= (now ~= nil)
			or (before and now and (before.isQueued ~= now.isQueued or before.clock ~= now.clock))
		then
			placeFight()
		end
	end

	-- Whether a place on the screen is on a panel, so the mech behind it isn't pointed at.
	function screen.covers(at: Vector2): boolean
		if shade.Visible then
			return true
		end
		for _, item in
			{
				bar,
				more.frame,
				summaryButton,
				kinds.frame,
				filters.frame,
				filters.pages,
				blocks.frame,
				cardList,
				detail,
				mech,
				paint,
				stats,
				hotbar,
			} :: { GuiObject }
		do
			if inside(item, at) then
				return true
			end
		end
		return tipPlate.Visible and (inside(tipSkip, at) or inside(reach, at))
	end

	function screen.asking(): boolean
		return shade.Visible
	end

	function screen.confirm(question: string, choices: { Choice })
		for _, button in askButtons do
			button:Destroy()
		end
		table.clear(askButtons)
		askText.Text = question
		for at, choice in choices do
			local button = Ui.button(ask, choice.text, at)
			button.ZIndex = 10
			Ui.tint(button, choice.look)
			askButtons[at] = button
			button.Activated:Connect(function()
				shade.Visible = false
				choice.run()
			end)
		end
		shade.Visible = true
		Ui.pop(ask)
	end

	-- A controller answers the question first, and B is the last answer, which changes nothing.
	Pad.panel(shade, function()
		return true
	end, function()
		shade.Visible = false
	end, function()
		return askButtons[1]
	end)
	-- With the lists out it chooses in them. B puts them away, to build again.
	Pad.panel(root, function()
		local layout = shownLayout
		return layout ~= nil and layout.look == false
	end, function()
		-- B leaves the choices of a filter first.
		if not filters.close() then
			calls.build()
		end
	end, function()
		local layout = shownLayout
		if layout and layout.paint then
			return calls.paintStart()
		end
		local card = cards[shownPick or ""]
		if not (card and card.button.Visible) then
			card = cards[listed[1] or ""]
		end
		return if card then card.button else nil
	end)
	Pad.tabs(root, function(by: number)
		if shownLayout and shownLayout.kinds then
			calls.tab(KindColumn.after(shownKind, by))
		end
	end)

	function screen.destroy()
		isGone = true
		Players.LocalPlayer:SetAttribute("ThanksTop", nil)
		tipRing.destroy()
		root:Destroy()
	end

	return screen
end

return BuilderUi
