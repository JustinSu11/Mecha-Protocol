--!strict
-- The small card at the top right that asks the player to join something: who asks, what for, the time left, No and a
-- yes. The clan and the squad invites use it, so both look the same. Built to the frames in docs/screens/clans.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local EdgeColumn = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("EdgeColumn"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local InviteAlert = {}

-- `place` takes how far down another alert above this one reaches, in pixels, or 0. Call it again and again while the
-- card shows.
export type Alert = {
	gui: ScreenGui,
	card: Frame,
	from: TextLabel,
	name: TextLabel,
	fill: Frame,
	no: TextButton,
	join: TextButton,
	place: (above: number) -> (),
}

-- Screens lower than this get the phone's sizes, in pixels.
local SHORT = 500
-- Between two alerts, and from the card to the right edge of the screen.
local GAP, EDGE = 6, 16
-- An open wheel catches every click below it, so the card goes in front of it meanwhile.
local ORDER, ORDER_OVER_WHEEL = 2, 6

-- The screen's name, the color of its stripe and what the yes button says.
function InviteAlert.create(guiName: string, color: Color3, yes: string): Alert
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = guiName
	gui.ResetOnSpawn = false
	gui.DisplayOrder = ORDER
	local card = ShopUi.panel(gui)
	-- ADMIN looks for it by this name, to keep clear of it.
	card.Name = "Card"
	card.AnchorPoint = Vector2.new(1, 0)
	card.Active = true
	card.Visible = false
	local stripe = Instance.new("Frame")
	stripe.Size = UDim2.new(0, 4, 1, 0)
	stripe.BackgroundColor3 = color
	stripe.BorderSizePixel = 0
	stripe.Parent = card
	local from = ShopUi.label(card, "", 13)
	from.TextColor3 = ShopUi.colors.dim
	from.TextWrapped = false
	from.TextTruncate = Enum.TextTruncate.AtEnd
	local name = ShopUi.label(card, "", 18, ShopUi.fonts.title)
	name.RichText = true
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local left = Instance.new("Frame")
	left.BackgroundColor3 = ShopUi.colors.line
	left.BorderSizePixel = 0
	left.Parent = card
	local fill = Instance.new("Frame")
	fill.BackgroundColor3 = ShopUi.colors.rust
	fill.BorderSizePixel = 0
	fill.Parent = left
	local no, join = ShopUi.button(card, "No"), ShopUi.button(card, yes)
	ShopUi.tint(join, "Main")
	for _, button in { no, join } do
		button:AddTag(ShopUi.CONTROL)
		Pad.addMenu(button)
	end
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	gui.Parent = playerGui

	-- How far down the lines of the next match reach, where a card this wide would cover them, or 0. That is on an
	-- upright phone, an upright tablet or in a small window.
	local function linesReach(width: number): number
		local hud = playerGui:FindFirstChild("MatchHud")
		local lines = hud and hud:FindFirstChild("MatchPlate", true)
		if not lines or not lines:IsA("GuiObject") or not lines.Visible then
			return 0
		end
		local at, size = TvScale.at(lines.AbsolutePosition - gui.AbsolutePosition), TvScale.size(lines)
		return if at.X + size.X + GAP > TvScale.size(gui).X - EDGE - width then at.Y + size.Y else 0
	end

	local above = 0
	local function place()
		local isShort = TvScale.size(gui).Y < SHORT
		local width, pad = if isShort then 230 else 320, if isShort then 9 else 14
		local height = TvScale.size(gui).Y
		if not isShort and EdgeColumn.folds(TvScale.size(gui).X, height) then
			-- On an upright phone it stands as low as the menu button at the left edge, so it ends beside it.
			local menu = EdgeColumn.burger(height, false).x + EdgeColumn.HEIGHT
			width = math.min(width, TvScale.size(gui).X - EDGE - GAP - menu)
		end
		-- Below the Leaderboard button, or on a phone on its side below the orange plate at the top.
		card.Position = UDim2.new(
			1,
			-EDGE,
			0,
			math.max(EdgeColumn.topRight(TvScale.size(gui).X, height) + (if isShort then 24 else 52), above + GAP)
		)
		card.Size = UDim2.fromOffset(width, if isShort then 90 else 116)
		from.TextSize, name.TextSize = if isShort then 12 else 14, if isShort then 15 else 19
		from.Position, from.Size = UDim2.fromOffset(pad, 6), UDim2.new(1, -2 * pad, 0, if isShort then 14 else 18)
		name.Position = UDim2.fromOffset(pad, if isShort then 20 else 25)
		name.Size = UDim2.new(1, -2 * pad, 0, if isShort then 20 else 26)
		left.Position, left.Size = UDim2.fromOffset(pad, if isShort then 44 else 58), UDim2.new(1, -2 * pad, 0, 3)
		local tall = if isShort then 32 else 36
		for _, button in { no, join } do
			button.AnchorPoint = Vector2.new(0, 1)
			button.TextSize = if isShort then 14 else 16
		end
		no.Position, no.Size = UDim2.new(0, pad, 1, -8), UDim2.new(1 / 3, -pad, 0, tall)
		join.Position, join.Size = UDim2.new(1 / 3, 6, 1, -8), UDim2.new(2 / 3, -pad - 6, 0, tall)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()
	return {
		gui = gui,
		card = card,
		from = from,
		name = name,
		fill = fill,
		no = no,
		join = join,
		place = function(reach: number)
			gui.DisplayOrder = if Wheel.isOpen() then ORDER_OVER_WHEEL else ORDER
			local lowest = math.max(reach, linesReach(card.Size.X.Offset))
			if lowest ~= above then
				above = lowest
				place()
			end
		end,
	}
end

return InviteAlert
