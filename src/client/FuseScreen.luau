--!strict
-- The fusing window: add ten spare parts of one grade, then pick the part of the next grade to make.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fusing = require(Shared:WaitForChild("Fusing"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local FuseScreen = {}

local REFRESH_EVERY = 0.2
local STEP_WIDTH = 48

function FuseScreen.start()
	local askSpares = assert(ReplicatedStorage:WaitForChild("SpareParts", math.huge))
	local askFuse = assert(ReplicatedStorage:WaitForChild("FuseParts", math.huge))
	if not askSpares:IsA("RemoteFunction") or not askFuse:IsA("RemoteFunction") then
		return
	end
	local menu = HangarMenu.create("Fuse parts", 1)
	local panel = menu.panel

	local jobs: { string } = {}
	for job in Grades.parts do
		table.insert(jobs, job)
	end
	table.sort(jobs)

	local grade = 1
	local spares: { [string]: number } = {}
	local used: { [string]: number } = {}
	local total = 0
	local target: string? = nil
	local message = ""
	local busy = false
	local info = Ui.card(panel, 2)
	local progress = Ui.bar(panel, Ui.colors.rust)
	progress.frame.Size = UDim2.new(1, 0, 0, 10)
	progress.frame.LayoutOrder = 3
	local fuseButton = Ui.button(panel, "", 4)
	fuseButton.Size = UDim2.new(1, 0, 0, 52)
	Ui.tint(fuseButton, "Hot")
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

	local function refresh()
		local full = total == Fusing.COUNT
		local from, to = Grades.names[grade], Grades.names[grade + 1]
		local fromColor, toColor = Ui.gradeColor(grade), Ui.gradeColor(grade + 1)
		info.Text = `{message}<b>{total} of {Fusing.COUNT}</b> {UiText.colored(`{from}-Grade`, fromColor:ToHex())} parts `
			.. `added.\n`
			.. (
				if full
					then `Pick the {UiText.colored(`{to}-Grade`, toColor:ToHex())} part to make.`
					else "Parts in your saved builds aren't listed."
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
		menu.update(true)
	end

	local function clear()
		table.clear(used)
		total = 0
		target = nil
	end
	local function add(id: string, most: number)
		local more = math.min(most, (spares[id] or 0) - (used[id] or 0), Fusing.COUNT - total)
		if more > 0 then
			used[id] = (used[id] or 0) + more
			total += more
		end
	end
	local function loadSpares()
		local sent, found = pcall(function()
			return askSpares:InvokeServer()
		end)
		if sent and type(found) == "table" then
			spares = found
		else
			message = "<b>Your parts didn't load. Close this and try again.</b>\n"
		end
		refresh()
	end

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
	-- The highest grade has nothing above it to become.
	local fusable = #Grades.names - 1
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
		local sent, problem = pcall(function()
			return askFuse:InvokeServer(pick, used)
		end)
		if not sent then
			message = "<b>That didn't work. Try again.</b>\n"
		elseif type(problem) == "string" then
			message = `<b>{UiText.escape(problem)}.</b>\n`
		else
			message = `<b>You made 1 {UiText.escape(Parts.list[pick].name)}!</b>\n`
			clear()
			-- The server ignores questions that come too close together.
			task.wait(0.5)
			loadSpares()
		end
		busy = false
		refresh()
	end)
	menu.toggle.Activated:Connect(function()
		clear()
		message = ""
		menu.show()
		refresh()
		loadSpares()
	end)
	menu.close.Activated:Connect(function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return FuseScreen
