--!strict
-- Where the cards at the right of the hangar end, the part they save for and the tip, so the alerts and invites there
-- start below them while they show.
local Players = game:GetService("Players")
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local TipEdge = {}

local CARDS = { "LevelAndScrap", "PartGoal", "Tip" }

-- In the offsets of `over`, or 0 without any.
function TipEdge.of(over: GuiBase2d): number
	local screens = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	local hud = screens and screens:FindFirstChild("MatchHud")
	local ends = 0
	for _, name in CARDS do
		local card = hud and hud:FindFirstChild(name)
		if card and card:IsA("GuiObject") and card.Visible then
			ends = math.max(ends, TvScale.at(card.AbsolutePosition - over.AbsolutePosition).Y + TvScale.size(card).Y)
		end
	end
	return ends
end

return TipEdge
