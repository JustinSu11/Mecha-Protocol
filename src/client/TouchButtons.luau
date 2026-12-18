--!strict
-- Places the pilot's touch buttons, again after every turn of the screen. Does nothing without a touch screen.
local ContextActionService = game:GetService("ContextActionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TouchLayout = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("TouchLayout"))

local TouchButtons = {}

local watching = false

local function arrange()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	-- Asking for the button of an action that isn't bound logs a warning.
	local bound = ContextActionService:GetAllBoundActionInfo()
	for name in TouchLayout.spots(0) do
		if not bound[name] then
			continue
		end
		local button = ContextActionService:GetButton(name)
		local frame = button and button.Parent
		if not button or not button:IsA("GuiObject") or not frame or not frame:IsA("GuiObject") then
			continue
		end
		local spot = TouchLayout.spots(camera.ViewportSize.X - frame.AbsolutePosition.X)[name]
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
