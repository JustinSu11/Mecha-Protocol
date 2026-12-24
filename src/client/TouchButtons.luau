--!strict
-- The pilot's touch buttons. They are our own instead of the ones Roblox makes for a bound action: Roblox only loads
-- its script for those when the game starts on a touch screen, so a player who switched to touch later got none, and
-- asking for one waited forever.
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local FirstFight = require(Shared:WaitForChild("FirstFight"))
local TouchLayout = require(Shared:WaitForChild("TouchLayout"))

local TouchButtons = {}

-- The pictures of Roblox's own action buttons, so ours look the same.
local UP, DOWN = "rbxassetid://97166444", "rbxassetid://97166756"
-- Fire looks different, so a thumb finds it first: a red disc with a white ring, darker while it is held.
local FIRE, FIRE_UP, FIRE_DOWN = "Fire", Ui.colors.bad, Ui.colors.bad:Lerp(Ui.colors.ink, 0.4)

export type Handler = (string, Enum.UserInputState, InputObject) -> Enum.ContextActionResult?
-- `finger` is the touch that holds the button down, also after it slid off.
type Button = { image: ImageButton, handler: Handler, finger: InputObject? }

local buttons: { [string]: Button } = {}
local gui: ScreenGui? = nil
-- The same part of the screen that Roblox uses for its buttons. TouchLayout counts from its corner.
local area = Instance.new("Frame")

-- What there is around the frame of the buttons.
local function roomAround(frame: GuiObject, camera: Camera): TouchLayout.Room
	local corner = TvScale.at(frame.AbsolutePosition)
	local screen = frame:FindFirstAncestorWhichIsA("ScreenGui")
	local top = if screen then TvScale.at(screen.AbsolutePosition).Y else 0
	local height = if screen then TvScale.size(screen).Y else TvScale.at(camera.ViewportSize).Y
	local playerGui = Players.LocalPlayer:FindFirstChildWhichIsA("PlayerGui")
	local jump = playerGui and playerGui:FindFirstChild("JumpButton", true)
	local spot: TouchLayout.Jump? = nil
	if jump and jump:IsA("GuiObject") and jump.AbsoluteSize.X > 0 then
		jump:AddTag(Ui.CONTROL)
		local at = TvScale.at(jump.AbsolutePosition) - corner
		spot = { x = at.X, y = at.Y, size = TvScale.size(jump).Y }
	end
	return {
		width = TvScale.at(camera.ViewportSize).X - corner.X,
		top = top - corner.Y,
		bottom = top + height - corner.Y,
		jump = spot,
	}
end

local function arrange()
	local camera = workspace.CurrentCamera
	if not camera or not gui then
		return
	end
	local spots = TouchLayout.spots(roomAround(area, camera))
	for name, button in buttons do
		local spot = spots[name]
		button.image.Position = UDim2.fromOffset(spot.x, spot.y)
		button.image.Size = UDim2.fromOffset(spot.size, spot.size)
	end
end

-- Roblox moves Jump a moment after the screen changes.
local function arrangeSoon()
	arrange()
	for _ = 1, 2 do
		RunService.PreRender:Wait()
	end
	arrange()
end

local function refresh()
	if gui then
		gui.Enabled = UserInputService.PreferredInput == Enum.PreferredInput.Touch and GuiService.TouchControlsEnabled
	end
	task.spawn(arrangeSoon)
end

local function paint(name: string, image: ImageButton, isHeld: boolean)
	if name == FIRE then
		image.BackgroundColor3 = if isHeld then FIRE_DOWN else FIRE_UP
	else
		image.Image = if isHeld then DOWN else UP
	end
end

local function release(name: string, button: Button, state: Enum.UserInputState)
	local finger = button.finger
	if finger then
		button.finger = nil
		paint(name, button.image, false)
		button.handler(name, state, finger)
	end
end

-- Makes the screen for the buttons with the first one, and follows everything that shows or moves them.
local function open(): ScreenGui
	local made = Instance.new("ScreenGui")
	TvScale.fit(made)
	made.Name = "PilotButtons"
	made.ResetOnSpawn = false
	area.BackgroundTransparency = 1
	area.Position = UDim2.fromScale(0.7, 0.5)
	area.Size = UDim2.fromScale(0.3, 0.5)
	area.Parent = made
	gui = made
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(refresh)
	GuiService:GetPropertyChangedSignal("TouchControlsEnabled"):Connect(refresh)
	made:GetPropertyChangedSignal("AbsoluteSize"):Connect(refresh)
	-- A finger that slid off its button still lets go of it.
	UserInputService.InputEnded:Connect(function(input)
		for name, button in buttons do
			if button.finger == input then
				release(name, button, Enum.UserInputState.End)
			end
		end
	end)
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	-- Jump can come after our buttons when the player switches to touch.
	playerGui.DescendantAdded:Connect(function(item)
		if item.Name == "JumpButton" then
			task.spawn(arrangeSoon)
		end
	end)
	made.Parent = playerGui
	return made
end

local function addButton(name: string, title: string, handler: Handler)
	local image = Instance.new("ImageButton")
	image.Name = name
	image.BackgroundTransparency = if name == FIRE then 0.15 else 1
	image.AutoButtonColor = false
	paint(name, image, false)
	image:AddTag(Ui.CONTROL)
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.SourceSansBold
	label.Size = UDim2.fromScale(1, 1)
	label.Text = title
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextSize = 14
	label.TextStrokeTransparency = 0
	label.TextWrapped = true
	if name == FIRE then
		-- 9999 makes it round at any size.
		Ui.corner(image, 9999)
		Ui.stroke(image, Ui.colors.bone, 3)
		label.FontFace = Ui.fonts.title
		label.Text = string.upper(title)
		label.TextSize = 22
	end
	label.Parent = image
	local button: Button = { image = image, handler = handler, finger = nil }
	buttons[name] = button
	image.InputBegan:Connect(function(input)
		local isPress = input.UserInputType == Enum.UserInputType.Touch
			and input.UserInputState == Enum.UserInputState.Begin
		if isPress and not button.finger then
			button.finger = input
			paint(name, image, true)
			handler(name, Enum.UserInputState.Begin, input)
		end
	end)
	image.Parent = area
end

-- Where the buttons are now, in offset pixels from `corner`, which is in screen pixels. Empty while the player isn't on touch.
function TouchButtons.boxes(corner: Vector2): { FirstFight.Box }
	local boxes: { FirstFight.Box } = {}
	if not gui or not gui.Enabled then
		return boxes
	end
	for _, button in buttons do
		if not button.image.Visible then
			continue
		end
		local at, size = TvScale.at(button.image.AbsolutePosition - corner), TvScale.size(button.image)
		table.insert(boxes, { left = at.X, right = at.X + size.X, top = at.Y, bottom = at.Y + size.Y })
	end
	return boxes
end

-- Ends an action from `bind`, and takes its button away. A finger on the button lets go first.
function TouchButtons.unbind(name: string)
	ContextActionService:UnbindAction(name)
	local button = buttons[name]
	if button then
		buttons[name] = nil
		button.image:Destroy()
		release(name, button, Enum.UserInputState.Cancel)
	end
end

-- Shows or hides the touch button of an action. Its keys keep working. A finger on a button that goes lets go first.
function TouchButtons.show(name: string, isShown: boolean)
	local button = buttons[name]
	if button and button.image.Visible ~= isShown then
		button.image.Visible = isShown
		if not isShown then
			release(name, button, Enum.UserInputState.Cancel)
		end
	end
end

-- Binds an action to its keys, and gives it a touch button with a title if `withButton`.
function TouchButtons.bind(
	name: string,
	title: string,
	withButton: boolean,
	handler: Handler,
	...: Enum.KeyCode | Enum.UserInputType
)
	TouchButtons.unbind(name)
	ContextActionService:BindAction(name, handler, false, ...)
	if withButton then
		gui = gui or open()
		addButton(name, title, handler)
		refresh()
	end
end

return TouchButtons
