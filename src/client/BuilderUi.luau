--!strict
-- The builder's panels: the tools along the top, the parts a player owns, the mech's numbers and checks, the quick
-- slots and the line of help. It only draws what the builder tells it and reports what was pressed.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuilderLayout = require(Shared:WaitForChild("BuilderLayout"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local BuildSummary = require(Shared:WaitForChild("BuildSummary"))
local Grades = require(Shared:WaitForChild("Grades"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local Inventory = require(Shared:WaitForChild("Inventory"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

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
	pick: (id: string) -> (),
	tab: (kind: Parts.Kind?) -> (),
	search: (text: string) -> (),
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
	entries: { Inventory.Entry },
	slots: { string },
	left: { [string]: number },
	summary: BuildSummary.Summary,
	notes: { string },
}
export type Choice = { text: string, look: Ui.Look, run: () -> () }
export type Screen = {
	-- Where the paint panel goes. It takes the place of the part list while painting.
	paint: Frame,
	arrange: (layout: BuilderLayout.Layout) -> (),
	render: (view: View) -> (),
	hint: (text: string, isWarning: boolean) -> (),
	covers: (at: Vector2) -> boolean,
	-- Whether a question is waiting for an answer, so the mouse must be free to give one.
	asking: () -> boolean,
	confirm: (question: string, choices: { Choice }) -> (),
	destroy: () -> (),
}

type Card = { button: TextButton, art: Frame, view: ViewportFrame, name: TextLabel, count: TextLabel, power: TextLabel }
type Slot = { button: TextButton, stripe: Frame, name: TextLabel, count: TextLabel }
type CheckRow = { stripe: Frame, name: TextLabel, text: TextLabel }

local TABS: { { name: string, kind: Parts.Kind? } } = {
	{ name = "ALL" },
	{ name = "BODY", kind = "Structure" },
	{ name = "MOVE", kind = "Movement" },
	{ name = "JOINT", kind = "Joint" },
	{ name = "ARM", kind = "Arm" },
	{ name = "WEAPON", kind = "Weapon" },
	{ name = "UTILITY", kind = "Utility" },
}
-- Two lines of tabs.
local TABS_HEIGHT = 60
-- A part card: its picture in the grade's color with the model on it, then its name and Power.
local CARD_HEIGHT, CARD_ART = 112, 60
-- Between the tiles of a grid, and around the tools.
local CELL_GAP = 4
-- How wide the builder's crosshair is, in pixels.
local CROSS = 26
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

-- A button in a grid. Its words shrink to fit, so a narrow phone never cuts them off.
local function tile(parent: Instance, text: string, order: number, largest: number): TextButton
	local button = Ui.button(parent, text, order)
	button.TextScaled = true
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = largest
	limit.MinTextSize = 8
	limit.Parent = button
	Ui.pad(button, 4, 3)
	return button
end

local function evenGrid(parent: Instance): UIGridLayout
	local grid = Instance.new("UIGridLayout")
	grid.CellPadding = UDim2.fromOffset(CELL_GAP, CELL_GAP)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = parent
	return grid
end

-- Splits a box of this many pixels evenly into `perRow` columns and `rows` lines.
local function splitEvenly(grid: UIGridLayout, perRow: number, rows: number, width: number, height: number)
	grid.CellSize = UDim2.fromOffset(GridFit.cell(width, perRow, CELL_GAP), GridFit.cell(height, rows, CELL_GAP))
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

	-- The tools.
	local toolbar = Ui.panel(root)
	toolbar.Active = true
	Ui.pad(toolbar, CELL_GAP)
	local toolGrid = evenGrid(toolbar)
	local partsButton = tile(toolbar, "PARTS", 1, 16)
	local toolButtons: { [Tool]: TextButton } = {
		Build = tile(toolbar, "BUILD", 2, 16),
		Remove = tile(toolbar, "REMOVE", 3, 16),
		Paint = tile(toolbar, "PAINT", 4, 16),
	}
	local saveButton = tile(toolbar, "SAVE", 5, 16)
	local exitButton = tile(toolbar, "EXIT", 6, 16)
	local mirrorButton = tile(toolbar, "MIRROR", 7, 16)
	local rotateButton = tile(toolbar, "ROTATE", 8, 16)
	local undoButton = tile(toolbar, "UNDO", 9, 16)
	local redoButton = tile(toolbar, "REDO", 10, 16)
	local centerButton = tile(toolbar, "CENTER", 11, 16)
	local archiveButton = tile(toolbar, "ARCHIVE", 12, 16)
	partsButton.Activated:Connect(function()
		calls.drawer("Parts")
	end)
	for tool, button in toolButtons do
		button.Activated:Connect(function()
			calls.tool(tool)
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

	-- Phones show the mech's state in one line. Pressing it opens the full numbers.
	local summaryButton = Ui.button(root, "", 0)
	summaryButton.TextSize = 15
	summaryButton.FontFace = Ui.fonts.strong
	summaryButton.TextScaled = true
	local summaryLimit = Instance.new("UITextSizeConstraint")
	summaryLimit.MaxTextSize = 15
	summaryLimit.MinTextSize = 9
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
	local hintLabel = Ui.label(hintHolder, "", 16, Ui.fonts.strong)
	hintLabel.Size = UDim2.new(1, 0, 0, 24)
	hintLabel.BackgroundColor3 = Ui.colors.ink
	hintLabel.BackgroundTransparency = 0.35
	hintLabel.TextXAlignment = Enum.TextXAlignment.Center
	Ui.fitText(hintLabel, 24)

	-- The parts.
	local inventory = Ui.panel(root)
	inventory.Active = true
	local tabs = Instance.new("Frame")
	tabs.BackgroundTransparency = 1
	tabs.Position = UDim2.fromOffset(6, 6)
	tabs.Size = UDim2.new(1, -12, 0, TABS_HEIGHT)
	tabs.Parent = inventory
	local tabGrid = evenGrid(tabs)
	local tabButtons: { TextButton } = {}
	for at, tab in TABS do
		local button = tile(tabs, tab.name, at, 14)
		tabButtons[at] = button
		button.Activated:Connect(function()
			calls.tab(tab.kind)
		end)
	end
	local search = Instance.new("TextBox")
	search.Position = UDim2.fromOffset(6, TABS_HEIGHT + 12)
	search.Size = UDim2.new(1, -12, 0, 30)
	search.BackgroundColor3 = Ui.colors.ink
	search.BorderSizePixel = 0
	search.FontFace = Ui.fonts.body
	search.TextSize = 15
	search.TextColor3 = Ui.colors.bone
	search.PlaceholderText = "Search parts"
	search.PlaceholderColor3 = Ui.colors.dim
	search.Text = ""
	search.ClearTextOnFocus = false
	search.TextXAlignment = Enum.TextXAlignment.Left
	Ui.stroke(search)
	Ui.pad(search, 8, 0)
	search.Parent = inventory
	search:GetPropertyChangedSignal("Text"):Connect(function()
		calls.search(search.Text)
	end)
	local cardList = Instance.new("ScrollingFrame")
	cardList.BackgroundTransparency = 1
	cardList.BorderSizePixel = 0
	cardList.CanvasSize = UDim2.new()
	cardList.ScrollingDirection = Enum.ScrollingDirection.Y
	cardList.ScrollBarThickness = 6
	cardList.ScrollBarImageColor3 = Ui.colors.rust
	cardList.VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	cardList.Parent = inventory
	local cardGrid = Instance.new("UIGridLayout")
	cardGrid.CellPadding = UDim2.fromOffset(6, 6)
	cardGrid.SortOrder = Enum.SortOrder.LayoutOrder
	cardGrid.Parent = cardList
	cardGrid:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		cardList.CanvasSize = UDim2.fromOffset(0, cardGrid.AbsoluteContentSize.Y + 2)
	end)
	local empty = Ui.label(inventory, "", 15)
	empty.TextColor3 = Ui.colors.dim
	empty.TextXAlignment = Enum.TextXAlignment.Center
	empty.TextYAlignment = Enum.TextYAlignment.Top
	local cards: { [string]: Card } = {}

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
	bracketLabel.TextColor3 = Ui.colors.hazard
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
		limit.MaxTextSize = 14
		limit.MinTextSize = 10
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
		name.Position = UDim2.fromOffset(8, 0)
		name.Size = UDim2.new(0.58, -8, 1, 0)
		name.TextColor3 = Ui.colors.dim
		name.TextWrapped = false
		local value = Ui.label(cell, "", 15, Ui.fonts.number)
		value.AnchorPoint = Vector2.new(1, 0)
		value.Position = UDim2.new(1, -8, 0, 0)
		value.Size = UDim2.fromScale(0.42, 1)
		value.TextXAlignment = Enum.TextXAlignment.Right
		value.TextWrapped = false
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
	Ui.list(hotbar, 4, true)
	local slots: { Slot } = {}
	local slotIds: { string } = {}
	for at = 1, Inventory.SLOTS do
		local button = Instance.new("TextButton")
		button.BackgroundColor3 = Ui.colors.steel
		button.BorderSizePixel = 0
		button.Text = ""
		button.LayoutOrder = at
		Ui.stroke(button)
		button.Parent = hotbar
		local key = Ui.label(button, tostring(at), 12, Ui.fonts.number)
		key.Position = UDim2.fromOffset(4, 1)
		key.Size = UDim2.fromOffset(12, 14)
		key.TextColor3 = Ui.colors.dim
		local count = Ui.label(button, "", 12, Ui.fonts.number)
		count.AnchorPoint = Vector2.new(1, 0)
		count.Position = UDim2.new(1, -4, 0, 1)
		count.Size = UDim2.fromOffset(28, 14)
		count.TextXAlignment = Enum.TextXAlignment.Right
		local name = Ui.label(button, "", 11, Ui.fonts.strong)
		name.Position = UDim2.fromOffset(3, 15)
		name.Size = UDim2.new(1, -6, 1, -21)
		name.TextXAlignment = Enum.TextXAlignment.Center
		name.TextTruncate = Enum.TextTruncate.AtEnd
		local stripe = Instance.new("Frame")
		stripe.AnchorPoint = Vector2.new(0, 1)
		stripe.Position = UDim2.fromScale(0, 1)
		stripe.Size = UDim2.new(1, 0, 0, 4)
		stripe.BorderSizePixel = 0
		stripe.Parent = button
		slots[at] = { button = button, stripe = stripe, name = name, count = count }
		button.Activated:Connect(function()
			if slotIds[at] then
				calls.pick(slotIds[at])
			end
		end)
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
	ask.AutomaticSize = Enum.AutomaticSize.Y
	ask.ZIndex = 10
	local askWidth = Instance.new("UISizeConstraint")
	askWidth.MaxSize = Vector2.new(360, math.huge)
	askWidth.Parent = ask
	Ui.pad(ask, 12)
	Ui.list(ask, 8)
	local askText = Ui.label(ask, "", 17, Ui.fonts.strong)
	askText.Size = UDim2.new(1, 0, 0, 24)
	askText.ZIndex = 10
	Ui.fitText(askText, 24)
	local askButtons: { TextButton } = {}

	local compact = false
	local shownTool: Tool = "Build"
	local shownLayout: BuilderLayout.Layout? = nil
	local columns = 1

	local screen = {} :: Screen
	screen.paint = paint

	local function sizeCards()
		local width = cardList.AbsoluteSize.X - 8
		cardGrid.CellSize = UDim2.fromOffset(math.max(60, (width - (columns - 1) * 6) // columns), CARD_HEIGHT)
	end
	cardList:GetPropertyChangedSignal("AbsoluteSize"):Connect(sizeCards)

	function screen.arrange(layout: BuilderLayout.Layout)
		shownLayout = layout
		compact = layout.compact
		columns = layout.columns
		place(toolbar, if layout.look then nil else layout.toolbar)
		crosshair.Visible = layout.look
		place(summaryButton, layout.chip)
		place(hintHolder, layout.hint)
		-- On big screens the help sits above the quick slots and grows upward. On phones it hangs below the tools.
		hintLabel.AnchorPoint = if compact then Vector2.zero else Vector2.new(0, 1)
		hintLabel.Position = if compact then UDim2.new() else UDim2.fromScale(0, 1)
		place(inventory, if shownTool == "Paint" then nil else layout.inventory)
		place(paint, if shownTool == "Paint" then layout.inventory else nil)
		place(stats, layout.stats)
		place(hotbar, layout.hotbar)
		partsButton.Visible = compact
		local toolCount = BuilderLayout.TOOLS + (if compact then 1 else 0)
		local bar = layout.toolbar
		local perRow = math.ceil(toolCount / layout.toolRows)
		splitEvenly(toolGrid, perRow, layout.toolRows, bar.w - 2 * CELL_GAP, bar.h - 2 * CELL_GAP)
		if layout.inventory then
			splitEvenly(tabGrid, 4, 2, layout.inventory.w - 12, TABS_HEIGHT)
		end
		-- The same button opens and closes the drawer.
		partsButton.Text = if layout.inventory then "HIDE PANEL" else "PARTS"
		-- On one line, saving and leaving go last. On two, they end the first line.
		saveButton.LayoutOrder = if layout.toolRows == 1 then 13 else 5
		exitButton.LayoutOrder = if layout.toolRows == 1 then 14 else 6
		for _, slot in slots do
			slot.button.Size = UDim2.fromOffset(layout.slot, layout.slot)
		end
		-- The search box needs a keyboard and room. A phone on its side has neither to spare.
		local sheet = layout.inventory
		search.Visible = sheet ~= nil and sheet.h >= 260
		local top = TABS_HEIGHT + (if search.Visible then 48 else 12)
		cardList.Position = UDim2.fromOffset(6, top)
		cardList.Size = UDim2.new(1, -12, 1, -top - 6)
		empty.Position = UDim2.fromOffset(12, top + 8)
		empty.Size = UDim2.new(1, -24, 0, 80)
		sizeCards()
	end

	local function card(id: string): Card
		local part = Parts.list[id]
		local button = Instance.new("TextButton")
		button.BackgroundColor3 = Ui.colors.plate
		button.BorderSizePixel = 0
		button.Text = ""
		button.ClipsDescendants = true
		Ui.corner(button, 12)
		Ui.stroke(button, nil, 3)
		local art = Instance.new("Frame")
		art.Size = UDim2.new(1, 0, 0, CARD_ART)
		art.BorderSizePixel = 0
		art.Parent = button
		Ui.art(art)
		Ui.paintArt(art, Ui.gradeColor(part.grade), Ui.tier(part.grade), false)
		local view = Ui.view(art)
		view.Size = UDim2.fromScale(1, 1)
		view.ZIndex = 3
		local count = Ui.label(art, "", 15, Ui.fonts.number)
		count.AnchorPoint = Vector2.new(1, 0)
		count.Position = UDim2.new(1, -6, 0, 3)
		count.Size = UDim2.fromOffset(40, 18)
		count.TextXAlignment = Enum.TextXAlignment.Right
		count.ZIndex = 4
		Ui.outline(count)
		local name = Ui.label(button, part.name, 14, Ui.fonts.title)
		name.Position = UDim2.fromOffset(8, CARD_ART + 4)
		name.Size = UDim2.new(1, -14, 0, 18)
		name.TextWrapped = false
		name.TextTruncate = Enum.TextTruncate.AtEnd
		local power = Ui.label(button, `POWER {UiText.number(part.power)}`, 12)
		power.AnchorPoint = Vector2.new(0, 1)
		power.Position = UDim2.new(0, 8, 1, -6)
		power.Size = UDim2.new(1, -14, 0, 14)
		power.TextColor3 = Ui.colors.dim
		power.TextWrapped = false
		button.Parent = cardList
		button.Activated:Connect(function()
			calls.pick(id)
		end)
		return { button = button, art = art, view = view, name = name, count = count, power = power }
	end

	function screen.render(view: View)
		local summary = view.summary
		local colors = Ui.colors
		if view.tool ~= shownTool then
			-- The paint panel and the part list share one place.
			shownTool = view.tool
			if shownLayout then
				screen.arrange(shownLayout)
			end
		end

		for tool, button in toolButtons do
			Ui.tint(button, if tool == view.tool then "Picked" else "Plain")
		end
		Ui.tint(mirrorButton, if view.mirror then "Picked" else "Plain")
		Ui.tint(rotateButton, if view.tool == "Build" and view.picked then "Plain" else "Off")
		Ui.tint(undoButton, if view.canUndo then "Plain" else "Off")
		Ui.tint(redoButton, if view.canRedo then "Plain" else "Off")
		saveButton.Text = if view.saving then "SAVING" elseif view.unsaved then "SAVE" else "SAVED"
		Ui.tint(saveButton, if view.saving or not view.unsaved then "Off" else "Main")
		-- Leaving is red, like every way out.
		Ui.tint(exitButton, "Danger")

		local fixes = 0
		for _, check in summary.checks do
			fixes += if check.ok then 0 else 1
		end
		local state = if summary.ready then "READY" elseif fixes == 1 then "1 TO FIX" else `{fixes} TO FIX`
		summaryButton.Text =
			`{UiText.number(summary.power)} POWER   {string.upper(summary.bracket)}   {summary.parts}/{BuildRules.MAX_PARTS} PARTS   {state}`
		summaryStripe.BackgroundColor3 = if summary.ready then colors.good else colors.bad

		powerLabel.Text = UiText.number(summary.power)
		bracketLabel.Text = string.upper(summary.bracket)
		readyLabel.Text = if summary.ready then "READY" else "NOT READY"
		readyLabel.TextColor3 = if summary.ready then colors.good else colors.bad
		for at, check in summary.checks do
			local row = checkRows[at] or checkRow(at)
			checkRows[at] = row
			row.stripe.BackgroundColor3 = if check.ok then colors.good else colors.bad
			row.name.Text = string.upper(check.name)
			row.text.Text = check.text
			row.text.TextColor3 = if check.ok then colors.dim else colors.bone
		end
		local numbers = {
			UiText.number(summary.health),
			PartInfo.number(summary.shield),
			PartInfo.number(summary.weight),
			PartInfo.number(summary.carry),
			PartInfo.number(summary.speed),
			PartInfo.number(summary.turnRate),
			PartInfo.number(summary.firepower),
		}
		for at, label in numberLabels do
			label.Text = numbers[at]
		end
		-- A mech that weighs more than it carries is slower than its parts.
		numberLabels[WEIGHT].TextColor3 = if summary.weight > summary.carry then colors.bad else colors.bone

		local picked = view.picked
		pickedTitle.Visible, pickedCard.Visible = picked ~= nil, picked ~= nil
		if picked then
			local part = Parts.list[picked]
			local name = UiText.colored(`<b>{UiText.escape(string.upper(part.name))}</b>`, Grades.colors[part.grade])
			local lines = { name }
			for _, line in PartInfo.lines(picked) do
				table.insert(lines, UiText.escape(line))
			end
			pickedText.Text = table.concat(lines, "\n")
		end
		local notes: { string } = {}
		for _, problem in summary.problems do
			table.insert(notes, UiText.colored(UiText.escape(problem), colors.bad:ToHex()))
		end
		for _, note in view.notes do
			table.insert(notes, UiText.escape(note))
		end
		notesTitle.Visible, notesCard.Visible = #notes > 0, #notes > 0
		notesText.Text = table.concat(notes, "\n")

		for at, tab in TABS do
			Ui.tint(tabButtons[at], if tab.kind == view.kind then "Picked" else "Plain")
		end
		local listed: { [string]: boolean } = {}
		for at, entry in view.entries do
			local made = cards[entry.id] or card(entry.id)
			cards[entry.id] = made
			listed[entry.id] = true
			made.button.LayoutOrder = at
			made.button.Visible = true
			made.count.Text = if entry.left == math.huge then "FREE" else `x{entry.left}`
			local isPicked = entry.id == picked
			-- A part with no copies left is faded, but can still be picked to see what it does.
			local grade = Parts.list[entry.id].grade
			local isLeft = entry.left > 0
			if made.art:GetAttribute("Left") ~= isLeft then
				made.art:SetAttribute("Left", isLeft)
				Ui.paintArt(
					made.art,
					if isLeft then Ui.gradeColor(grade) else colors.dim,
					if isLeft then Ui.tier(grade) else 0,
					isLeft
				)
			end
			-- Only listed cards build their 3D windows. A window that already shows this part is left alone.
			PartPreview.part(made.view, entry.id)
			made.button.BackgroundColor3 = if isPicked then Color3.fromHex("#3a5bc4") else colors.plate
			made.count.TextColor3 = if isLeft then colors.bone else colors.bad
			made.name.TextColor3 = if isLeft then colors.bone else colors.dim
			local stroke = made.button:FindFirstChildOfClass("UIStroke")
			if stroke then
				stroke.Color = if isPicked then colors.rust else colors.ink
				stroke.Thickness = if isPicked then 4 else 3
			end
		end
		for id, made in cards do
			if not listed[id] then
				made.button.Visible = false
			end
		end
		empty.Visible = #view.entries == 0
		empty.Text = if search.Text ~= ""
			then "No part of yours matches that."
			else "Nothing here yet. Fights, levels, crates and the shop give parts."

		table.clear(slotIds)
		for at, slot in slots do
			local id = view.slots[at]
			local part = if id then Parts.list[id] else nil
			slotIds[at] = id
			slot.name.Text = if part then part.name else ""
			slot.name.TextColor3 = if part then Ui.gradeColor(part.grade) else colors.dim
			local left = if id then view.left[id] or 0 else 0
			slot.count.Text = if not id then "" elseif left == math.huge then "FREE" else `x{left}`
			slot.count.TextColor3 = if id and (view.left[id] or 0) > 0 then colors.bone else colors.bad
			slot.stripe.BackgroundColor3 = if part then Ui.gradeColor(part.grade) else colors.steel
			slot.button.BackgroundColor3 = if id and id == picked then Color3.fromRGB(84, 52, 30) else colors.steel
			local stroke = slot.button:FindFirstChildOfClass("UIStroke")
			if stroke then
				stroke.Color = if id and id == picked then colors.rust else colors.line
			end
		end
	end

	function screen.hint(text: string, isWarning: boolean)
		hintLabel.Text = text
		hintLabel.TextColor3 = if isWarning then Ui.colors.hazard else Ui.colors.bone
		hintLabel.Visible = text ~= ""
	end

	-- Whether a place on the screen is on a panel, so the mech behind it isn't pointed at.
	function screen.covers(at: Vector2): boolean
		if shade.Visible then
			return true
		end
		for _, item in { toolbar, summaryButton, inventory, paint, stats, hotbar } do
			if inside(item, at) then
				return true
			end
		end
		return false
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

	function screen.destroy()
		root:Destroy()
	end

	return screen
end

return BuilderUi
