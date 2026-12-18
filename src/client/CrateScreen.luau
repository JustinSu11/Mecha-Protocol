--!strict
-- A plain screen for opening crates until the real one is designed. The server decides what is inside.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))

local CrateScreen = {}

local REFRESH_EVERY = 0.2
local DARK = Color3.fromRGB(25, 25, 30)
local PICKED = Color3.fromRGB(190, 120, 40)
-- Cheapest first.
local FREE = { "Rustbox", "Lockbox", "Warden", "Doomsday" }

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

local function describe(id: string): string
	local part = Parts.list[id]
	return `{part.name} ({Grades.names[part.grade]}-Grade)`
end

function CrateScreen.start()
	local player = Players.LocalPlayer
	local open = assert(ReplicatedStorage:WaitForChild("OpenCrate", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	if not open:IsA("RemoteFunction") then
		return
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "Crates"
	gui.ResetOnSpawn = false
	local toggle = button(gui, "", 0)
	toggle.AnchorPoint = Vector2.new(0, 0.5)
	toggle.Position = UDim2.new(0, 10, 0.5, 0)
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

	local choice = Crates.CHOICES[1]
	local message = "Pick a type, then open a crate."
	local busy = false
	local choices: { [string]: TextButton } = {}
	local openers: { [string]: TextButton } = {}

	local function count(id: string): number
		local value = player:GetAttribute(`{id}Crates`)
		return if typeof(value) == "number" then value else 0
	end
	local close = button(panel, "Close", 1)
	local info = button(panel, "", 2)
	info.AutoButtonColor = false
	info.AutomaticSize = Enum.AutomaticSize.Y

	local function refresh()
		local total = 0
		for id, opener in openers do
			local have = count(id)
			total += have
			opener.Visible = have > 0
			opener.Text = `Open {Crates.list[id].name} ({have})`
		end
		for name, item in choices do
			item.BackgroundColor3 = if name == choice then PICKED else DARK
		end
		local within = player:GetAttribute("DoomsdayWithin")
		info.Text = `{message}\nDoomsday Crate guaranteed within {within or "?"} crates from fights`
		toggle.Text = `Crates ({total})`
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		-- The builder turns prompts off while it is open.
		local free = mech ~= nil and mech:GetAttribute("Piloted") ~= true and ProximityPromptService.Enabled
		toggle.Visible = free and not panel.Visible and (total > 0)
		panel.Visible = panel.Visible and free
	end

	for order, name in Crates.CHOICES do
		local item = button(panel, name, 10 + order)
		choices[name] = item
		item.Activated:Connect(function()
			choice = name
			refresh()
		end)
	end
	for order, id in FREE do
		local opener = button(panel, "", 20 + order)
		openers[id] = opener
		opener.Activated:Connect(function()
			if busy then
				return
			end
			busy = true
			local sent, parts = pcall(function()
				return open:InvokeServer(id, choice)
			end)
			busy = false
			if sent and type(parts) == "table" then
				local names: { string } = {}
				for _, part in parts do
					table.insert(names, describe(part))
				end
				message = "You got:\n" .. table.concat(names, "\n")
			else
				message = "That didn't open. Try again."
			end
			refresh()
		end)
	end
	toggle.Activated:Connect(function()
		panel.Visible = true
		refresh()
	end)
	close.Activated:Connect(function()
		panel.Visible = false
		refresh()
	end)
	gui.Parent = player:WaitForChild("PlayerGui")
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return CrateScreen
