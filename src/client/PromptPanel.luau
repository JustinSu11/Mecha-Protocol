--!strict
-- The look of a prompt, such as CLIMB IN at the rig: a dark plate with the key in white, then what it does. HangarPrompts
-- lines them up at the bottom of the screen, and PlayerMenu puts one beside a pilot. Every ProximityPrompt in the game has
-- the Custom style, or Roblox would draw its own black one too.
local UserInputService = game:GetService("UserInputService")
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))

local PromptPanel = {}

-- In the pixels of the design's frames, on a PC and on a phone.
PromptPanel.HEIGHT = ShopUi.tall(ShopUi.pick(44, 31))
local KEY = ShopUi.pick(20, 16)
local SIDES, GAP = ShopUi.pick(14, 10), 8

-- `input` is what Roblox says the prompt is for. It only turns to a controller with the first press, and the other hints
-- already do when one connects.
local function keyName(prompt: ProximityPrompt, input: Enum.ProximityPromptInputType): string
	if KeyNames.onPad() then
		return KeyNames.pad(prompt.GamepadKeyCode)
	elseif input == Enum.ProximityPromptInputType.Touch then
		return "TAP"
	elseif input == Enum.ProximityPromptInputType.Gamepad then
		return KeyNames.pad(prompt.GamepadKeyCode)
	end
	local name = UserInputService:GetStringForKeyCode(prompt.KeyboardKeyCode)
	return if name ~= "" then name else prompt.KeyboardKeyCode.Name
end

local function isPress(input: InputObject): boolean
	return input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1
end

-- The plate of a prompt, without a parent. `Words` is the label that says what it does.
function PromptPanel.create(prompt: ProximityPrompt, input: Enum.ProximityPromptInputType): TextButton
	local button = Instance.new("TextButton")
	button.Name = prompt.Name
	button.Text = ""
	button.AutoButtonColor = false
	-- A controller presses the prompt's own button.
	button.Selectable = false
	button.BorderSizePixel = 0
	button.BackgroundColor3 = ShopUi.colors.steel
	button.BackgroundTransparency = ShopUi.PANEL_FADE
	button.Size = UDim2.fromOffset(0, PromptPanel.HEIGHT)
	ShopUi.stroke(button)
	ShopUi.pad(button, SIDES, 0)
	local row = ShopUi.list(button, GAP, true)
	row.VerticalAlignment = Enum.VerticalAlignment.Center
	ShopUi.hug(button, row, Enum.AutomaticSize.X)
	local key = ShopUi.key(button, "", KEY)
	key.LayoutOrder = 1
	KeyNames.follow(button, function()
		key.Text = keyName(prompt, input)
	end)
	local function words(name: string, size: number, font: Font?): TextLabel
		local label = ShopUi.label(button, "", size, font)
		label.Name = name
		label.TextSize = ShopUi.text(size, ShopUi.pick(size, 13))
		label.TextWrapped = false
		label.AutomaticSize = Enum.AutomaticSize.X
		label.Size = UDim2.fromScale(0, 1)
		return label
	end
	local action = words("Words", 18, ShopUi.fonts.title)
	action.LayoutOrder = 2
	local object = words("Object", 13)
	object.LayoutOrder = 3
	object.TextColor3 = ShopUi.colors.dim
	local function write()
		action.Text = string.upper(prompt.ActionText)
		-- Whose mech it is goes without saying: nobody sees another pilot's prompts.
		object.Text = if prompt:GetAttribute("Owner") == nil then prompt.ObjectText else ""
		object.Visible = object.Text ~= ""
	end
	write()
	local changes = {
		prompt:GetPropertyChangedSignal("ActionText"):Connect(write),
		prompt:GetPropertyChangedSignal("ObjectText"):Connect(write),
	}
	button.Destroying:Once(function()
		for _, change in changes do
			change:Disconnect()
		end
	end)
	-- A tap or a click counts as the key.
	button.InputBegan:Connect(function(press)
		if isPress(press) then
			prompt:InputHoldBegin()
		end
	end)
	button.InputEnded:Connect(function(press)
		if isPress(press) then
			prompt:InputHoldEnd()
		end
	end)
	return button
end

return PromptPanel
