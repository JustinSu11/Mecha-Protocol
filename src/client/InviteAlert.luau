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
local TipEdge = require(script.Parent:WaitForChild("TipEdge"))

local InviteAlert = {}

-- `place` takes how far down another alert above this one reaches, in pixels, or 0. Call it again and again while the
-- card shows. `isAlone` says whether the screen has room for this card only, as a phone on its side.
export type Alert = {
	gui: ScreenGui,
	card: Frame,
	from: TextLabel,
	name: TextLabel,
	fill: Frame,
	no: TextButton,
	join: TextButton,
	place: (above: number) -> (),
	isAlone: () -> boolean,
}

-- Screens lower than this get the phone's sizes, in pixels.
local SHORT = 500
-- Between two alerts, between the two buttons, and from the card to the right edge of the screen.
local GAP, BUTTON_GAP, EDGE = 6, 4, 16
-- What the card leaves free beside it on an upright phone: its own edge, and the menu's square buttons with a gap.
local MENU = EDGE + 60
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
	stripe.Size = UDim2.new(0, 3, 1, 0)
	stripe.BackgroundColor3 = color
	stripe.BorderSizePixel = 0
	stripe.Parent = card
	local from = ShopUi.label(card, "", 13)
	from.TextColor3 = ShopUi.colors.dim
	from.TextWrapped = false
	from.TextTruncate = Enum.TextTruncate.AtEnd
	local name = ShopUi.label(card, "", 16, ShopUi.fonts.title)
	name.RichText = true
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local left = Instance.new("Frame")
	left.BackgroundColor3 = ShopUi.colors.well
	left.BorderSizePixel = 0
	left.Parent = card
	local fill = Instance.new("Frame")
	fill.BackgroundColor3 = ShopUi.colors.meter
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
	-- Below the hangar's tip, an upright phone's row of buttons and any alert above, where the edge column says the right
	-- side starts.
	local function move()
		local screen = TvScale.size(gui)
		local top = EdgeColumn.topRight(screen.X, screen.Y)
		local cards = math.max(TipEdge.of(gui), EdgeColumn.rowEnds(screen.X, screen.Y))
		local lowest = math.max(cards, linesReach(card.Size.X.Offset), above)
		card.Position = UDim2.new(1, -EDGE, 0, math.max(top, lowest + GAP))
	end
	local function place()
		local screen = TvScale.size(gui)
		local isShort = screen.Y < SHORT
		-- The narrowest phones have less room beside the menu's button.
		local width, pad = if isShort then 230 else math.min(280, screen.X - MENU), if isShort then 8 else 12
		local fromText, nameText = if isShort then 12 else 13, if isShort then 14 else 16
		local fromHigh, nameHigh = ShopUi.text(fromText), ShopUi.text(nameText)
		local barAt = 6 + fromHigh + nameHigh + 4
		local tall = ShopUi.tall(34)
		card.Size = UDim2.fromOffset(width, barAt + 3 + 8 + tall + 8)
		from.TextSize, name.TextSize = fromHigh, nameHigh
		from.Position, from.Size = UDim2.fromOffset(pad, 6), UDim2.new(1, -2 * pad, 0, fromHigh)
		name.Position, name.Size = UDim2.fromOffset(pad, 6 + fromHigh), UDim2.new(1, -2 * pad, 0, nameHigh)
		left.Position, left.Size = UDim2.fromOffset(pad, barAt), UDim2.new(1, -2 * pad, 0, 3)
		for _, button in { no, join } do
			button.AnchorPoint = Vector2.new(0, 1)
			button.TextSize = ShopUi.text(15)
		end
		no.Position, no.Size = UDim2.new(0, pad, 1, -8), UDim2.new(1 / 3, -pad, 0, tall)
		join.Position = UDim2.new(1 / 3, BUTTON_GAP, 1, -8)
		join.Size = UDim2.new(2 / 3, -pad - BUTTON_GAP, 0, tall)
		move()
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
			above = reach
			-- The tip comes and goes, so this is looked at each time.
			move()
		end,
		isAlone = function(): boolean
			return TvScale.size(gui).Y < SHORT
		end,
	}
end

return InviteAlert
