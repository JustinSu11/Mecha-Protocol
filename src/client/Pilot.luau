--!strict
-- Lets the player drive their mech once the server marks it as piloted, and leave it again.
-- The server names each mech after its pilot's user ID.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local MechDrive = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MechDrive"))

local Trigger = require(script.Parent:WaitForChild("Trigger"))

local Pilot = {}

-- How far the camera sits from the mech, in studs.
local NEAREST, FARTHEST = 140, 320
local HOLD_VIEW = 0.5

-- A button for leaving the mech. It hides during a match, when nobody can leave.
local function addLeaveButton(mech: Model): ScreenGui
	local gui = Instance.new("ScreenGui")
	gui.Name = "LeaveMech"
	gui.ResetOnSpawn = false
	local button = Instance.new("TextButton")
	button.AnchorPoint = Vector2.new(0, 0.5)
	button.Position = UDim2.new(0, 10, 0.5, 0)
	button.Size = UDim2.fromOffset(150, 44)
	button.BackgroundColor3 = Color3.fromRGB(25, 25, 30)
	button.TextColor3 = Color3.new(1, 1, 1)
	button.Font = Enum.Font.GothamBold
	button.TextSize = 16
	button.Text = "Leave mech (X)"
	button.Parent = gui
	local function leave()
		local ask = ReplicatedStorage:FindFirstChild("LeaveMech")
		if ask and ask:IsA("RemoteEvent") then
			ask:FireServer()
		end
	end
	button.Activated:Connect(leave)
	ContextActionService:BindAction("LeaveMech", function(_, state)
		if state == Enum.UserInputState.Begin then
			leave()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.KeyCode.X, Enum.KeyCode.ButtonY)
	local function refresh()
		gui.Enabled = mech:GetAttribute("InMatch") ~= true
	end
	mech:GetAttributeChangedSignal("InMatch"):Connect(refresh)
	refresh()
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return gui
end

-- One key starts and stops a repair. Phones get a button for it.
local function bindRepair()
	ContextActionService:BindAction("Repair", function(_, state)
		local ask = ReplicatedStorage:FindFirstChild("Repair")
		if state == Enum.UserInputState.Begin and ask and ask:IsA("RemoteEvent") then
			ask:FireServer()
		end
		return Enum.ContextActionResult.Sink
	end, true, Enum.KeyCode.R, Enum.KeyCode.ButtonX)
	ContextActionService:SetTitle("Repair", "Repair")
	ContextActionService:SetPosition("Repair", UDim2.fromOffset(26, 80))
end

-- Puts the camera behind the mech, looking the way it faces. Roblox's camera can still be starting up and turn it
-- back, so this holds for a moment.
local function lookAhead(mech: Model, root: BasePart, camera: Camera)
	if not game:IsLoaded() then
		game.Loaded:Wait()
	end
	local holdUntil = os.clock() + HOLD_VIEW
	while mech.Parent and os.clock() < holdUntil do
		local middle = root.Position
		camera.CFrame = CFrame.lookAt(middle - root.CFrame.LookVector * NEAREST + Vector3.yAxis * 40, middle)
		RunService.PreRender:Wait()
	end
end

local function pilot(mech: Model)
	local player = Players.LocalPlayer
	local root = mech:WaitForChild("Root")
	local camera = workspace.CurrentCamera
	if not root:IsA("BasePart") or not camera then
		return
	end
	local near, far, subject = player.CameraMinZoomDistance, player.CameraMaxZoomDistance, camera.CameraSubject
	-- Raise the far limit first, because the near one can't go above it.
	player.CameraMaxZoomDistance = FARTHEST
	player.CameraMinZoomDistance = NEAREST
	camera.CameraSubject = root
	task.spawn(lookAhead, mech, root, camera)
	task.spawn(Trigger.arm, mech)
	local leaveButton = addLeaveButton(mech)
	bindRepair()

	local boosting = false
	ContextActionService:BindAction("Boost", function(_, state)
		boosting = state == Enum.UserInputState.Begin
		return Enum.ContextActionResult.Sink
	end, true, Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonL2)
	ContextActionService:SetTitle("Boost", "Boost")
	-- Roblox's own spots for these buttons run off a phone's screen and cover Jump.
	ContextActionService:SetPosition("Boost", UDim2.fromOffset(26, 16))

	local facing = root.CFrame.LookVector
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		-- The lift turns the mech when it moves it to its spawn point, so the camera turns with it.
		if not root.Anchored then
			facing = root.CFrame.LookVector
		elseif root.CFrame.LookVector:Dot(facing) < 0.99 then
			facing = root.CFrame.LookVector
			task.spawn(lookAhead, mech, root, camera)
		end
		-- The default controls turn keys, sticks and touch into this, even while the pilot stands still.
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local direction = if humanoid then humanoid.MoveDirection else Vector3.zero
		MechDrive.step(mech, direction, seconds, boosting)
	end)
	local leaving: RBXScriptConnection
	leaving = mech.AncestryChanged:Connect(function()
		if mech:IsDescendantOf(workspace) then
			return
		end
		leaving:Disconnect()
		stepping:Disconnect()
		MechDrive.forget(mech)
		ContextActionService:UnbindAction("Boost")
		leaveButton:Destroy()
		ContextActionService:UnbindAction("LeaveMech")
		ContextActionService:UnbindAction("Repair")
		player.CameraMinZoomDistance = near
		player.CameraMaxZoomDistance = far
		local character = player.Character
		camera.CameraSubject = character and character:FindFirstChildOfClass("Humanoid") or subject
	end)
end

function Pilot.start()
	local name = tostring(Players.LocalPlayer.UserId)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local function check(item: Instance)
		if item.Name ~= name or not item:IsA("Model") then
			return
		end
		if item:GetAttribute("Piloted") == true then
			pilot(item)
		else
			item:GetAttributeChangedSignal("Piloted"):Once(function()
				pilot(item)
			end)
		end
	end
	mechs.ChildAdded:Connect(check)
	for _, item in mechs:GetChildren() do
		task.spawn(check, item)
	end
end

return Pilot
