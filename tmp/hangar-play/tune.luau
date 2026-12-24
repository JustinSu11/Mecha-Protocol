--!nocheck
-- Test only, in the Edit session: `require(tune)(2, "gate")` gives the yard's ground, paint and orange the colors of variant 2 and
-- shows a view with its light. The bays keep theirs. 0 is how it is now.
local Lighting = game:GetService("Lighting")
local Trial = script.Parent
local NOW = {
	YardGroundA = "#cfc9bd",
	YardGroundB = "#c2bcb0",
	YardRoad = "#5f676d",
	YardPlaza = "#a3a8aa",
	paint = "#f0ac18",
	orange = "#e8761e",
	stops = 0,
}
local MID = {
	YardGroundA = "#8a857c",
	YardGroundB = "#827d74",
	YardRoad = "#43494e",
	YardPlaza = "#70757a",
	paint = "#d9880c",
	orange = "#dc5412",
}
local DEEP = {
	YardGroundA = "#7a766e",
	YardGroundB = "#726e66",
	YardRoad = "#3c4246",
	YardPlaza = "#63676a",
	paint = "#c0700a",
	orange = "#c8460c",
}
local function with(colors, stops)
	local all = table.clone(colors)
	all.stops = stops
	return all
end
local VARIANTS = { [0] = NOW, with(MID, 0), with(MID, -0.35), with(DEEP, 0), with(NOW, -0.6) }
local kinds

return function(number, name)
	local wanted = VARIANTS[number]
	if not kinds then
		kinds = {}
		for _, part in workspace.SoloYard.HangarRing.YardLook:GetChildren() do
			local look = part:FindFirstChildOfClass("SurfaceAppearance")
			if look then
				local color = "#" .. look.Color:ToHex()
				kinds[look] = if NOW[part.Name]
					then part.Name
					elseif color == NOW.paint then "paint"
					elseif color == NOW.orange then "orange"
					else nil
			end
		end
	end
	local counts = {}
	for look, kind in kinds do
		look.Color = Color3.fromHex(wanted[kind])
		counts[kind] = (counts[kind] or 0) + 1
	end
	local said = require(Trial.edit).view(name)
	Lighting.ExposureCompensation += wanted.stops
	local list = {}
	for kind, count in counts do
		table.insert(list, `{kind} {count}`)
	end
	return `variant {number}: {said}; {table.concat(list, ", ")}`
end
