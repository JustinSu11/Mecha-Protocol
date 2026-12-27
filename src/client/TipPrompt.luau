--!strict
-- The prompt while the player's mech lies on its side, from the "Knocked over" frames of the game screens design: a
-- countdown until it can get up, then a white GET UP button. Space, the gamepad's A, Roblox's Jump button or a tap on the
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
local PC_SIZE, PHONE_SIZE = Vector2.new(252, 136), Vector2.new(164, 88)
local PC_AT, PHONE_TOP = 0.62, 76
local PHONE_HEIGHT = 500
-- The room it leaves to what is next to it.
local GAP = 8

type Box = { left: number, top: number, right: number, bottom: number }

-- Where the middle of the panel's top edge goes, clear of the weapon row, so a pilot on the ground can still pick
-- another gun. On a phone the row reaches under the panel, which then moves left. Where the match lines leave no room at
-- the left, it goes below the row. `lines` is where the match lines are.
local function place(screen: Vector2, size: Vector2, isSmall: boolean, row: Box?, lines: Box?): (number, number)
	local x, y = screen.X / 2, if isSmall then PHONE_TOP else screen.Y * PC_AT
	if not row or row.left - GAP >= x + size.X / 2 or row.top - GAP >= y + size.Y or row.bottom + GAP <= y then
		return x, y
	end
	-- In a low window on a PC the row is at the bottom, and there is room above it.
	if not isSmall and row.top > y then
		return x, row.top - GAP - size.Y
	end
	local taken = if lines and lines.bottom > y then lines.right else 0
	local moved = row.left - GAP - size.X / 2
	if moved - size.X / 2 >= taken then
		return moved, y
	end
	return x, row.bottom + GAP
end

function TipPrompt.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "TipPrompt"
	gui.ResetOnSpawn = false
	local panel = Instance.new("Frame")
	-- The warning of the closing arena and ADMIN find it by this name to keep clear of it.
	panel.Name = "KnockedOver"
	panel.AnchorPoint = Vector2.new(0.5, 0)
	panel.BackgroundColor3 = Ui.colors.steel
	panel.BackgroundTransparency = Ui.PANEL_FADE
	panel.Visible = false
	panel.Parent = gui
	Ui.corner(panel, 2)
	Ui.stroke(panel)
	local title = Ui.label(panel, "KNOCKED OVER", 26, Ui.fonts.title)
	title.TextColor3 = Ui.colors.short
	title.Size = UDim2.fromScale(1, 0.42)
	title.TextXAlignment = Enum.TextXAlignment.Center
	-- The seconds left in a white box and the words beside it stand together in the middle, whatever their width.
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
	Ui.stroke(count, Ui.colors.head, 2)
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
	local playerGui = player:WaitForChild("PlayerGui")
	gui.Parent = playerGui

	-- Where a piece of another screen is, while it shows.
	local function boxOf(screen: string, name: string): Box?
		local found = playerGui:FindFirstChild(screen)
		local piece = found and found:FindFirstChild(name, true)
		if not piece or not piece:IsA("GuiObject") or not piece.Visible then
			return nil
		end
		local at, size = TvScale.at(piece.AbsolutePosition - gui.AbsolutePosition), TvScale.size(piece)
		return { left = at.X, top = at.Y, right = at.X + size.X, bottom = at.Y + size.Y }
	end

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
		panel.Position = UDim2.fromOffset(
			place(TvScale.size(gui), size, small, boxOf("WeaponBar", "Kinds"), boxOf("MatchHud", "MatchPlate"))
		)
		title.TextSize = Ui.text(if small then 17 else 26)
		local ready = left <= 0
		local seconds = math.ceil(left)
		waiting.Visible, count.Visible = not ready, not ready
		waiting.Text = `Get up in {seconds}`
		waiting.TextSize = Ui.text(if small then 13 else 18)
		count.Text = tostring(seconds)
		count.TextSize = Ui.text(if small then 15 else 20)
		count.Size = UDim2.fromOffset(if small then 30 else 42, if small then 30 else 42)
		up.Visible = ready
		up.Size = UDim2.fromOffset(if small then 110 else 148, if small then Ui.tall(32) else 46)
		up.TextSize = Ui.text(if small then 15 else 22)
		-- On touch it names Roblox's Jump button.
		key.Text = if KeyNames.onPad()
			then KeyNames.pad(Enum.KeyCode.ButtonA)
			elseif KeyNames.onKeys() then "Space"
			else "JUMP"
		key.TextSize = Ui.text(if small then 12 else 14)
		key.Size = UDim2.fromOffset(0, if small then 20 else 26)
	end)
end

return TipPrompt
