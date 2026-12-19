--!strict
-- Fires the player's weapons at the crosshair while the button is held, and draws everyone's shots.
local ContextActionService = game:GetService("ContextActionService")
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Barrel = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Barrel"))
local Shells = require(script.Parent:WaitForChild("Shells"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))

local Trigger = {}

local SEND_EVERY = 0.1
-- The server drops requests that come less than 0.05 seconds apart. This leaves some room for the connection.
local SOONEST = 0.07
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
	-- When the last request went out, and the last press that the server heard of.
	local sentAt, heard = 0, 0

	-- Sends one press: at once, however short it is, and then again and again while it is held. The first request aims at
	-- `target`, where the player pressed, even if it has to wait.
	local function pull(mine: number, target: Vector3?)
		while os.clock() - sentAt < SOONEST do
			task.wait(SOONEST - (os.clock() - sentAt))
		end
		while mech.Parent do
			if target then
				ask:FireServer(target, mine)
				sentAt, heard = os.clock(), mine
			end
			if not held or press ~= mine then
				-- They let go before the first request went out, so the release comes after it.
				ask:FireServer()
				return
			end
			task.wait(SEND_EVERY)
			if not held or press ~= mine then
				return
			end
			target = Trigger.aimPoint(mech)
		end
	end

	ContextActionService:BindAction("Fire", function(_, state)
		-- A finger that moves a little still holds the button.
		if state == Enum.UserInputState.Change then
			return Enum.ContextActionResult.Sink
		end
		local wasHeld = held
		held = state == Enum.UserInputState.Begin
		if held then
			press += 1
			task.spawn(pull, press, Trigger.aimPoint(mech))
		elseif wasHeld and heard == press then
			ask:FireServer()
		end
		return Enum.ContextActionResult.Sink
	end, true, Enum.UserInputType.MouseButton1, Enum.KeyCode.ButtonR2)
	ContextActionService:SetTitle("Fire", "Fire")
	TouchButtons.arrange()

	task.spawn(function()
		while mech.Parent do
			task.wait(SEND_EVERY)
		end
		ContextActionService:UnbindAction("Fire")
	end)
end

function Trigger.start()
	Shells.start()
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			for _, shot in shots do
				if shot.lands then
					Shells.show(shot, shot.lands)
				elseif not Barrel.isPunch(shot.gun) then
					draw(shot.from, shot.to)
				end
			end
		end)
	end
end

return Trigger
