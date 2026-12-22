-- Checks the color that a player gives to the effects of a part. Justin asked for it on 2026-12-22: colors for the parts
-- "including the vfx", like in Warframe.
local EffectColor = require("../src/shared/EffectColor")
local Paint = require("../src/shared/Paint")

-- Which of red, green and blue is strongest.
local function strongest(color: { number }): number
	local high = 1
	for i = 2, 3 do
		high = if color[i] > color[high] then i else high
	end
	return high
end

assert(Paint.CHANNELS[EffectColor.CHANNEL] == "Effects")
for _, none in { 0, -1, 9999, "3" } :: { unknown } do
	assert(EffectColor.of(none) == nil, "Something that is no color changed the effects")
end
assert(EffectColor.of(nil) == nil, "An unpainted part doesn't keep its default")
for paint, color in Paint.palette do
	local glow = assert(EffectColor.of(paint), `{color.name} does nothing to the effects`)
	for i = 1, 3 do
		assert(glow[i] >= 0 and glow[i] <= 255 and glow[i] % 1 == 0, `{color.name} glows in no real color`)
	end
	assert(strongest(glow) == strongest(color.rgb), `{color.name} turned into another color`)
	-- Pale glows turn white in Studio, so an icy blue gets deeper. White itself stays white, and black flames would hide how
	-- rare a part is.
	if color.name == "Glacier" then
		assert(glow[1] <= glow[3] / 2, "A pale blue glows white")
	elseif color.name == "Showroom White" then
		assert(glow[1] >= 230 and glow[2] >= 230, "White doesn't glow white")
	elseif color.name == "Bone" then
		assert(glow[3] >= 180, "Bone turned yellow")
	elseif color.name == "Soot" or color.name == "Pitch Black" then
		assert(glow[3] - glow[1] < 40, "Black glows blue")
		assert(glow[1] >= 130, "Black flames hide how rare a part is")
	end
end

-- Turning an orange flame green: the core stays white, the shadow stays dark, the rest is green.
local green = { 60, 255, 60 }
local core = EffectColor.tint({ 255, 255, 235 }, green)
assert(math.min(core[1], core[2], core[3]) > 225, "The white-hot core lost its white")
local shadow = EffectColor.tint({ 80, 30, 10 }, green)
assert(math.max(shadow[1], shadow[2], shadow[3]) <= 80, "The dark copy isn't dark anymore")
local flame = EffectColor.tint({ 230, 70, 20 }, green)
assert(flame[2] == 230 and flame[1] < 120 and flame[3] < 120, "An orange flame didn't turn green")
print("ok: the color a player gives to the effects of a part")
