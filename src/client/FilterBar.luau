--!strict
-- The filters over a list of parts: a search box, the type of part and its grade. TYPE and GRADE each open a page of
-- choices in the list's place, with how many parts each one leaves. What is picked stands on the button, so nobody has
-- to open it to see why parts are missing. The parts window and the builder use it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local GridFit = require(Shared:WaitForChild("GridFit"))
local Inventory = require(Shared:WaitForChild("Inventory"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local FilterBar = {}

export type Rect = { x: number, y: number, w: number, h: number }
export type Page = "Type" | "Grade"
export type Bar = {
	frame: Frame,
	pages: ScrollingFrame,
	-- `row` is the bar's place and `list` that of the cards, where the choices open.
	place: (row: Rect?, list: Rect?, isSmall: boolean) -> (),
	show: (kind: Parts.Kind?, choices: Inventory.Choices) -> (),
	filter: () -> Inventory.Filter,
	isOpen: () -> boolean,
	isOn: () -> boolean,
	open: (page: Page?) -> (),
	clear: () -> (),
	-- Another kind of part was picked, which has other types.
	dropType: () -> (),
	-- Where a controller starts while the choices are open.
	first: () -> GuiObject?,
}

local KINDS: { { kind: Parts.Kind, name: string } } = {
	{ kind = "Weapon", name = "WEAPONS" },
	{ kind = "Movement", name = "MOVEMENT" },
	{ kind = "Structure", name = "STRUCTURE" },
	{ kind = "Utility", name = "UTILITY" },
}
-- A button's letters, the width of TYPE, GRADE and CLEAR, a choice at its narrowest and its height, a heading, and the
-- room around the choices.
type Fit = {
	text: number,
	type: number,
	grade: number,
	clear: number,
	choice: number,
	tall: number,
	head: number,
	gap: number,
	inset: number,
}
local BIG: Fit =
	{ text = 14, type = 168, grade = 138, clear = 74, choice = 150, tall = 38, head = 24, gap = 6, inset = 12 }
local SMALL: Fit =
	{ text = 12, type = 122, grade = 100, clear = 52, choice = 124, tall = 36, head = 18, gap = 5, inset = 8 }
-- A bar narrower than this has the search box on a line of its own.
local NARROW = 400
FilterBar.NARROW = NARROW
-- Room for the scroll bar beside the choices.
local BAR = 8
-- Room at each side of a choice's words.
local CHOICE_SIDES = Ui.pick(10, 7)

type Choice = { button: TextButton, count: TextLabel }

function FilterBar.create(parent: Instance, changed: () -> ()): Bar
	local filter: Inventory.Filter = {}
	local page: Page? = nil
	-- How wide the bar is, and how tall the choices may get.
	local fit, width, most = BIG, 0, 0
	local picked: GuiObject? = nil
	local redraw: () -> ()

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
	local function button(): TextButton
		local made = Ui.button(frame, "")
		made.TextWrapped = false
		made.TextTruncate = Enum.TextTruncate.AtEnd
		return made
	end
	local typeButton, gradeButton, clearButton = button(), button(), button()
	clearButton.Text = "CLEAR"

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

	local headings: { [Parts.Kind]: TextLabel } = {}
	local made: { [string]: Choice } = {}
	local function choice(key: string): Choice
		local old = made[key]
		if old then
			return old
		end
		local item = Ui.button(pages, "")
		Ui.flat(item)
		item.TextXAlignment = Enum.TextXAlignment.Left
		item.TextWrapped = false
		Ui.pad(item, CHOICE_SIDES, 0)
		local count = Ui.label(item, "", 12, Ui.fonts.number)
		count.Size = UDim2.fromScale(1, 1)
		count.TextXAlignment = Enum.TextXAlignment.Right
		local new = { button = item, count = count }
		made[key] = new
		item.Activated:Connect(function()
			local kind, value = string.match(key, "^(%a+):(.*)$")
			if kind == "Type" then
				filter.type = if value == "" then nil else value
			else
				filter.grade = tonumber(value)
			end
			page = nil
			changed()
		end)
		return new
	end

	local lastKind: Parts.Kind? = nil
	local last: Inventory.Choices = { types = {}, grades = {} }

	-- Lays out the choices from the top, a heading and then rows of buttons.
	local function layPage()
		for _, item in made do
			item.button.Visible = false
		end
		for _, heading in headings do
			heading.Visible = false
		end
		picked = nil
		if not page then
			return
		end
		local room = width - 2 * fit.inset - BAR
		local columns = GridFit.columns(room, fit.choice, fit.gap)
		local wide = GridFit.cell(room, columns, fit.gap)
		local x, y = 0, fit.inset
		local function put(key: string, name: string, count: number?, isPicked: boolean, color: Color3?)
			if x == columns then
				x, y = 0, y + fit.tall + fit.gap
			end
			local item = choice(key)
			local isNone = count == 0
			item.button.Visible = true
			item.button.Position = UDim2.fromOffset(fit.inset + x * (wide + fit.gap), y)
			item.button.Size = UDim2.fromOffset(wide, fit.tall)
			item.button.Text = string.upper(name)
			item.button.TextSize = Ui.text(fit.text, fit.text)
			item.count.Text = if count then UiText.number(count) else ""
			item.count.TextSize = Ui.text(fit.text - 1, fit.text - 1)
			local back = if isPicked then color or Ui.colors.on else Ui.colors.plate
			item.button.BackgroundColor3 = back
			item.button.TextColor3 = if isPicked then Ui.colors.ink else color or Ui.colors.bone
			item.count.TextColor3 = if isPicked then Ui.colors.ink else Ui.colors.dim
			-- One that leaves nothing is faint and can't be picked.
			item.button.Interactable = not isNone
			item.button.BackgroundTransparency = if isNone then 0.6 else 0
			item.button.TextTransparency = if isNone then 0.55 else 0
			item.count.TextTransparency = if isNone then 0.55 else 0
			if isPicked or not picked then
				picked = item.button
			end
			x += 1
		end
		if page == "Grade" then
			put("Grade:", "Any grade", nil, filter.grade == nil)
			x, y = 0, y + fit.tall + fit.gap
			for grade = #Grades.shown, 1, -1 do
				put(
					`Grade:{grade}`,
					Grades.shown[grade],
					last.grades[grade] or 0,
					filter.grade == grade,
					Ui.gradeText(grade)
				)
			end
		else
			put("Type:", "Any type", nil, filter.type == nil)
			for _, entry in KINDS do
				local types = last.types[entry.kind]
				if not types then
					continue
				end
				x, y = 0, y + fit.tall + fit.gap
				if not lastKind then
					local heading = headings[entry.kind]
					if not heading then
						heading = Ui.label(pages, entry.name, 13, Ui.fonts.title)
						heading.TextColor3 = Ui.colors.dim
						headings[entry.kind] = heading
					end
					heading.Visible = true
					heading.TextSize = Ui.text(fit.text, fit.text)
					heading.Position = UDim2.fromOffset(fit.inset, y)
					heading.Size = UDim2.fromOffset(room, fit.head)
					y += fit.head + 2
				end
				local names: { string } = {}
				for name in types do
					table.insert(names, name)
				end
				table.sort(names)
				for _, name in names do
					put(`Type:{name}`, name, types[name], filter.type == name)
				end
			end
		end
		local tall = y + fit.tall + fit.inset
		pages.CanvasSize = UDim2.fromOffset(0, tall)
		pages.Size = UDim2.fromOffset(width, math.min(tall, most))
	end

	local function isOn(): boolean
		return filter.search ~= nil or filter.type ~= nil or filter.grade ~= nil
	end

	local function layBar()
		local gap = fit.gap
		local isNarrow = width < NARROW
		local clear = if isOn() then fit.clear + gap else 0
		local tall = if isNarrow then UDim.new(0.5, -gap / 2) else UDim.new(1, 0)
		local top = if isNarrow then UDim2.new(0, 0, 0.5, gap / 2) else UDim2.new()
		local right = if isNarrow then 0 else fit.type + fit.grade + 2 * gap
		local first = if isNarrow then math.floor((width - gap) * 0.54) else fit.type
		local second = if isNarrow then width - gap - first else fit.grade
		search.Size = UDim2.new(UDim.new(1, -right - clear), tall)
		search.TextSize = Ui.text(fit.text, fit.text)
		typeButton.Size = UDim2.new(UDim.new(0, first), tall)
		typeButton.Position = UDim2.fromOffset(if isNarrow then 0 else width - right - clear + gap, 0) + top
		gradeButton.Size = UDim2.new(UDim.new(0, second), tall)
		gradeButton.Position = UDim2.fromOffset(
			if isNarrow then first + gap else width - fit.grade - clear,
			0
		) + top
		clearButton.Visible = isOn()
		clearButton.Size = UDim2.new(UDim.new(0, fit.clear), tall)
		clearButton.Position = UDim2.fromOffset(width - fit.clear, 0)
		for _, item in { typeButton, gradeButton, clearButton } do
			item.TextSize = Ui.text(fit.text, fit.text)
		end
	end

	redraw = function()
		local kindOf, grade = filter.type, filter.grade
		typeButton.Text = `{kindOf or "Type"}  {if page == "Type" then "▲" else "▼"}`
		gradeButton.Text = `{if grade then Grades.shown[grade] else "Grade"}  {if page == "Grade" then "▲" else "▼"}`
		Ui.tint(typeButton, if kindOf then "Picked" else "Plain")
		Ui.tint(gradeButton, if grade then "Picked" else "Plain")
		if grade then
			gradeButton.BackgroundColor3 = Ui.gradeColor(grade)
		end
		pages.Visible = page ~= nil and frame.Visible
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
	local function clear()
		filter = {}
		page = nil
		search.Text = ""
	end
	clearButton.Activated:Connect(function()
		clear()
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
				frame.Position = UDim2.fromOffset(row.x, row.y)
				frame.Size = UDim2.fromOffset(row.w, row.h)
				pages.Position = UDim2.fromOffset(list.x, list.y)
			else
				page = nil
			end
			redraw()
		end,
		show = function(kind: Parts.Kind?, choices: Inventory.Choices)
			lastKind, last = kind, choices
			redraw()
		end,
		filter = function()
			return filter
		end,
		isOpen = function()
			return page ~= nil
		end,
		isOn = isOn,
		open = function(wanted: Page?)
			page = wanted
			changed()
		end,
		clear = clear,
		dropType = function()
			filter.type, page = nil, nil
		end,
		first = function()
			return picked
		end,
	}
end

return FilterBar
