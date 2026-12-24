--!strict
-- Where the hangar's tip card ends, so the alerts and invites at the right start below it while it shows.
local Players = game:GetService("Players")
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local TipEdge = {}

-- In the offsets of `over`, or 0 without a tip.
function TipEdge.of(over: GuiBase2d): number
	local screens = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	local hud = screens and screens:FindFirstChild("MatchHud")
	local tip = hud and hud:FindFirstChild("Tip")
	if not tip or not tip:IsA("GuiObject") or not tip.Visible then
		return 0
	end
	return TvScale.at(tip.AbsolutePosition - over.AbsolutePosition).Y + TvScale.size(tip).Y
end

return TipEdge
