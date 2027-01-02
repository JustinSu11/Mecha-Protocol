--!strict
-- Lets the player drive their mech once the server marks it as piloted, and leave it again.
-- The server names each mech after its pilot's user ID.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Ability = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Ability"))
local EdgeColumn = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("EdgeColumn"))
local Flight = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Flight"))
local MechDrive = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MechDrive"))
local Parts = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Parts"))

local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local MechCamera = require(script.Parent:WaitForChild("MechCamera"))
local MouseLock = require(script.Parent:WaitForChild("MouseLock"))
local StartView = require(script.Parent:WaitForChild("StartView"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local Pilot = {}

-- How often this device tells the server at most which thrusters light up, in seconds. The server counts them.
local TELL_EVERY = 0.1

-- A button for leaving the mech. It hides during a match, when nobody can leave, and behind an open window, such as the
-- shop, which is see-through.
local function addLeaveButton(mech: Model): ScreenGui
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "LeaveMech"
	gui.ResetOnSpawn = false
	-- The first of the buttons at the left edge. The hangar's own make room while this one shows.
	local button = HangarMenu.edgeButton(gui, "LEAVE MECH (X)")
	-- The row of weapons finds it by this name to keep clear of it.
	button.Name = "Leave"
	KeyNames.follow(button, function()
		local key = if KeyNames.onPad()
			then KeyNames.pad(Enum.KeyCode.ButtonY)
			elseif KeyNames.onKeys() then "X"
			else nil
		button.Text = if key then `Leave ({key})` else "Leave"
		-- A PlayStation's "Triangle" needs smaller letters to fit.
		button.TextSize = ShopUi.text(if key and #key > 5 then 13 else 16)
	end)
	local function place()
		local screen, tall = TvScale.size(gui), HangarMenu.tall()
		-- The shop's button is right below it.
		local left, y = EdgeColumn.place(EdgeColumn.LEAVE, screen.X, screen.Y, true, tall)
		button.Position = UDim2.fromOffset(left, y)
		-- The prompt after a first fight says to tap Leave.
		local isAsked = Players.LocalPlayer:GetAttribute("Guide") == "Crate"
		HangarMenu.sizeEdge(button, EdgeColumn.leaveWide(screen.X, screen.Y, isAsked))
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	local asking = Players.LocalPlayer:GetAttributeChangedSignal("Guide"):Connect(place)
	local function leave()
		local ask = ReplicatedStorage:FindFirstChild("LeaveMech")
		if ask and ask:IsA("RemoteEvent") then
			ask:FireServer()
		end
	end
	button.Activated:Connect(leave)
	ContextActionService:BindAction("LeaveMech", function(_, state)
		-- Who presses X over an open window wants to close that, not to leave the mech behind it.
		if HangarMenu.isOpen() then
			return Enum.ContextActionResult.Pass
		end
		if state == Enum.UserInputState.Begin then
			leave()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.KeyCode.X, Enum.KeyCode.ButtonY)
	local function refresh()
		gui.Enabled = mech:GetAttribute("InMatch") ~= true and not HangarMenu.isOpen()
	end
	local looking = RunService.Heartbeat:Connect(refresh)
	gui.Destroying:Once(function()
		looking:Disconnect()
		asking:Disconnect()
	end)
	refresh()
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	place()
	return gui
end

-- A key that was pressed for the mech, and not over a window such as the shop, which would hide what it does.
local function isForMech(state: Enum.UserInputState): boolean
	return state == Enum.UserInputState.Begin and not HangarMenu.isOpen()
end

-- One key switches between walking and skating, while the mech has the legs for it. Phones get a button.
local function bindSkate(mech: Model)
	local speed = mech:GetAttribute("SkateSpeed")
	local canSkate = typeof(speed) == "number" and speed > 0
	local isBound = ContextActionService:GetAllBoundActionInfo().Skate ~= nil
	if canSkate == isBound then
		return
	end
	if not canSkate then
		TouchButtons.unbind("Skate")
		return
	end
	TouchButtons.bind("Skate", "Skate", true, function(_, state)
		local ask = ReplicatedStorage:FindFirstChild("Skate")
		if isForMech(state) and ask and ask:IsA("RemoteEvent") then
			ask:FireServer()
		end
		return Enum.ContextActionResult.Sink
	end, Enum.KeyCode.F, Enum.KeyCode.ButtonB)
end

-- One key uses the mech's ability part, while it carries one. Phones get a button with the ability's name.
local function bindAbility(mech: Model)
	local ids = {}
	for _, block in mech:GetChildren() do
		table.insert(ids, block.Name)
	end
	local ability = Ability.of(ids)
	local isBound = ContextActionService:GetAllBoundActionInfo().Ability ~= nil
	if (ability ~= nil) == isBound then
		return
	end
	if not ability then
		TouchButtons.unbind("Ability")
		return
	end
	TouchButtons.bind("Ability", Ability.LABELS[ability.name], true, function(_, state)
		local ask = ReplicatedStorage:FindFirstChild("Ability")
		if isForMech(state) and ask and ask:IsA("RemoteEvent") then
			ask:FireServer()
		end
		return Enum.ContextActionResult.Sink
	end, Enum.KeyCode.E, Enum.KeyCode.ButtonL1)
end

-- One key spots the enemy under the crosshair for the whole squad. Q as in Robocraft. Phones get a button for it.
local function bindSpot()
	TouchButtons.bind("Spot", "Spot", true, function(_, state)
		local ask, camera = ReplicatedStorage:FindFirstChild("Spot"), workspace.CurrentCamera
		if isForMech(state) and camera and ask and ask:IsA("RemoteEvent") then
			-- The crosshair is always in the middle of the screen.
			ask:FireServer(camera.CFrame.Position, camera.CFrame.LookVector)
		end
		-- Held, the same controller button skips the guide of a first fight.
		return Enum.ContextActionResult.Pass
	end, Enum.KeyCode.Q, Enum.KeyCode.ButtonR1)
end

local function pilot(mech: Model)
	local player = Players.LocalPlayer
	local root = mech:WaitForChild("Root")
	if not root:IsA("BasePart") then
		return
	end
	MechCamera.follow(mech, root)
	task.spawn(Trigger.arm, mech)
	local leaveButton = addLeaveButton(mech)
	bindSpot()
	bindSkate(mech)
	-- Lost and repaired legs change whether it can skate.
	local skates = mech:GetAttributeChangedSignal("SkateSpeed"):Connect(function()
		bindSkate(mech)
	end)
	bindAbility(mech)
	-- A lost or repaired ability part changes whether the key does anything.
	local gained = mech.ChildAdded:Connect(function()
		bindAbility(mech)
	end)
	local lost = mech.ChildRemoved:Connect(function()
		bindAbility(mech)
	end)

	-- Robocraft's keys, as Justin chose on 2026-12-21: Space jumps or rises, and Shift sinks. Thrusters have none.
	local jumping, sinking = false, false
	local told, toldAt = Vector3.zero, 0
	-- Every player sees the thrusters fire, also while they lift the mech. This device shows them at once.
	local function tellThrust()
		local fly = mech:GetAttribute("Fly")
		local lift = if typeof(fly) == "number" then fly else 0
		local lifts = Flight.lifting(lift, jumping, sinking, MechDrive.isFlying(mech))
		local burning = MechDrive.burning(mech)
		mech:SetAttribute("Thrusting", if burning == Vector3.zero then nil else burning)
		mech:SetAttribute("Lifting", lifts or nil)
		local tell = ReplicatedStorage:FindFirstChild("Thrust")
		local now = burning + (if lifts then Vector3.yAxis else Vector3.zero)
		-- They go out at once, but light up on a side no more often than the server listens.
		if now == told or (now ~= Vector3.zero and os.clock() - toldAt < TELL_EVERY) then
			return
		end
		if tell and tell:IsA("RemoteEvent") then
			told, toldAt = now, os.clock()
			tell:FireServer(now)
		end
	end
	-- A finger that moves a little still holds the button.
	local function held(state: Enum.UserInputState): boolean?
		if state == Enum.UserInputState.Change then
			return nil
		end
		return state == Enum.UserInputState.Begin
	end
	ContextActionService:BindAction("MechJump", function(_, state)
		local now = held(state)
		if now ~= nil then
			jumping = now
			tellThrust()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.KeyCode.Space, Enum.KeyCode.ButtonA)
	-- A mech on legs without skates or in the air gets a Sink button on a touch screen, in the Skate button's place. One
	-- that floats on rotors or wings can't sink until it flies. The server turns down shots, abilities and spotting of a mech
	-- that may not fight, such as one in the hangar, so their buttons show only while it may.
	local function arrangeButtons()
		local skate = mech:GetAttribute("SkateSpeed")
		local canSkate = typeof(skate) == "number" and skate > 0
		local kneels = mech:GetAttribute("CanCrouch") == true and not canSkate
		local flies = MechDrive.isFlying(mech)
		TouchButtons.show("Skate", not flies)
		TouchButtons.show("Sink", flies or kneels)
		local isArmed = mech:GetAttribute("Armed") == true
		TouchButtons.show("Fire", isArmed)
		TouchButtons.show("Ability", isArmed)
		-- In a new player's first fight nothing asks for attention but the red mech, and on an upright phone SPOT would
		-- lie on the circle around it.
		TouchButtons.show("Spot", isArmed and player:GetAttribute("InFirstFight") ~= true)
	end
	-- Legs crouch with the same key. Every player sees it.
	local crouching = false
	local function tellCrouch()
		local now = sinking and mech:GetAttribute("CanCrouch") == true
		local tell = ReplicatedStorage:FindFirstChild("Crouch")
		if now ~= crouching and tell and tell:IsA("RemoteEvent") then
			crouching = now
			mech:SetAttribute("Crouching", now or nil)
			tell:FireServer(now)
		end
	end
	TouchButtons.bind("Sink", "Sink", true, function(_, state)
		local now = held(state)
		if now ~= nil then
			sinking = now
			tellThrust()
			tellCrouch()
		end
		return Enum.ContextActionResult.Sink
	end, Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonL3)
	arrangeButtons()
	-- While it crouches its legs reach below the ground, so they stop colliding until it stands up again.
	local legsCollide = true
	local function setLegsCollide(on: boolean)
		legsCollide = on
		for _, block in mech:GetChildren() do
			local part = Parts.list[block.Name]
			if part and part.kind == "Movement" and block:IsA("BasePart") then
				block.CanCollide = on
			end
		end
	end
	-- On a touch screen, Roblox's own Jump button jumps the mech. It only shows on touch screens.
	local touchJump: { RBXScriptConnection } = {}
	local function hookTouchJump()
		if #touchJump > 0 then
			return
		end
		local gui = player:FindFirstChildOfClass("PlayerGui")
		local button = gui and gui:FindFirstChild("JumpButton", true)
		if not button or not button:IsA("GuiButton") then
			return
		end
		table.insert(
			touchJump,
			button.InputBegan:Connect(function(input)
				if input.UserInputType == Enum.UserInputType.Touch then
					jumping = true
					tellThrust()
				end
			end)
		)
		table.insert(
			touchJump,
			button.InputEnded:Connect(function(input)
				if input.UserInputType == Enum.UserInputType.Touch then
					jumping = false
					tellThrust()
				end
			end)
		)
	end
	local lookedForJump = 0

	-- The view is still where the pilot left it on foot, so it only counts as aiming once they move the mouse or click.
	-- Until then the mech keeps facing the way it stood, which is where the camera turns to.
	local hasPointed = false
	local pointing = UserInputService.InputChanged:Connect(function(input)
		-- A free mouse on a button or a menu doesn't turn the view.
		if input.UserInputType == Enum.UserInputType.MouseMovement and MouseLock.isHeld() then
			hasPointed = true
		end
	end)
	local clicking = UserInputService.InputBegan:Connect(function(input, processed)
		if input.UserInputType == Enum.UserInputType.MouseButton1 and not processed then
			hasPointed = true
		end
	end)
	-- The flat way the pilot last looked. The mech turns to face it, so it faces what is under the crosshair.
	local aimed: Vector3 = root.CFrame.LookVector

	-- The server says when a hit pushed this mech, since this device moves it.
	local tips = ReplicatedStorage:WaitForChild("Tips")
	assert(tips:IsA("RemoteEvent"), "Tips is a RemoteEvent")
	local tipping = tips.OnClientEvent:Connect(function(way: unknown, share: unknown, light: unknown)
		if typeof(way) == "Vector3" and typeof(share) == "number" and typeof(light) == "boolean" then
			MechDrive.tip(mech, way, share, light)
		end
	end)

	local facing = root.CFrame.LookVector
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		-- The lift turns the mech when it moves it to its spawn point, so the camera turns with it.
		if not root.Anchored then
			facing = root.CFrame.LookVector
		elseif root.CFrame.LookVector:Dot(facing) < 0.99 then
			facing = root.CFrame.LookVector
			if not hasPointed then
				aimed = facing
			end
			task.spawn(MechCamera.lookAhead, mech, root)
		end
		-- The default controls turn keys, sticks and touch into this, even while the pilot stands still.
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local direction = if humanoid then humanoid.MoveDirection else Vector3.zero
		local usesMouse = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
		local camera = workspace.CurrentCamera
		-- Where it looks, with the height, which wings fly along.
		local looking: Vector3? = nil
		if camera and (hasPointed or not usesMouse) then
			-- The crosshair is in the middle and the camera right behind the mech. So the view itself is the way to the
			-- target, also when the crosshair is on the ground or a wall close to the mech.
			local look = camera.CFrame.LookVector
			looking = look
			local flat = Vector3.new(look.X, 0, look.Z)
			if flat.Magnitude > 0.01 then
				aimed = flat.Unit
			end
		end
		lookedForJump += seconds
		if lookedForJump > 1 and UserInputService.TouchEnabled then
			lookedForJump = 0
			hookTouchJump()
		end
		MechDrive.step(mech, direction, seconds, aimed, jumping, sinking, looking)
		-- It can take off, land or lose its thrusters without a key.
		tellThrust()
		arrangeButtons()
		-- Only this device reads it, for the prompt to get up.
		mech:SetAttribute("TipWait", MechDrive.tipWait(mech))
		local standing = MechDrive.crouchDepth(mech) < 1
		if standing ~= legsCollide then
			setLegsCollide(standing)
		end
	end)
	local leaving: RBXScriptConnection
	leaving = mech.AncestryChanged:Connect(function()
		if mech:IsDescendantOf(workspace) then
			return
		end
		leaving:Disconnect()
		stepping:Disconnect()
		tipping:Disconnect()
		pointing:Disconnect()
		clicking:Disconnect()
		skates:Disconnect()
		gained:Disconnect()
		lost:Disconnect()
		TouchButtons.unbind("Ability")
		MechDrive.forget(mech)
		ContextActionService:UnbindAction("MechJump")
		TouchButtons.unbind("Sink")
		for _, connection in touchJump do
			connection:Disconnect()
		end
		leaveButton:Destroy()
		ContextActionService:UnbindAction("LeaveMech")
		TouchButtons.unbind("Spot")
		TouchButtons.unbind("Skate")
		MechCamera.leave()
		StartView.clear()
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
