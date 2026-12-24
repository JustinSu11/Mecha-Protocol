--!strict
-- The prompt while the player's mech lies on its side, from the "Knocked over" frames of the game screens design: a
-- countdown until it can get up, then a gold GET UP button. Space, the gamepad's A, Roblox's Jump button or a tap on the
-- button rights it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MechDrive = require(Shared:WaitForChild("MechDrive"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local TipPrompt = {}

-- In pixels, as in the design, on a PC and on a phone held sideways. On a PC the panel sits below the crosshair, at 62%
-- of the screen's height. On a phone it sits above the crosshair, clear of the FIRE button.
local PC_SIZE, PHONE_SIZE = Vector2.new(252, 136), Vector2.new(164, 84)
local PC_AT, PHONE_TOP = 0.62, 76
local PHONE_HEIGHT = 500

function TipPrompt.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "TipPrompt"
	gui.ResetOnSpawn = false
	local panel = Instance.new("Frame")
	panel.AnchorPoint = Vector2.new(0.5, 0)
	panel.BackgroundColor3 = Ui.colors.steel
	panel.BackgroundTransparency = Ui.PANEL_FADE
	panel.Visible = false
	panel.Parent = gui
	Ui.corner(panel, 18)
	Ui.stroke(panel)
	local title = Ui.label(panel, "KNOCKED OVER", 26, Ui.fonts.title)
	title.TextColor3 = Ui.colors.short
	title.Size = UDim2.fromScale(1, 0.42)
	title.TextXAlignment = Enum.TextXAlignment.Center
	-- The seconds left in an orange box and the words beside it stand together in the middle, whatever their width.
	local countdown = Instance.new("Frame")
	countdown.BackgroundTransparency = 1
	countdown.Position = UDim2.fromScale(0, 0.45)
	countdown.Size = UDim2.fromScale(1, 0.45)
	countdown.Parent = panel
	local layout = Ui.list(countdown, 8, true)
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	local waiting = Ui.label(countdown, "", 18, Ui.fonts.title)
	waiting.TextColor3 = Ui.colors.dim
	waiting.AutomaticSize = Enum.AutomaticSize.X
	waiting.Size = UDim2.fromScale(0, 1)
	waiting.TextWrapped = false
	waiting.LayoutOrder = 2
	local count = Ui.label(countdown, "", 20, Ui.fonts.number)
	count.LayoutOrder = 1
	count.TextXAlignment = Enum.TextXAlignment.Center
	count.BackgroundTransparency = 0
	count.BackgroundColor3 = Ui.colors.well
	Ui.corner(count, 2)
	Ui.stroke(count, Ui.colors.rust, 2)
	local up = Ui.button(panel, "GET UP")
	up.AnchorPoint = Vector2.new(0.5, 0)
	up.Position = UDim2.fromScale(0.5, 0.45)
	Ui.tint(up, "Main")
	-- As wide as the key's name, so it stays clear of GET UP.
	local key = Ui.key(up, "Space", 26)
	key.FontFace = Ui.fonts.title
	key.AnchorPoint = Vector2.new(1, 1)
	key.Position = UDim2.new(1, 6, 1, 6)
	Ui.stroke(key)
	gui.Parent = player:WaitForChild("PlayerGui")

	local current: Model? = nil
	up.Activated:Connect(function()
		if current then
			MechDrive.getUp(current)
		end
	end)

	RunService.PreRender:Connect(function()
		local found = mechs:FindFirstChild(tostring(player.UserId))
		local mech = if found and found:IsA("Model") then found else nil
		current = mech
		local left = mech and mech:GetAttribute("TipWait")
		panel.Visible = typeof(left) == "number"
		if typeof(left) ~= "number" then
			return
		end
		local small = TvScale.size(gui).Y < PHONE_HEIGHT
		local size = if small then PHONE_SIZE else PC_SIZE
		panel.Size = UDim2.fromOffset(size.X, size.Y)
		panel.Position = if small
			then UDim2.fromOffset(TvScale.size(gui).X / 2, PHONE_TOP)
			else UDim2.fromScale(0.5, PC_AT)
		title.TextSize = if small then 17 else 26
		local ready = left <= 0
		local seconds = math.ceil(left)
		waiting.Visible, count.Visible = not ready, not ready
		waiting.Text = `Get up in {seconds}`
		waiting.TextSize = if small then 13 else 18
		count.Text = tostring(seconds)
		count.TextSize = if small then 15 else 20
		count.Size = UDim2.fromOffset(if small then 30 else 42, if small then 30 else 42)
		up.Visible = ready
		up.Size = UDim2.fromOffset(if small then 110 else 148, if small then 32 else 46)
		up.TextSize = if small then 15 else 22
		-- On touch it names Roblox's Jump button.
		key.Text = if KeyNames.onPad()
			then KeyNames.pad(Enum.KeyCode.ButtonA)
			elseif KeyNames.onKeys() then "Space"
			else "JUMP"
		key.TextSize = if small then 11 else 14
		key.Size = UDim2.fromOffset(0, if small then 20 else 26)
	end)
end

return TipPrompt
