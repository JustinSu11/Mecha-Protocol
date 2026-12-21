--!strict
-- Shows how to report a pilot. Roblox takes reports only through its own menu and gives games no way to send one or to
-- open that page, so this names the three steps. Built to the "Report" frame in docs/screens/stats.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local EdgeColumn = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("EdgeColumn"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))

local ReportCard = {}

-- Screens lower than this get the phone's sizes, in pixels.
local SHORT = 500
-- The last button of the edge column, and the room that column needs at the right on a phone. As in InviteAlert.
local LAST_ROW, RIGHT_COLUMN = 3, 170
local colors, fonts = ShopUi.colors, ShopUi.fonts

local shown: ScreenGui? = nil

function ReportCard.hide()
	if shown then
		shown:Destroy()
		shown = nil
	end
end

function ReportCard.isShown(): boolean
	return shown ~= nil
end

-- `block` runs when the player presses the block button.
function ReportCard.show(target: Player, block: () -> ())
	ReportCard.hide()
	local gui = Instance.new("ScreenGui")
	gui.Name = "ReportCard"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 2
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	shown = gui
	local isShort = gui.AbsoluteSize.Y < SHORT
	local function pick(big: number, small: number): number
		return if isShort then small else big
	end
	local card = ShopUi.panel(gui)
	card.Active = true
	card.ClipsDescendants = true
	local pad = pick(16, 10)
	local function line(words: string, size: number, x: number, y: number, tall: number, font: Font?): TextLabel
		local label = ShopUi.label(card, words, size, font)
		label.TextWrapped = false
		label.TextTruncate = Enum.TextTruncate.AtEnd
		label.Position, label.Size = UDim2.fromOffset(x, y), UDim2.new(1, -x - pad, 0, tall)
		return label
	end
	local y = pick(28, 22)
	local strip = ShopUi.tape(card, y)
	local heading = ShopUi.label(strip, string.upper(`Report {target.DisplayName}`), pick(15, 12), fonts.title)
	heading.TextColor3 = colors.ink
	heading.TextWrapped = false
	heading.TextTruncate = Enum.TextTruncate.AtEnd
	heading.Position, heading.Size = UDim2.fromOffset(pad, 0), UDim2.new(1, -2 * pad, 1, 0)
	y += pick(14, 8)
	local size = pick(44, 30)
	local face = Instance.new("ImageLabel")
	face.BackgroundColor3 = colors.line
	face.BorderSizePixel = 0
	face.Position, face.Size = UDim2.fromOffset(pad, y), UDim2.fromOffset(size, size)
	face.Image = if target.UserId > 0 then `rbxthumb://type=AvatarHeadShot&id={target.UserId}&w=100&h=100` else ""
	face.Parent = card
	local x = pad + size + pick(12, 8)
	line(target.DisplayName, pick(18, 13), x, y, size / 2, fonts.strong)
	-- The name in Roblox's list can be the username, so both are here.
	line(`@{target.Name}. Reports go to Roblox`, pick(14, 11), x, y + size / 2, size / 2).TextColor3 = colors.dim
	y += size + pick(12, 7)
	local steps = {
		if UserInputService.KeyboardEnabled then "Press Esc" else "Tap the Roblox button, top left",
		"Open Report",
		`Pick {target.DisplayName} and say what happened`,
	}
	local tall, square = pick(40, 28), pick(26, 20)
	for at, words in steps do
		local rule = Instance.new("Frame")
		rule.BorderSizePixel = 0
		rule.BackgroundColor3 = colors.line
		rule.Position, rule.Size = UDim2.fromOffset(pad, y), UDim2.new(1, -2 * pad, 0, 1)
		rule.Parent = card
		local number = line(tostring(at), pick(15, 12), pad, y + (tall - square) / 2, square, fonts.number)
		number.Size = UDim2.fromOffset(square, square)
		number.BackgroundTransparency = 0
		number.BackgroundColor3 = colors.rust
		number.TextColor3 = colors.ink
		number.TextXAlignment = Enum.TextXAlignment.Center
		line(words, pick(17, 13), pad + square + pick(12, 8), y, tall)
		y += tall
	end
	y += pick(12, 7)
	local high, gap = pick(38, 32), pick(8, 6)
	for at, words in { `Block {target.DisplayName}`, "Close" } do
		local button = ShopUi.button(card, words)
		button.TextSize = pick(16, 13)
		button.TextWrapped = false
		button.TextTruncate = Enum.TextTruncate.AtEnd
		button.Position = UDim2.new(0.5 * (at - 1), if at == 1 then pad else gap / 2, 0, y)
		button.Size = UDim2.new(0.5, -pad - gap / 2, 0, high)
		button.Activated:Connect(function()
			ReportCard.hide()
			if at == 1 then
				block()
			end
		end)
	end
	y += high + pad
	-- Below the buttons at the top right, and beside the menu buttons that stand there on a phone.
	local screen = gui.AbsoluteSize
	local right = if EdgeColumn.isRight(LAST_ROW, screen.Y, false) then RIGHT_COLUMN else 16
	card.AnchorPoint = Vector2.new(1, 0)
	card.Position = UDim2.new(1, -right, 0, EdgeColumn.topRight(screen.X, screen.Y) + pick(52, 46))
	card.Size = UDim2.new(0, math.min(pick(400, 310), screen.X - right - 8), 0, y)
	ShopUi.pop(card)
	task.spawn(function()
		-- It goes when the pilot leaves, or another window opens.
		while shown == gui do
			if not target.Parent or HangarMenu.isOpen() then
				ReportCard.hide()
			end
			task.wait(0.2)
		end
	end)
end

return ReportCard
