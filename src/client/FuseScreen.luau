--!strict
-- A plain screen for fusing: add ten spare parts of one grade, then pick the part of the next grade to make.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fusing = require(Shared:WaitForChild("Fusing"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))

local FuseScreen = {}

local REFRESH_EVERY = 0.2

function FuseScreen.start()
	local askSpares = assert(ReplicatedStorage:WaitForChild("SpareParts", math.huge))
	local askFuse = assert(ReplicatedStorage:WaitForChild("FuseParts", math.huge))
	if not askSpares:IsA("RemoteFunction") or not askFuse:IsA("RemoteFunction") then
		return
	end
	local menu = HangarMenu.create("Fuse parts", 1)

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
	local close = HangarMenu.button(menu.panel, "Close", 1)
	local info = HangarMenu.button(menu.panel, "", 2)
	info.AutoButtonColor = false
	info.AutomaticSize = Enum.AutomaticSize.Y
	local fuseButton = HangarMenu.button(menu.panel, "", 3)
	local clearButton = HangarMenu.button(menu.panel, "Take them all out", 4)
	local gradeButton = HangarMenu.button(menu.panel, "", 5)
	local fillButton = HangarMenu.button(menu.panel, "Add as many as I can", 6)
	local sources: { [string]: TextButton } = {}
	local targets: { [string]: TextButton } = {}

	local function refresh()
		local full = total == Fusing.COUNT
		local from, to = Grades.names[grade], Grades.names[grade + 1]
		info.Text = `{message}{total} of {Fusing.COUNT} {from}-Grade parts added.\n`
			.. (if full then `Pick the {to}-Grade part to make.` else "Parts in your saved builds aren't listed.")
		local pick = target
		fuseButton.Visible = full and pick ~= nil
		if pick then
			fuseButton.Text = `Use up these {Fusing.COUNT} parts to make 1 {Parts.list[pick].name}`
		end
		fuseButton.BackgroundColor3 = HangarMenu.PICKED
		clearButton.Visible = total > 0
		gradeButton.Visible = total == 0
		gradeButton.Text = `{from}-Grade (tap for the next grade)`
		local available = 0
		for job, row in sources do
			local id = from .. job
			local have = spares[id] or 0
			available += have
			row.Visible = not full and have > 0
			row.Text = `{Parts.list[id].name}: {used[id] or 0} of {have} added`
		end
		fillButton.Visible = not full and available > total
		for job, row in targets do
			local id = to .. job
			row.Visible = full
			row.Text = Parts.list[id].name
			row.BackgroundColor3 = if id == pick then HangarMenu.PICKED else HangarMenu.DARK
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
			message = "Your parts didn't load. Close this and try again.\n"
		end
		refresh()
	end

	for order, job in jobs do
		local source = HangarMenu.button(menu.panel, "", 10 + order)
		sources[job] = source
		source.Activated:Connect(function()
			add(Grades.names[grade] .. job, 1)
			refresh()
		end)
		local choice = HangarMenu.button(menu.panel, "", 50 + order)
		targets[job] = choice
		choice.Activated:Connect(function()
			target = Grades.names[grade + 1] .. job
			menu.panel.CanvasPosition = Vector2.zero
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
	gradeButton.Activated:Connect(function()
		-- The highest grade has nothing above it to become.
		grade = grade % (#Grades.names - 1) + 1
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
			message = "That didn't work. Try again.\n"
		elseif type(problem) == "string" then
			message = `{problem}.\n`
		else
			message = `You made 1 {Parts.list[pick].name}!\n`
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
	close.Activated:Connect(function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return FuseScreen
