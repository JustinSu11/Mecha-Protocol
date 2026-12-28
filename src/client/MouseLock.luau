--!strict
-- Keeps the mouse in the middle of the screen while its player drives a mech, as in Robocraft, and frees it for every
-- window, scene and menu. Left Alt frees it for as long as it is held.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TextChatService = game:GetService("TextChatService")
local UserInputService = game:GetService("UserInputService")
local MouseAim = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MouseAim"))
local AdminScreen = require(script.Parent:WaitForChild("AdminScreen"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local InviteButton = require(script.Parent:WaitForChild("InviteButton"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))

local MouseLock = {}

local held, steers = false, false

-- Whether the mouse turns the view now.
function MouseLock.isHeld(): boolean
	return held
end

-- The same, but also while the player holds the key that frees it.
function MouseLock.steers(): boolean
	return steers
end

-- Whether the player is typing in Roblox's own chat. Its text box doesn't count as a focused one for the game.
local function isChatting(): boolean
	local bar = TextChatService:FindFirstChildOfClass("ChatInputBarConfiguration")
	return bar ~= nil and bar.IsFocused
end

local function needsCursor(): boolean
	local camera = workspace.CurrentCamera
	return HangarMenu.isOpen()
		or Tablet.isOpen()
		or Wheel.isOpen()
		or RevealScreen.isOpen()
		or AdminScreen.isOpen()
		or HangarMenu.showsResults()
		or InviteButton.isOpen()
		-- The builder and the crate scene turn prompts off, and steer the camera themselves.
		or not ProximityPromptService.Enabled
		or camera == nil
		or camera.CameraType == Enum.CameraType.Scriptable
		or GuiService.MenuIsOpen
		or UserInputService:GetFocusedTextBox() ~= nil
		or isChatting()
end

function MouseLock.start()
	local name = tostring(Players.LocalPlayer.UserId)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	-- Roblox's own camera script lets the mouse go in its step, so this holds it again right after.
	RunService:BindToRenderStep("MouseLock", Enum.RenderPriority.Camera.Value + 2, function()
		local mech = mechs:FindFirstChild(name)
		steers = MouseAim.holds({
			isPiloting = mech ~= nil and mech:GetAttribute("Piloted") == true,
			usesMouse = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse,
			needsCursor = needsCursor(),
		})
		local now = steers and not UserInputService:IsKeyDown(Enum.KeyCode.LeftAlt)
		if now then
			UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
			UserInputService.MouseIconEnabled = false
		elseif held then
			UserInputService.MouseBehavior = Enum.MouseBehavior.Default
			UserInputService.MouseIconEnabled = true
		end
		held = now
	end)
end

return MouseLock
