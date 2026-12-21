--!strict
-- The inventory window: every part the player owns, and a tab for fusing ten spare parts of one grade into one
-- part of the next.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fusing = require(Shared:WaitForChild("Fusing"))
local Grades = require(Shared:WaitForChild("Grades"))
local Inventory = require(Shared:WaitForChild("Inventory"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local InventoryScreen = {}

local REFRESH_EVERY = 0.2
local STEP_WIDTH = 48
local TABS = { "Parts", "Fuse" }
-- The types the list can be cut down to. A chip for all of them comes first.
local KINDS: { Parts.Kind } = { "Cpu", "Structure", "Movement", "Joint", "Arm", "Weapon", "Utility" }
local CHIPS_PER_ROW = 4
-- How much of a row is for "x3". The rest is for the part's name and its grade.
local COUNT_WIDTH = 56

function InventoryScreen.start()
	local askSpares = assert(ReplicatedStorage:WaitForChild("SpareParts", math.huge))
	local askFuse = assert(ReplicatedStorage:WaitForChild("FuseParts", math.huge))
	if not askSpares:IsA("RemoteFunction") or not askFuse:IsA("RemoteFunction") then
		return
	end
	local menu = HangarMenu.create("Inventory", 1)
	local tabButtons = Ui.tabs(menu.window.body, TABS)
	local list = menu.panel
	local panel = Ui.scroll(menu.window.body, 6, 8)
	-- Taps between its buttons must not fire the mech's weapons.
	panel.Active = true
	for _, page in { list, panel } do
		page.Position = UDim2.fromOffset(0, Ui.TABS_HEIGHT)
		page.Size = UDim2.new(1, 0, 1, -Ui.TABS_HEIGHT)
	end

	local jobs: { string } = {}
	for job in Grades.parts do
		table.insert(jobs, job)
	end
	table.sort(jobs)
	-- The highest grade has nothing above it to become.
	local fusable = #Grades.names - 1

	local tab = "Parts"
	local owned: { [string]: number } = {}
	local spares: { [string]: number } = {}
	local message = ""

	-- The list of parts.
	local kind: Parts.Kind? = nil
	local picked: string? = nil
	local about = Ui.card(list, 1)
	local fuseThese = Ui.button(list, "", 2)
	Ui.tint(fuseThese, "Main")
	Ui.section(list, "Type", 3)
	local kindGrid = Ui.grid(list, #KINDS + 1, CHIPS_PER_ROW, 4)
	local kindChips: { [string]: TextButton } = {}
	local listTitle = Ui.section(list, "Your parts", 5)
	local rows: { [string]: Ui.Row } = {}

	-- The fusing page.
	local grade = 1
	local used: { [string]: number } = {}
	local total = 0
	local target: string? = nil
	local busy = false
	local info = Ui.card(panel, 2)
	local progress = Ui.bar(panel, Ui.colors.rust)
	progress.frame.Size = UDim2.new(1, 0, 0, 10)
	progress.frame.LayoutOrder = 3
	local fuseButton = Ui.button(panel, "", 4)
	fuseButton.Size = UDim2.new(1, 0, 0, 52)
	Ui.tint(fuseButton, "Main")
	local clearButton = Ui.button(panel, "TAKE THEM ALL OUT", 5)
	-- The grade, with a button on each side to step through them.
	local gradeRow = Instance.new("Frame")
	gradeRow.Size = UDim2.new(1, 0, 0, 40)
	gradeRow.BackgroundTransparency = 1
	gradeRow.LayoutOrder = 6
	gradeRow.Parent = panel
	local gradeDown = Ui.button(gradeRow, "<")
	gradeDown.Size = UDim2.new(0, STEP_WIDTH, 1, 0)
	local gradeUp = Ui.button(gradeRow, ">")
	gradeUp.AnchorPoint = Vector2.new(1, 0)
	gradeUp.Position = UDim2.fromScale(1, 0)
	gradeUp.Size = UDim2.new(0, STEP_WIDTH, 1, 0)
	local gradeName = Ui.label(gradeRow, "", 20, Ui.fonts.title)
	gradeName.Position = UDim2.fromOffset(STEP_WIDTH, 0)
	gradeName.Size = UDim2.new(1, -2 * STEP_WIDTH, 1, 0)
	gradeName.TextXAlignment = Enum.TextXAlignment.Center
	local fillButton = Ui.button(panel, "ADD AS MANY AS I CAN", 7)
	local sourceTitle = Ui.section(panel, "Your spare parts", 9)
	local targetTitle = Ui.section(panel, "Pick the part to make", 49)
	local sources: { [string]: Ui.Row } = {}
	local targets: { [string]: Ui.Row } = {}

	local function clear()
		table.clear(used)
		total = 0
		target = nil
	end

	local function refreshFuse()
		local full = total == Fusing.COUNT
		local from, to = Grades.names[grade], Grades.names[grade + 1]
		local fromColor, toColor = Ui.gradeColor(grade), Ui.gradeColor(grade + 1)
		info.Text = `{message}<b>{total} of {Fusing.COUNT}</b> {UiText.colored(`{from}-Grade`, fromColor:ToHex())} parts `
			.. `added.\n`
			.. (
				if full
					then `Pick the {UiText.colored(`{to}-Grade`, toColor:ToHex())} part to make.`
					else "Parts on your saved builds aren't listed."
			)
		progress.set(total / Fusing.COUNT, if full then Ui.colors.good else Ui.colors.rust)
		local pick = target
		fuseButton.Visible = full and pick ~= nil
		if pick then
			fuseButton.Text = `FUSE {Fusing.COUNT} PARTS INTO 1 {string.upper(Parts.list[pick].name)}`
		end
		clearButton.Visible = total > 0
		gradeRow.Visible = total == 0
		gradeName.Text = string.upper(`{from}-Grade`)
		gradeName.TextColor3 = fromColor
		local available = 0
		for job, row in sources do
			local id = from .. job
			local have = spares[id] or 0
			available += have
			row.button.Visible = not full and have > 0
			row.stripe.BackgroundColor3 = fromColor
			Ui.fillRow(row, Parts.list[id].name, `{used[id] or 0} of {have} added`, "+1")
		end
		sourceTitle.Visible = not full
		sourceTitle.Text = if available > 0
			then "YOUR SPARE PARTS"
			else string.upper(`No spare {from}-Grade parts. Try another grade.`)
		fillButton.Visible = not full and available > total
		targetTitle.Visible = full
		for job, row in targets do
			local id = to .. job
			row.button.Visible = full
			row.stripe.BackgroundColor3 = toColor
			row.title.TextColor3 = toColor
			Ui.fillRow(row, Parts.list[id].name, `{to}-Grade {string.lower(Parts.list[id].kind)}`, "")
			Ui.pickRow(row, id == pick)
		end
	end

	-- Whether fusing could use the picked part: it has a spare copy and a grade above it.
	local function canFuse(id: string): boolean
		return (spares[id] or 0) > 0 and Parts.list[id].grade <= fusable
	end

	local function refreshList()
		local ids = Inventory.stock(owned, kind)
		local pick = picked
		if pick and not table.find(ids, pick) then
			pick, picked = nil, nil
		end
		local count, kinds = 0, 0
		for id, have in owned do
			if Parts.list[id] and have > 0 then
				count += have
				kinds += 1
			end
		end
		if pick then
			local part = Parts.list[pick]
			local color = Ui.gradeColor(part.grade):ToHex()
			local lines = PartInfo.lines(pick)
			lines[1] = UiText.colored(lines[1], color)
			local have, spare = owned[pick] or 0, spares[pick] or 0
			about.Text = `<font size="19"><b>{UiText.colored(string.upper(part.name), color)}</b></font>\n`
				.. table.concat(lines, "\n")
				.. `\n<b>You own {have}.</b> {spare} spare, {have - spare} on your saved builds.`
			fuseThese.Text = string.upper(`Fuse {Grades.names[part.grade]}-Grade parts`)
		else
			about.Text = `{message}<b>{UiText.number(count)} parts</b> of {kinds} kinds. Tap one to see what it does.\n`
				.. `A spare part is one no saved build needs. {Fusing.COUNT} spares of one grade fuse into `
				.. `1 part of the next.`
		end
		fuseThese.Visible = pick ~= nil and canFuse(pick)
		for name, chip in kindChips do
			Ui.tint(chip, if name == (kind or "All") then "Picked" else "Plain")
		end
		listTitle.Text = if #ids > 0
			then "YOUR PARTS"
			elseif kind then "YOU OWN NO PARTS OF THIS TYPE"
			else "YOUR PARTS HAVEN'T LOADED YET"
		for _, row in rows do
			row.button.Visible = false
		end
		for at, id in ids do
			local row = rows[id]
			if not row then
				local made = Ui.row(list, 0, COUNT_WIDTH)
				made.value.TextColor3 = Ui.colors.bone
				made.button.Activated:Connect(function()
					picked = if picked == id then nil else id
					message = ""
					list.CanvasPosition = Vector2.zero
					refreshList()
				end)
				rows[id] = made
				row = made
			end
			local part = Parts.list[id]
			local color = Ui.gradeColor(part.grade)
			local spare = spares[id] or 0
			row.button.LayoutOrder = 10 + at
			row.button.Visible = true
			row.stripe.BackgroundColor3 = color
			row.title.TextColor3 = color
			Ui.fillRow(row, part.name, `{PartInfo.short(id)}, {spare} spare`, `x{owned[id]}`)
			Ui.pickRow(row, id == pick)
		end
	end

	local function refresh()
		for name, button in tabButtons do
			Ui.tint(button, if name == tab then "Picked" else "Plain")
		end
		list.Visible = tab == "Parts"
		panel.Visible = tab == "Fuse"
		if tab == "Parts" then
			refreshList()
		else
			refreshFuse()
		end
	end

	local function add(id: string, most: number)
		local more = math.min(most, (spares[id] or 0) - (used[id] or 0), Fusing.COUNT - total)
		if more > 0 then
			used[id] = (used[id] or 0) + more
			total += more
		end
	end
	-- Returns whether the parts arrived.
	local function load(): boolean
		local sent, spare, all = pcall(function()
			return askSpares:InvokeServer()
		end)
		local loaded = sent and type(spare) == "table" and type(all) == "table"
		if loaded then
			spares, owned = spare, all
		else
			message = "<b>Your parts didn't load. Close this and try again.</b>\n"
		end
		refresh()
		return loaded
	end
	local function openTab(name: string)
		if busy then
			return
		end
		tab = name
		message = ""
		clear()
		refresh()
	end

	for _, name in TABS do
		tabButtons[name].Activated:Connect(function()
			openTab(name)
		end)
	end
	local function addChip(name: string, order: number, shows: Parts.Kind?)
		local chip = Ui.button(kindGrid, string.upper(name), order)
		chip.TextSize = 14
		kindChips[name] = chip
		chip.Activated:Connect(function()
			kind = shows
			refreshList()
		end)
	end
	addChip("All", 0, nil)
	for order, name in KINDS do
		addChip(name, order, name)
	end
	fuseThese.Activated:Connect(function()
		local pick = picked
		if pick and canFuse(pick) then
			openTab("Fuse")
			grade = Parts.list[pick].grade
			add(pick, 1)
			refresh()
		end
	end)

	for order, job in jobs do
		local source = Ui.row(panel, 10 + order)
		source.value.TextColor3 = Ui.colors.rust
		sources[job] = source
		source.button.Activated:Connect(function()
			add(Grades.names[grade] .. job, 1)
			refresh()
		end)
		local choice = Ui.row(panel, 50 + order)
		targets[job] = choice
		choice.button.Activated:Connect(function()
			target = Grades.names[grade + 1] .. job
			panel.CanvasPosition = Vector2.zero
			refresh()
		end)
	end
	fillButton.Activated:Connect(function()
		for _, job in jobs do
			add(Grades.names[grade] .. job, Fusing.COUNT)
		end
		refresh()
	end)
	clearButton.Activated:Connect(function()
		if not busy then
			clear()
			refresh()
		end
	end)
	gradeDown.Activated:Connect(function()
		grade = (grade - 2) % fusable + 1
		refresh()
	end)
	gradeUp.Activated:Connect(function()
		grade = grade % fusable + 1
		refresh()
	end)
	fuseButton.Activated:Connect(function()
		local pick = target
		if busy or not pick then
			return
		end
		busy = true
		message = "<b>Fusing...</b>\n"
		refresh()
		local sent, problem = pcall(function()
			return askFuse:InvokeServer(pick, used)
		end)
		if not sent then
			message = "<b>That didn't work. Try again.</b>\n"
		elseif type(problem) == "string" then
			message = `<b>{UiText.escape(problem)}.</b>\n`
		else
			clear()
			-- The server ignores questions that come too close together.
			task.wait(0.5)
			-- The good news waits until the tabs work again, so the first tap after it counts.
			if load() then
				message = `<b>You made 1 {UiText.escape(Parts.list[pick].name)}!</b>\n`
			end
		end
		busy = false
		refresh()
	end)
	menu.toggle.Activated:Connect(function()
		tab, picked, message = "Parts", nil, ""
		clear()
		menu.show()
		refresh()
		load()
	end)
	menu.close.Activated:Connect(function()
		menu.hide()
	end)
	while true do
		menu.update(true)
		-- The fusing page shows counts that change with every tap, and the list only changes when it is told to.
		if menu.isShown() and tab == "Fuse" then
			refreshFuse()
		end
		task.wait(REFRESH_EVERY)
	end
end

return InventoryScreen
