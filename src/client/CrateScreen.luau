--!strict
-- A plain screen for opening and buying crates until the real shop is designed. The server decides what is inside.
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

-- Whole numbers stay short, and small chances keep every digit.
local function percent(value: number): string
	return (string.gsub(string.gsub(string.format("%.4f", value), "0+$", ""), "%.$", "")) .. "%"
end

-- Every part a crate can hold for a choice, with its exact odds.
local function describeOdds(id: string, choice: string): string
	local main, extra = Crates.chances(Crates.list[id], choice)
	local lines = { `{Crates.list[id].name} odds`, `One {string.lower(choice)} part:` }
	for _, chance in main do
		table.insert(lines, `{percent(chance.percent)} {describe(chance.id)}`)
	end
	table.insert(lines, "And three structure parts, each one:")
	for _, chance in extra do
		table.insert(lines, `{percent(chance.percent)} {describe(chance.id)}`)
	end
	return table.concat(lines, "\n")
end

function CrateScreen.start()
	local player = Players.LocalPlayer
	local open = assert(ReplicatedStorage:WaitForChild("OpenCrate", math.huge))
	local buy = assert(ReplicatedStorage:WaitForChild("BuyCrate", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	if not open:IsA("RemoteFunction") or not buy:IsA("RemoteFunction") then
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
	-- The crate whose odds are on the screen. Players can only buy from there, so they always see the odds first.
	local viewing: string? = nil
	local choices: { [string]: TextButton } = {}
	local openers: { [string]: TextButton } = {}
	local sellers: { [string]: TextButton } = {}

	local function count(id: string): number
		local value = player:GetAttribute(`{id}Crates`)
		return if typeof(value) == "number" then value else 0
	end
	local close = button(panel, "Close", 1)
	local info = button(panel, "", 15)
	info.AutoButtonColor = false
	info.AutomaticSize = Enum.AutomaticSize.Y

	local buyButton = button(panel, "", 3)
	local function scrap(): number
		local value = player:GetAttribute("Scrap")
		return if typeof(value) == "number" then value else 0
	end

	local function refresh()
		local canBuy = player:GetAttribute("CanBuyCrates") == true
		for id, seller in sellers do
			seller.Visible = canBuy and not viewing
			seller.Text = `{Crates.list[id].name}: odds and price ({Crates.list[id].price} Scrap)`
		end
		close.Text = if viewing then "Back" else "Close"
		buyButton.Visible = viewing ~= nil
		local total = 0
		for id, opener in openers do
			local have = count(id)
			total += have
			opener.Visible = have > 0 and not viewing
			opener.Text = `Open {Crates.list[id].name} ({have})`
		end
		for name, item in choices do
			item.BackgroundColor3 = if name == choice then PICKED else DARK
		end
		local within = player:GetAttribute("DoomsdayWithin")
		if viewing then
			buyButton.Text = `Buy for {Crates.list[viewing].price} Scrap (you have {scrap()})`
			info.Text = describeOdds(viewing, choice)
		else
			info.Text = `Your Scrap: {scrap()}\n{message}`
				.. `\nDoomsday Crate guaranteed within {within or "?"} crates from fights`
		end
		toggle.Text = `Crates ({total})`
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		-- The builder turns prompts off while it is open.
		local free = mech ~= nil and mech:GetAttribute("Piloted") ~= true and ProximityPromptService.Enabled
		toggle.Visible = free and not panel.Visible and (total > 0 or canBuy)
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
	for order, id in FREE do
		if not Crates.list[id].price then
			continue
		end
		local seller = button(panel, "", 30 + order)
		sellers[id] = seller
		seller.Activated:Connect(function()
			viewing = id
			panel.CanvasPosition = Vector2.zero
			refresh()
		end)
	end
	buyButton.Activated:Connect(function()
		local id = viewing
		if busy or not id then
			return
		end
		busy = true
		local sent, bought = pcall(function()
			return buy:InvokeServer(id)
		end)
		busy = false
		local name = Crates.list[id].name
		message = if sent and bought == true then `You bought a {name}.` else `You can't buy a {name} right now.`
		viewing = nil
		refresh()
	end)
	toggle.Activated:Connect(function()
		panel.Visible = true
		refresh()
	end)
	close.Activated:Connect(function()
		panel.Visible = viewing ~= nil
		viewing = nil
		refresh()
	end)
	gui.Parent = player:WaitForChild("PlayerGui")
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return CrateScreen
