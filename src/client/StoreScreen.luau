--!strict
-- A plain store for single parts until the real shop is designed: pick a grade, then a part, then buy or sell it.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local PartPrices = require(Shared:WaitForChild("PartPrices"))
local Parts = require(Shared:WaitForChild("Parts"))

local StoreScreen = {}

local REFRESH_EVERY = 0.2
local HIGHEST_GRADE = 6
local DARK = Color3.fromRGB(25, 25, 30)
local PICKED = Color3.fromRGB(190, 120, 40)

local function button(parent: Instance, text: string, order: number): TextButton
	local made = Instance.new("TextButton")
	made.Size = UDim2.new(1, 0, 0, 44)
	made.BackgroundColor3 = DARK
	made.TextColor3 = Color3.new(1, 1, 1)
	made.Font = Enum.Font.GothamBold
	made.TextSize = 16
	made.TextWrapped = true
	made.Text = text
	made.LayoutOrder = order
	made.Parent = parent
	return made
end

function StoreScreen.start()
	local player = Players.LocalPlayer
	local trade = assert(ReplicatedStorage:WaitForChild("TradePart", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	if not trade:IsA("RemoteFunction") then
		return
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "Store"
	gui.ResetOnSpawn = false
	local toggle = button(gui, "Parts store", 0)
	toggle.AnchorPoint = Vector2.new(0, 0.5)
	toggle.Position = UDim2.new(0, 10, 0.5, 50)
	toggle.Size = UDim2.fromOffset(150, 44)
	local panel = Instance.new("ScrollingFrame")
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.fromScale(0.5, 0.5)
	panel.Size = UDim2.new(0, 340, 1, -20)
	panel.BackgroundColor3 = Color3.new(0, 0, 0)
	panel.BackgroundTransparency = 0.3
	panel.AutomaticCanvasSize = Enum.AutomaticSize.Y
	panel.CanvasSize = UDim2.new()
	panel.Visible = false
	panel.Parent = gui
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(340, 480)
	limit.Parent = panel
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 4)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = panel

	local jobs: { string } = {}
	for job in Grades.parts do
		table.insert(jobs, job)
	end
	table.sort(jobs)

	local grade = 1
	local picked: string? = nil
	local have, spare = 0, 0
	local message = ""
	local busy = false
	local close = button(panel, "Close", 1)
	local info = button(panel, "", 2)
	info.AutoButtonColor = false
	info.AutomaticSize = Enum.AutomaticSize.Y
	local buyButton = button(panel, "", 3)
	local sellButton = button(panel, "", 4)
	local gradeButton = button(panel, "", 5)
	local rows: { [string]: TextButton } = {}

	local function refresh()
		local scrap = player:GetAttribute("Scrap")
		local id = picked
		local part = id and Parts.list[id]
		info.Text = `Your Scrap: {scrap or 0}`
		if id and part then
			info.Text ..= `\n{part.name}, Power {part.power}\nYou have {have}, {spare} spare\n{message}`
			buyButton.Text = `Buy for {PartPrices.buy(id)} Scrap`
			sellButton.Text = `Sell a spare for {PartPrices.sell(id)} Scrap`
		end
		close.Text = if id then "Back" else "Close"
		buyButton.Visible = id ~= nil
		sellButton.Visible = id ~= nil and spare > 0
		gradeButton.Visible = id == nil
		gradeButton.Text = `{Grades.names[grade]}-Grade (tap for the next grade)`
		gradeButton.BackgroundColor3 = PICKED
		for job, row in rows do
			local rowId = Grades.names[grade] .. job
			row.Visible = id == nil
			row.Text = `{Parts.list[rowId].name}: {PartPrices.buy(rowId)} Scrap`
		end
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		-- The builder turns prompts off while it is open.
		local free = mech ~= nil and mech:GetAttribute("Piloted") ~= true and ProximityPromptService.Enabled
		toggle.Visible = free and not panel.Visible
		panel.Visible = panel.Visible and free
	end

	local function ask(action: string, id: string)
		if busy then
			return
		end
		busy = true
		local sent, worked, nowHave, nowSpare = pcall(function()
			return trade:InvokeServer(action, id)
		end)
		busy = false
		if sent and worked == true and type(nowHave) == "number" and type(nowSpare) == "number" then
			have, spare = nowHave, nowSpare
			message = if action == "buy" then "Bought one" elseif action == "sell" then "Sold one" else ""
		else
			message = "That didn't work. Check your Scrap and try again."
		end
		refresh()
	end

	for order, job in jobs do
		local row = button(panel, "", 10 + order)
		rows[job] = row
		row.Activated:Connect(function()
			local id = Grades.names[grade] .. job
			picked = id
			have, spare, message = 0, 0, ""
			panel.CanvasPosition = Vector2.zero
			ask("look", id)
		end)
	end
	gradeButton.Activated:Connect(function()
		grade = grade % HIGHEST_GRADE + 1
		refresh()
	end)
	buyButton.Activated:Connect(function()
		if picked then
			ask("buy", picked)
		end
	end)
	sellButton.Activated:Connect(function()
		if picked then
			ask("sell", picked)
		end
	end)
	toggle.Activated:Connect(function()
		panel.Visible = true
		refresh()
	end)
	close.Activated:Connect(function()
		panel.Visible = picked ~= nil
		picked = nil
		refresh()
	end)
	gui.Parent = player:WaitForChild("PlayerGui")
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return StoreScreen
