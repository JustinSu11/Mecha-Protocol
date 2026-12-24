--!nocheck
-- Test only. Run once in the Edit session: builds the whole new hangar and tells the light where its middle is.
return function()
	local said = require(game:GetService("ReplicatedStorage").RingTrial.setup)()
	local yard = workspace.SoloYard
	local middle = yard:GetPivot().Position
	yard:SetAttribute("HangarMiddle", middle)
	return `{said}\nHangarMiddle {middle}, Middle {yard:GetAttribute("Middle")}`
end
