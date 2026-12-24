--!strict
-- A white ring that pulses around what a tip says to press, as Hello Kitty Cafe marks the next button for a new player.
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local TipRing = {}

export type Ring = {
	-- Moves the ring to a button, or puts it away.
	mark: (item: GuiObject?) -> (),
	destroy: () -> (),
}

-- How far the ring is outside a button's edge, or inside when the button cuts off what sticks out, in pixels.
local OUTSIDE, INSIDE = 2, 5
local THIN, THICK = 2, 5
local PULSE_TIME = 0.6

function TipRing.create(): Ring
	local frame = Instance.new("Frame")
	frame.Name = "TipRing"
	frame.BackgroundTransparency = 1
	frame.ZIndex = 6
	local line = Ui.stroke(frame, Color3.new(1, 1, 1), THIN)
	if GuiService.ReducedMotionEnabled then
		line.Thickness = THICK
	else
		TweenService:Create(
			line,
			TweenInfo.new(PULSE_TIME, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
			{ Thickness = THICK }
		):Play()
	end
	local marked: GuiObject? = nil
	local before = 0
	return {
		mark = function(item: GuiObject?)
			if marked == item then
				return
			end
			-- The buttons beside it would cover the ring, so its button comes to the front meanwhile.
			if marked then
				marked.ZIndex = before
			end
			marked = item
			if item then
				-- The padding moves everything inside a button, so the ring steps back out to the edge.
				local padding = item:FindFirstChildOfClass("UIPadding")
				local sides = if padding then padding.PaddingLeft.Offset else 0
				local ends = if padding then padding.PaddingTop.Offset else 0
				local out = if item.ClipsDescendants then -INSIDE else OUTSIDE
				frame.Position = UDim2.fromOffset(-sides - out, -ends - out)
				frame.Size = UDim2.new(1, 2 * (sides + out), 1, 2 * (ends + out))
				before = item.ZIndex
				item.ZIndex = before + 1
			end
			frame.Parent = item
		end,
		destroy = function()
			frame:Destroy()
		end,
	}
end

return TipRing
