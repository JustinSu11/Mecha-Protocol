--!strict
-- The window to pick which title to wear. The player's own pilot stays visible beside the list, with the title over
-- their head changing at once. Built to the frame in docs/screens/titles. Inventory opens it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Titles = require(Shared:WaitForChild("Titles"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local TitlesScreen = {}

local REFRESH_EVERY = 0.2
local WIDTH, GAP = 420, 12
local HEAD, ROW = 30, 54
local BUTTON_WIDTH, BUTTON_HEIGHT = 92, 38
-- Below this width the list sits in this share at the bottom, so the pilot stays visible above it.
local NARROW, LOW_SHARE = 700, 0.5

type Line = { frame: Frame, name: TextLabel, source: TextLabel, button: TextButton }

local openNow: ((() -> ()) -> ())? = nil

-- `back` runs when the player closes the window.
function TitlesScreen.open(back: () -> ())
	local show = openNow
	if show then
		show(back)
	end
end

function TitlesScreen.start()
	local player = Players.LocalPlayer
	local wear = ReplicatedStorage:WaitForChild("WearTitle", math.huge)
	if not wear or not wear:IsA("RemoteEvent") then
		return
	end
	local menu = HangarMenu.create("Titles", 1, true, true)
	-- Inventory opens this window.
	menu.toggle:Destroy()
	menu.panel.Visible = false
	local body = menu.window.body
	-- The hangar stays clear, and the player can still look around in it.
	menu.window.frame.BackgroundTransparency = 1
	menu.window.frame.Active = false

	local panel = Ui.panel(body)
	panel.Active = true
	panel.ClipsDescendants = true
	local head = Ui.label(Ui.tape(panel, HEAD), "", 15, Ui.fonts.title)
	head.Position = UDim2.fromOffset(12, 0)
	head.Size = UDim2.new(1, -24, 1, 0)
	head.TextColor3 = Ui.colors.ink
	head.TextWrapped = false
	local list = Ui.scroll(panel, 0, 0)
	list.Position = UDim2.fromOffset(0, HEAD)
	list.Size = UDim2.new(1, 0, 1, -HEAD)

	local lines: { [string]: Line } = {}
	for _, title in Titles.list do
		local frame = Instance.new("Frame")
		frame.Size = UDim2.new(1, 0, 0, ROW)
		frame.BorderSizePixel = 0
		frame.BackgroundColor3 = Ui.colors.picked
		frame.Parent = list
		local edge = Instance.new("Frame")
		edge.Size = UDim2.new(1, 0, 0, 1)
		edge.BorderSizePixel = 0
		edge.BackgroundColor3 = Ui.colors.line
		edge.Parent = frame
		local function words(text: string, size: number, font: Font, y: number, height: number): TextLabel
			local label = Ui.label(frame, text, size, font)
			label.Position = UDim2.fromOffset(12, y)
			label.Size = UDim2.new(1, -BUTTON_WIDTH - 36, 0, height)
			label.TextWrapped = false
			label.TextTruncate = Enum.TextTruncate.AtEnd
			return label
		end
		local name = words(string.upper(title.name), 18, Ui.fonts.title, 6, 24)
		local source = words(Titles.source(title.id), 14, Ui.fonts.body, 29, 18)
		source.TextColor3 = Ui.colors.dim
		local button = Ui.button(frame, "Wear")
		button.AnchorPoint = Vector2.new(1, 0.5)
		button.Position = UDim2.new(1, -12, 0.5, 0)
		button.Size = UDim2.fromOffset(BUTTON_WIDTH, BUTTON_HEIGHT)
		button.TextSize = 15
		button.Activated:Connect(function()
			-- The server checks that they have it, and the row changes once it answers.
			wear:FireServer(title.id)
		end)
		lines[title.id] = { frame = frame, name = name, source = source, button = button }
	end

	local function refresh()
		-- Each title they have is an attribute named after its key.
		local extras: { [string]: number } = {}
		for _, title in Titles.list do
			local key = Titles.key(title.id)
			if player:GetAttribute(key) ~= nil then
				extras[key] = 1
			end
		end
		local hasWeekly = player:GetAttribute("WeeklyTitle") == true
		local worn = player:GetAttribute("Title")
		for order, title in Titles.sorted(extras, hasWeekly) do
			local line = lines[title.id]
			local has = Titles.owns(extras, title.id, hasWeekly)
			local isWorn = has and worn == title.name
			line.frame.LayoutOrder = order
			line.frame.BackgroundTransparency = if isWorn then 0 else 1
			line.name.TextColor3 = if has then Ui.colors.bone else Ui.colors.dim
			line.button.Text = if isWorn then "Worn" elseif has then "Wear" else "Locked"
			line.button.Active = has and not isWorn
			line.button.AutoButtonColor = has and not isWorn
			Ui.tint(line.button, if isWorn then "Main" elseif has then "Plain" else "Off")
		end
		head.Text = `TITLES   {#Titles.owned(extras, hasWeekly)} of {#Titles.list}`

		local size = body.AbsoluteSize
		local isNarrow = size.X < NARROW
		local room = if isNarrow then size.Y * LOW_SHARE else size.Y - 2 * GAP
		local tall = math.min(HEAD + #Titles.list * ROW, room)
		panel.AnchorPoint = Vector2.new(1, if isNarrow then 1 else 0)
		panel.Position = UDim2.new(1, -GAP, if isNarrow then 1 else 0, if isNarrow then -GAP else GAP)
		panel.Size = UDim2.fromOffset(math.min(WIDTH, size.X - 2 * GAP), tall)
		menu.update(true)
	end

	local goBack: (() -> ())? = nil
	menu.close.Activated:Connect(function()
		menu.hide()
		local back = goBack
		if back then
			back()
		end
	end)
	openNow = function(back)
		goBack = back
		menu.show()
		refresh()
	end
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return TitlesScreen
