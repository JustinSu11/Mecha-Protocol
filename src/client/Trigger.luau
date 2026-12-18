--!strict
-- Fires the player's weapons at the crosshair while the button is held, and draws everyone's shots.
local ContextActionService = game:GetService("ContextActionService")
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Barrel = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Barrel"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))

local Trigger = {}

local SEND_EVERY = 0.1
local AIM_RANGE = 3000

-- Where on the screen the player aims: the mouse, or the middle on phones and controllers.
function Trigger.aimSpot(): Vector2?
	local camera = workspace.CurrentCamera
	if not camera then
		return nil
	end
	return if UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
		then UserInputService:GetMouseLocation()
		else camera.ViewportSize / 2
end

-- What the crosshair points at.
function Trigger.aimPoint(mech: Model): Vector3?
	local camera, at = workspace.CurrentCamera, Trigger.aimSpot()
	if not camera or not at then
		return nil
	end
	local ray = camera:ViewportPointToRay(at.X, at.Y)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local hit = workspace:Raycast(ray.Origin, ray.Direction * AIM_RANGE, params)
	return if hit then hit.Position else ray.Origin + ray.Direction * AIM_RANGE
end

local function draw(from: Vector3, to: Vector3)
	local line = Instance.new("Part")
	line.Anchored = true
	line.CanCollide = false
	line.CanTouch = false
	line.CanQuery = false
	line.Material = Enum.Material.Neon
	line.Color = Color3.fromRGB(255, 190, 90)
	line.Size = Vector3.new(1, 1, (to - from).Magnitude)
	line.CFrame = CFrame.lookAt(from:Lerp(to, 0.5), to)
	line.Parent = workspace
	Debris:AddItem(line, 0.08)
end

-- Works until the mech is destroyed.
function Trigger.arm(mech: Model)
	local ask = ReplicatedStorage:WaitForChild("Fire")
	if not ask:IsA("RemoteEvent") or not mech.Parent then
		return
	end
	local held = false
	local press = 0
	ContextActionService:BindAction("Fire", function(_, state)
		local wasHeld = held
		held = state == Enum.UserInputState.Begin
		press += if held then 1 else 0
		if wasHeld and not held then
			ask:FireServer()
		end
		return Enum.ContextActionResult.Sink
	end, true, Enum.UserInputType.MouseButton1, Enum.KeyCode.ButtonR2)
	ContextActionService:SetTitle("Fire", "Fire")
	TouchButtons.arrange()

	task.spawn(function()
		while mech.Parent do
			local target = if held then Trigger.aimPoint(mech) else nil
			if target then
				ask:FireServer(target, press)
			end
			task.wait(SEND_EVERY)
		end
		ContextActionService:UnbindAction("Fire")
	end)
end

function Trigger.start()
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			for _, shot in shots do
				if not Barrel.isPunch(shot.gun) then
					draw(shot.from, shot.to)
				end
			end
		end)
	end
end

return Trigger
