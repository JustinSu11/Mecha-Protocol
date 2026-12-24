--!strict
-- The Settings window, from the frame "Settings" in docs/screens/ten: two volumes, how fast the view turns and fewer
-- flashes. Its button is the last in the column at the left. PlayerSettings keeps and applies the values.
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Settings = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Settings"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local SettingsScreen = {}

local pick = Ui.pick
local REFRESH_EVERY = 0.2
-- The window's row in the column at the left, below the Leaderboard.
local SLOT = 6
-- The panel's width and its room from the top, a row's height and sides, and the width of a row's controls.
local WIDE, FROM_TOP = pick(760, 640), pick(50, 0)
local ROW, SIDE, GAP, CONTROLS = pick(72, 48), pick(20, 10), pick(12, 8), pick(300, 250)
-- A panel narrower than this puts a row's words over its controls, as on an upright phone.
local STACKED, WORDS = 560, pick(46, 34)
local STEP_WIDE, BUTTON_TALL, BAR = pick(48, 40), pick(44, 38), pick(8, 6)
local NAME_TEXT, SUB_TEXT, VALUE_TEXT, STEP_TEXT, BUTTON_TEXT =
	pick(20, 14), pick(15, 11), pick(20, 14), pick(24, 18), pick(17, 13)
-- A stick has to go this far to change a value, and come back half way before it changes it again.
local STICK = 0.6
local ACTION = "SettingsSteps"

-- What a row is called here, the line below, and what stands behind its number.
type Words = { name: string, line: string, unit: string }
local ROWS: { [string]: Words } = {
	GameVolume = { name = "Game sounds", line = "Guns, hits, mechs and the arena", unit = "" },
	MenuVolume = { name = "Menus", line = "Buttons, crates and rewards", unit = "" },
	LookSpeed = { name = "Look speed", line = "How fast the view turns", unit = "%" },
	FewerFlashes = { name = "Fewer flashes", line = "Calmer explosions and hits", unit = "" },
}

local function step(id: string, direction: number)
	PlayerSettings.set(id, Settings.step(id, PlayerSettings.get(id), direction))
end

function SettingsScreen.start()
	local menu = HangarMenu.create("Settings", SLOT, false, true)
	local list = menu.panel
	local rows = list:FindFirstChildOfClass("UIListLayout")
	if rows then
		rows.HorizontalAlignment = Enum.HorizontalAlignment.Center
	end
	local space = Instance.new("Frame")
	space.BackgroundTransparency = 1
	space.Size = UDim2.fromOffset(0, FROM_TOP)
	space.Parent = list
	local panel = Ui.panel(list)
	panel.LayoutOrder = 1
	panel.AutomaticSize = Enum.AutomaticSize.Y
	Ui.list(panel, 0)

	local function text(parent: Instance, words: string, size: number, font: Font?): TextLabel
		local label = Ui.label(parent, words, size, font)
		label.TextSize = Ui.text(size, size)
		return label
	end
	local function button(parent: Instance, words: string, size: number): TextButton
		local made = Ui.button(parent, words)
		made.TextSize = Ui.text(size, size)
		return made
	end

	-- A row with a name and a line, and room for its controls at the right. `fit` moves them below on a narrow panel.
	local fits: { (stacked: boolean) -> () } = {}
	local function row(order: number, words: Words): Frame
		local holder = Instance.new("Frame")
		holder.BackgroundTransparency = 1
		holder.LayoutOrder = order
		holder.Parent = panel
		local rule = Ui.tape(holder, 1)
		rule.Visible = order > 1
		local head = Instance.new("Frame")
		head.BackgroundTransparency = 1
		head.Parent = holder
		local name = text(head, string.upper(words.name), NAME_TEXT, Ui.fonts.title)
		name.Size = UDim2.new(1, 0, 0.56, 0)
		name.TextYAlignment = Enum.TextYAlignment.Bottom
		local line = text(head, words.line, SUB_TEXT)
		line.TextColor3 = Ui.colors.dim
		line.Position = UDim2.fromScale(0, 0.56)
		line.Size = UDim2.new(1, 0, 0.44, 0)
		line.TextYAlignment = Enum.TextYAlignment.Top
		local controls = Instance.new("Frame")
		controls.BackgroundTransparency = 1
		controls.Parent = holder
		table.insert(fits, function(stacked: boolean)
			holder.Size = UDim2.new(1, 0, 0, if stacked then WORDS + ROW else ROW)
			head.Position = UDim2.fromOffset(SIDE, if stacked then 2 else 4)
			head.Size = if stacked
				then UDim2.new(1, -2 * SIDE, 0, WORDS - 2)
				else UDim2.new(1, -3 * SIDE - CONTROLS, 1, -8)
			controls.AnchorPoint = Vector2.new(1, 1)
			controls.Position = UDim2.new(1, -SIDE, 1, -(ROW - BUTTON_TALL) / 2)
			controls.Size = if stacked
				then UDim2.new(1, -2 * SIDE, 0, BUTTON_TALL)
				else UDim2.fromOffset(CONTROLS, BUTTON_TALL)
		end)
		return controls
	end

	local shows: { () -> () } = {}
	-- What left and right change while a controller has a row selected.
	local selectable: { [GuiObject]: string } = {}
	local steppers: { TextButton } = {}
	local first: GuiButton? = nil

	for order, setting in Settings.list do
		local id = setting.id
		local words = ROWS[id]
		local controls = row(order, words)
		if setting.kind == "Toggle" then
			for value, word in { "Off", "On" } do
				local choice = button(controls, string.upper(word), BUTTON_TEXT)
				choice.Size = UDim2.new(0.5, -GAP / 2, 1, 0)
				choice.Position = if value == 1 then UDim2.new() else UDim2.new(0.5, GAP / 2, 0, 0)
				choice.Activated:Connect(function()
					PlayerSettings.set(id, value - 1)
				end)
				table.insert(shows, function()
					Ui.tint(choice, if PlayerSettings.get(id) == value - 1 then "Picked" else "Plain")
				end)
			end
			continue
		end
		for _, direction in { -1, 1 } do
			local by = button(controls, if direction < 0 then "−" else "+", STEP_TEXT)
			by.Size = UDim2.new(0, STEP_WIDE, 1, 0)
			by.AnchorPoint = Vector2.new(if direction < 0 then 0 else 1, 0)
			by.Position = UDim2.fromScale(if direction < 0 then 0 else 1, 0)
			by.Activated:Connect(function()
				step(id, direction)
			end)
			table.insert(steppers, by)
		end
		-- The number and its bar, which a controller selects to change it with left and right.
		local value = Instance.new("TextButton")
		value.Name = id
		value.Text = ""
		value.BackgroundTransparency = 1
		value.Position = UDim2.fromOffset(STEP_WIDE + GAP, 0)
		value.Size = UDim2.new(1, -2 * (STEP_WIDE + GAP), 1, 0)
		value.Parent = controls
		value.NextSelectionLeft, value.NextSelectionRight = value, value
		selectable[value] = id
		first = first or value
		local number = text(value, "", VALUE_TEXT, Ui.fonts.number)
		number.Size = UDim2.new(1, 0, 1, -BAR - 6)
		number.TextXAlignment = Enum.TextXAlignment.Center
		local bar = Ui.bar(value, Ui.colors.meter)
		bar.frame.AnchorPoint = Vector2.new(0, 1)
		bar.frame.Position = UDim2.new(0, 0, 1, -2)
		bar.frame.Size = UDim2.new(1, 0, 0, BAR)
		table.insert(shows, function()
			local at = PlayerSettings.get(id)
			number.Text = `{at}{words.unit}`
			bar.set((at - setting.least) / (setting.most - setting.least))
		end)
	end

	local foot = Instance.new("Frame")
	foot.BackgroundTransparency = 1
	foot.LayoutOrder = #Settings.list + 1
	foot.Size = UDim2.new(1, 0, 0, ROW + 2)
	foot.Parent = panel
	Ui.tape(foot, 1)
	local says = text(foot, "Sets all four back to normal", SUB_TEXT)
	says.TextColor3 = Ui.colors.dim
	says.Position = UDim2.fromOffset(SIDE, 0)
	says.Size = UDim2.new(1, -3 * SIDE - pick(130, 100), 1, 0)
	local reset = button(foot, "RESET ALL", BUTTON_TEXT)
	reset.AnchorPoint = Vector2.new(1, 0.5)
	reset.Position = UDim2.new(1, -SIDE, 0.5, 0)
	reset.Size = UDim2.fromOffset(pick(130, 100), pick(44, 36))
	reset.Activated:Connect(function()
		for _, setting in Settings.list do
			PlayerSettings.set(setting.id, setting.default)
		end
	end)

	local function fit()
		local wide = math.min(WIDE, TvScale.size(list).X - 2 * SIDE)
		panel.Size = UDim2.fromOffset(wide, 0)
		for _, place in fits do
			place(wide < STACKED)
		end
	end
	list:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()

	local function show()
		for _, one in shows do
			one()
		end
		-- A controller changes a value from the number, so it doesn't stop at the two buttons beside it.
		local onPad = UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
		for _, by in steppers do
			by.Selectable = not onPad
		end
		for value in selectable do
			value.Selectable = onPad
		end
	end

	local function picked(): string?
		local selected = GuiService.SelectedObject
		return if selected and menu.isShown() then selectable[selected] else nil
	end
	-- Above the Pad's own buttons, and passed on whenever no value is selected.
	ContextActionService:BindActionAtPriority(ACTION, function(_, state, input: InputObject)
		local id = picked()
		if not id then
			return Enum.ContextActionResult.Pass
		end
		if state == Enum.UserInputState.Begin then
			step(id, if input.KeyCode == Enum.KeyCode.DPadLeft then -1 else 1)
			show()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value + 2, Enum.KeyCode.DPadLeft, Enum.KeyCode.DPadRight)
	local isPushed = false
	UserInputService.InputChanged:Connect(function(input: InputObject)
		if input.KeyCode ~= Enum.KeyCode.Thumbstick1 then
			return
		end
		local across = input.Position.X
		local id = picked()
		if math.abs(across) > STICK and not isPushed and id then
			isPushed = true
			step(id, if across < 0 then -1 else 1)
			show()
		elseif math.abs(across) < STICK / 2 then
			isPushed = false
		end
	end)

	menu.toggle.Activated:Connect(function()
		show()
		menu.show()
	end)
	Pad.onBack(menu.close, menu.hide)
	while true do
		menu.update(true)
		if menu.isShown() then
			show()
		end
		task.wait(REFRESH_EVERY)
	end
end

return SettingsScreen
