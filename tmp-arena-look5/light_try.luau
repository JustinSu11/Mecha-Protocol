-- More depth, tried in the open window: less light in the shade and less haze. Run it in Studio (Edit) with TRY = 1, 2 or 3; 1 is
-- how the kit set the light. It remembers the light it found, so the sets don't add up.
local TRY = 2
local SETS = {
	{ shade = 1, haze = 1, contrast = 0 },
	{ shade = 0.8, haze = 0.5, contrast = 0 },
	{ shade = 0.65, haze = 0.5, contrast = 0.05 },
}
local Lighting = game:GetService("Lighting")
local air = Lighting:FindFirstChildOfClass("Atmosphere")
local grade = Lighting:FindFirstChildOfClass("ColorCorrectionEffect")
assert(air and grade, "No atmosphere or color correction")
if not Lighting:GetAttribute("TryAmbient") then
	Lighting:SetAttribute("TryAmbient", Lighting.Ambient)
	Lighting:SetAttribute("TryOutdoors", Lighting.OutdoorAmbient)
	air:SetAttribute("TryDensity", air.Density)
	air:SetAttribute("TryHaze", air.Haze)
	grade:SetAttribute("TryContrast", grade.Contrast)
end
local set = SETS[TRY]
Lighting.Ambient = Color3.new():Lerp(Lighting:GetAttribute("TryAmbient"), set.shade)
Lighting.OutdoorAmbient = Color3.new():Lerp(Lighting:GetAttribute("TryOutdoors"), set.shade)
air.Density = air:GetAttribute("TryDensity") * (0.5 + 0.5 * set.haze)
air.Haze = air:GetAttribute("TryHaze") * set.haze
grade.Contrast = grade:GetAttribute("TryContrast") + set.contrast
print(`LIGHT {TRY}: ambient {Lighting.OutdoorAmbient}, density {air.Density}, haze {air.Haze}, contrast {grade.Contrast}`)
