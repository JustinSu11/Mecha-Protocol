--!strict
-- Hides the player's own pilot while a window shows something in its place. Only they see that.
local Players = game:GetService("Players")

local OwnPilot = {}

-- Call it every frame after the camera, which sets how see-through the pilot is, and once more with false.
function OwnPilot.hide(hidden: boolean)
	local character = Players.LocalPlayer.Character
	if not character then
		return
	end
	for _, item in character:GetDescendants() do
		if item:IsA("BasePart") or item:IsA("Decal") then
			item.LocalTransparencyModifier = if hidden then 1 else 0
		elseif item.Name == "PilotTag" and item:IsA("BillboardGui") then
			item.Enabled = not hidden
		end
	end
end

return OwnPilot
