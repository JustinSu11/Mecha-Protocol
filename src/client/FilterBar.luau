--!strict
-- The filters over a list of parts: a search box, the grade, and the type once a kind of part is picked. GRADE and TYPE
-- each open a page of choices in the list's place. Only one question is open at a time, and only what the player has is
-- offered. What is picked stands on the button. The parts window and the builder use it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local Inventory = require(Shared:WaitForChild("Inventory"))
local Parts = require(Shared:WaitForChild("Parts"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local FilterBar = {}

export type Rect = { x: number, y: number, w: number, h: number }
export type Bar = {
	frame: Frame,
	pages: ScrollingFrame,
	-- `row` is the bar's place and `list` that of the cards, where the choices open.
	place: (row: Rect?, list: Rect?, isSmall: boolean) -> (),
	show: (kind: Parts.Kind?, choices: Inventory.Choices) -> (),
	filter: () -> Inventory.Filter,
	-- Whether the choices are open, so the list and the picked part make way.
	isOpen: () -> boolean,
	isOn: () -> boolean,
	-- Closes the choices and says whether they were open.
	close: () -> boolean,
	-- Another kind of part was picked, which has other types.
	dropType: () -> (),
}

type Page = "Type" | "Grade"
-- The letters, the width of TYPE, GRADE and CLEAR, a choice at its narrowest and its height, and the room between two
-- things and around the choices.
type Fit = {
	text: number,
	type: number,
	grade: number,
	clear: number,
	choice: number,
	tall: number,
	gap: number,
	inset: number,
}
local BIG: Fit = { text = 14, type = 160, grade = 130, clear = 74, choice = 160, tall = 44, gap = 8, inset = 16 }
local SMALL: Fit = { text = 12, type = 122, grade = 100, clear = 52, choice = 124, tall = 40, gap = 5, inset = 8 }
-- A bar narrower than this has the search box on a line of its own, if it is high enough for two.
local NARROW, TWO_LINES = 400, 70
-- Room for the scroll bar beside the choices, and the stripe in a grade's color.
local BAR, STRIPE = 8, 5

type Choice = { button: TextButton, stripe: Frame }

function FilterBar.create(parent: Instance, changed: () -> ()): Bar
	local filter: Inventory.Filter = {}
	local page: Page? = nil
	local kind: Parts.Kind? = nil
	local choices: Inventory.Choices = { types = {}, grades = {} }
	-- How wide the bar is, whether it has two lines, and how tall the choices may get.
	local fit, width, isStacked, most = BIG, 0, false, 0

	local frame = Instance.new("Frame")
	frame.Name = "Filters"
	frame.BackgroundTransparency = 1
	frame.Parent = parent
	local search = Instance.new("TextBox")
	search.BackgroundColor3 = Ui.colors.well
	search.BackgroundTransparency = Ui.PANEL_FADE
	search.BorderSizePixel = 0
	search.FontFace = Ui.fonts.body
	search.TextColor3 = Ui.colors.bone
	search.PlaceholderText = "Search parts"
	search.PlaceholderColor3 = Ui.colors.dim
	search.Text = ""
	search.ClearTextOnFocus = false
	search.TextXAlignment = Enum.TextXAlignment.Left
	Ui.stroke(search, Ui.colors.raised)
	Ui.pad(search, 10, 0)
	search.Parent = frame
	local function button(text: string): TextButton
		local made = Ui.button(frame, text)
		made.TextWrapped = false
		made.TextTruncate = Enum.TextTruncate.AtEnd
		return made
	end
	local typeButton, gradeButton, clearButton = button("Type"), button("Grade"), button("Clear")

	local pages = Instance.new("ScrollingFrame")
	pages.Name = "FilterChoices"
	pages.Selectable = false
	pages.Active = true
	pages.Visible = false
	pages.BackgroundColor3 = Ui.colors.steel
	pages.BackgroundTransparency = Ui.PANEL_FADE
	pages.BorderSizePixel = 0
	pages.CanvasSize = UDim2.new()
	pages.ScrollingDirection = Enum.ScrollingDirection.Y
	pages.ScrollBarThickness = 6
	pages.ScrollBarImageColor3 = Ui.colors.dim
	pages.Parent = parent

	local function isOn(): boolean
		return filter.search ~= nil or filter.type ~= nil or filter.grade ~= nil
	end

	-- The choices, each with what it does. They are made once and used again for the other page.
	local made: { Choice } = {}
	local picks: { () -> () } = {}
	local function choice(at: number): Choice
		local old = made[at]
		if old then
			return old
		end
		local item = Ui.button(pages, "", at)
		Ui.flat(item)
		item.TextWrapped = false
		local stripe = Instance.new("Frame")
		stripe.Size = UDim2.new(0, STRIPE, 1, 0)
		stripe.BorderSizePixel = 0
		stripe.Parent = item
		made[at] = { button = item, stripe = stripe }
		item.Activated:Connect(function()
			picks[at]()
			page = nil
			changed()
		end)
		return made[at]
	end

	local function layPage()
		pages.Visible = page ~= nil and frame.Visible
		table.clear(picks)
		local columns = GridFit.columns(width - 2 * fit.inset - BAR, fit.choice, fit.gap)
		local wide = GridFit.cell(width - 2 * fit.inset - BAR, columns, fit.gap)
		local function put(name: string, isPicked: boolean, color: Color3?, pick: () -> ())
			table.insert(picks, pick)
			local at = #picks
			local item = choice(at)
			item.button.Position = UDim2.fromOffset(
				fit.inset + (at - 1) % columns * (wide + fit.gap),
				fit.inset + (at - 1) // columns * (fit.tall + fit.gap)
			)
			item.button.Size = UDim2.fromOffset(wide, fit.tall)
			item.button.Text = name
			item.button.TextSize = Ui.text(fit.text, fit.text)
			Ui.tint(item.button, if isPicked then "Picked" else "Plain")
			item.stripe.Visible = color ~= nil
			if color then
				item.stripe.BackgroundColor3 = color
			end
		end
		if page == "Grade" then
			put("Any grade", filter.grade == nil, nil, function()
				filter.grade = nil
			end)
			for _, grade in choices.grades do
				put(Grades.shown[grade], filter.grade == grade, Ui.gradeColor(grade), function()
					filter.grade = grade
				end)
			end
		elseif page == "Type" then
			put("Any type", filter.type == nil, nil, function()
				filter.type = nil
			end)
			for _, name in choices.types do
				put(name, filter.type == name, nil, function()
					filter.type = name
				end)
			end
		end
		for at, item in made do
			item.button.Visible = at <= #picks
		end
		local rows = math.ceil(#picks / columns)
		local tall = 2 * fit.inset + rows * (fit.tall + fit.gap) - fit.gap
		pages.CanvasSize = UDim2.fromOffset(0, tall)
		pages.Size = UDim2.fromOffset(width, math.min(tall, most))
	end

	local function layBar()
		local gap, hasType = fit.gap, kind ~= nil
		-- Three on one narrow line share it.
		local widest = if isStacked or width >= NARROW then width else (width - 2 * gap) // 3
		typeButton.Visible, clearButton.Visible = hasType, isOn()
		for _, item in { typeButton, gradeButton, clearButton } do
			item.TextSize = Ui.text(fit.text, fit.text)
		end
		search.TextSize = Ui.text(fit.text, fit.text)
		-- From the right: CLEAR, GRADE, TYPE, and the search box takes the rest.
		local right = width
		local function put(item: GuiObject, wide: number, y: UDim, tall: UDim)
			item.Size = UDim2.new(UDim.new(0, wide), tall)
			item.Position = UDim2.new(UDim.new(0, right - wide), y)
			right -= wide + gap
		end
		local full, half, below = UDim.new(1, 0), UDim.new(0.5, -gap / 2), UDim.new(0.5, gap / 2)
		if isStacked then
			local grade = if hasType then (width - gap) * 46 // 100 else width
			put(gradeButton, grade, below, half)
			put(typeButton, width - gap - grade, below, half)
			right = width
		end
		if clearButton.Visible then
			put(clearButton, fit.clear, UDim.new(), if isStacked then half else full)
		end
		if not isStacked then
			put(gradeButton, math.min(fit.grade, widest), UDim.new(), full)
			if hasType then
				put(typeButton, math.min(fit.type, widest), UDim.new(), full)
			end
		end
		put(search, right, UDim.new(), if isStacked then half else full)
	end

	local function redraw()
		local name, grade = filter.type, filter.grade
		typeButton.Text = `{name or "Type"}  {if page == "Type" then "▲" else "▼"}`
		gradeButton.Text =
			`{if grade then Grades.shown[grade] else "Grade"}  {if page == "Grade" then "▲" else "▼"}`
		Ui.tint(typeButton, if name then "Picked" else "Plain")
		Ui.tint(gradeButton, if grade then "Picked" else "Plain")
		if grade then
			gradeButton.BackgroundColor3 = Ui.gradeColor(grade)
		end
		layBar()
		layPage()
	end

	local function toggle(wanted: Page)
		page = if page == wanted then nil else wanted
		pages.CanvasPosition = Vector2.zero
		changed()
	end
	typeButton.Activated:Connect(function()
		toggle("Type")
	end)
	gradeButton.Activated:Connect(function()
		toggle("Grade")
	end)
	clearButton.Activated:Connect(function()
		filter.type, filter.grade, filter.search, page = nil, nil, nil, nil
		search.Text = ""
		changed()
	end)
	search:GetPropertyChangedSignal("Text"):Connect(function()
		local said = if string.find(search.Text, "%S") then search.Text else nil
		if said ~= filter.search then
			filter.search, page = said, nil
			changed()
		end
	end)

	return {
		frame = frame,
		pages = pages,
		place = function(row: Rect?, list: Rect?, isSmall: boolean)
			frame.Visible = row ~= nil
			fit = if isSmall then SMALL else BIG
			if row and list then
				width, most = row.w, list.h
				isStacked = row.w < NARROW and row.h >= TWO_LINES
				frame.Position = UDim2.fromOffset(row.x, row.y)
				frame.Size = UDim2.fromOffset(row.w, row.h)
				pages.Position = UDim2.fromOffset(list.x, list.y)
			else
				page = nil
			end
			redraw()
		end,
		show = function(shown: Parts.Kind?, offered: Inventory.Choices)
			kind, choices = shown, offered
			redraw()
		end,
		filter = function()
			return filter
		end,
		isOpen = function()
			return page ~= nil
		end,
		isOn = isOn,
		close = function()
			if not page then
				return false
			end
			page = nil
			changed()
			return true
		end,
		dropType = function()
			filter.type, page = nil, nil
		end,
	}
end

return FilterBar
