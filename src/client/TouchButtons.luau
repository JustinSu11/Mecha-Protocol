--!strict
-- Places the pilot's touch buttons, again after every turn of the screen. Does nothing without a touch screen.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local FirstFight = require(Shared:WaitForChild("FirstFight"))
local TouchLayout = require(Shared:WaitForChild("TouchLayout"))

local TouchButtons = {}

-- The buttons this places, by the name of their action.
local ACTIONS = { "Ability", "Boost", "Repair", "Fire", "Skate", "Sink", "Emote" }

local watching = false

export type Handler = (string, Enum.UserInputState, InputObject) -> Enum.ContextActionResult?
type Binding = { title: string, withButton: boolean, handler: Handler, inputs: { Enum.KeyCode | Enum.UserInputType } }

-- Every action bound through `bind`, so it can be bound again when the player switches input.
local bindings: { [string]: Binding } = {}
local following = false

-- What there is around Roblox's frame for the buttons.
local function roomAround(frame: GuiObject, camera: Camera): TouchLayout.Room
	local corner = frame.AbsolutePosition
	local screen = frame:FindFirstAncestorWhichIsA("ScreenGui")
	local top = if screen then screen.AbsolutePosition.Y else 0
	local height = if screen then screen.AbsoluteSize.Y else camera.ViewportSize.Y
	local gui = Players.LocalPlayer:FindFirstChildWhichIsA("PlayerGui")
	local jump = gui and gui:FindFirstChild("JumpButton", true)
	local spot: TouchLayout.Spot? = nil
	if jump and jump:IsA("GuiObject") and jump.AbsoluteSize.X > 0 then
		jump:AddTag(Ui.CONTROL)
		spot = { x = jump.AbsolutePosition.X - corner.X, y = jump.AbsolutePosition.Y - corner.Y }
	end
	return {
		width = camera.ViewportSize.X - corner.X,
		top = top - corner.Y,
		bottom = top + height - corner.Y,
		jump = spot,
	}
end

local function arrange()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	-- Asking for the button of an action that isn't bound logs a warning.
	local bound = ContextActionService:GetAllBoundActionInfo()
	for _, name in ACTIONS do
		if not bound[name] then
			continue
		end
		local button = ContextActionService:GetButton(name)
		local frame = button and button.Parent
		if not button or not button:IsA("GuiObject") or not frame or not frame:IsA("GuiObject") then
			continue
		end
		local spot = TouchLayout.spots(roomAround(frame, camera))[name]
		button:AddTag(Ui.CONTROL)
		button.Size = UDim2.fromOffset(TouchLayout.SIZE, TouchLayout.SIZE)
		ContextActionService:SetPosition(name, UDim2.fromOffset(spot.x, spot.y))
		local title = button:FindFirstChildWhichIsA("TextLabel")
		if title then
			title.AnchorPoint = Vector2.new(0.5, 0.5)
			title.Position = UDim2.fromScale(0.5, 0.5)
			title.Size = UDim2.fromScale(1, 1)
			title.TextSize = 14
		end
	end
end

-- Roblox moves its own frame a moment after the screen changes.
local function arrangeSoon()
	arrange()
	for _ = 1, 2 do
		RunService.PreRender:Wait()
	end
	arrange()
end

-- Where the buttons are now, in pixels from `corner`. Empty without a touch screen.
function TouchButtons.boxes(corner: Vector2): { FirstFight.Box }
	local boxes: { FirstFight.Box } = {}
	local bound = ContextActionService:GetAllBoundActionInfo()
	for _, name in ACTIONS do
		local button = if bound[name] then ContextActionService:GetButton(name) else nil
		if button and button:IsA("GuiObject") and button.Visible then
			local at, size = button.AbsolutePosition - corner, button.AbsoluteSize
			table.insert(boxes, { left = at.X, right = at.X + size.X, top = at.Y, bottom = at.Y + size.Y })
		end
	end
	return boxes
end

-- Roblox only makes an action's touch button if the player is on touch when it is bound. A player who switches to
-- touch while piloting, such as a tablet with a keyboard, gets the buttons by binding everything again.
local function bindAgain()
	local bound = ContextActionService:GetAllBoundActionInfo()
	for name, binding in bindings do
		if not bound[name] then
			bindings[name] = nil
			continue
		end
		ContextActionService:UnbindAction(name)
		ContextActionService:BindAction(name, binding.handler, binding.withButton, table.unpack(binding.inputs))
		ContextActionService:SetTitle(name, binding.title)
	end
	task.spawn(arrangeSoon)
end

-- Binds an action with its touch button and the button's title, and places the button.
function TouchButtons.bind(
	name: string,
	title: string,
	withButton: boolean,
	handler: Handler,
	...: Enum.KeyCode | Enum.UserInputType
)
	bindings[name] = { title = title, withButton = withButton, handler = handler, inputs = { ... } }
	ContextActionService:BindAction(name, handler, withButton, ...)
	ContextActionService:SetTitle(name, title)
	if not following then
		following = true
		UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(bindAgain)
	end
	TouchButtons.arrange()
end

-- Call after binding an action that has a button.
function TouchButtons.arrange()
	local camera = workspace.CurrentCamera
	if camera and not watching then
		watching = true
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(arrangeSoon)
	end
	task.spawn(arrangeSoon)
end

return TouchButtons
