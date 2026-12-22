--!strict
-- The color a player gives to the effects of a part: its glowing seams, flames, sparks and current. Justin asked on
-- 2026-12-22 for colors like Warframe's, which has one for this, called Energy. An effect keeps its shape and movement, so
-- it still shows the part's set. The numbers are Claude's choices.
local Paint = require("./Paint")

local EffectColor = {}

type Color = { number }

-- Which entry of a coat it is.
EffectColor.CHANNEL = assert(table.find(Paint.CHANNELS, "Effects"), "No channel for the effects")
-- The attribute on a block that holds its palette number, if the player picked one.
EffectColor.ATTRIBUTE = "Effects"
-- Black flames would hide how rare a part is, so the strongest of the three color values is at least this.
EffectColor.LEAST = 170
-- In Studio a pale glow turns white. So a color whose strongest and weakest values are at least `HUE` apart gets deeper, to
-- a share of `DEEP`. Whites, grays and blacks have less, and glow white or gray.
EffectColor.HUE, EffectColor.DEEP = 35, 0.6

local function deepen(color: Color): Color
	local high, low = math.max(color[1], color[2], color[3]), math.min(color[1], color[2], color[3])
	local much = if high > 0 then (high - low) / high else 0
	local want = if high - low >= EffectColor.HUE then math.max(much, EffectColor.DEEP) else much
	local top = math.max(high, EffectColor.LEAST)
	local made: Color = {}
	for i = 1, 3 do
		-- How far below the strongest value this one is, from 0 to 1.
		local below = if high > low then (high - color[i]) / (high - low) else 0
		made[i] = math.round(top * (1 - below * want))
	end
	return made
end

-- What effects show for each palette color.
local glows: { Color } = {}
for at, color in Paint.palette do
	glows[at] = deepen(color.rgb)
end

-- The color for a palette number, or nothing if the effects stay as they came.
function EffectColor.of(paint: unknown): Color?
	return if type(paint) == "number" then glows[paint] else nil
end

-- Turns one color of an effect into the picked one. What was white-hot stays white, and what was dark stays dark.
function EffectColor.tint(from: Color, to: Color): Color
	local high, low = math.max(from[1], from[2], from[3]), math.min(from[1], from[2], from[3])
	local much = if high > 0 then (high - low) / high else 0
	local top = math.max(to[1], to[2], to[3], 1)
	local made: Color = {}
	for i = 1, 3 do
		made[i] = math.round(high * (1 - much * (1 - to[i] / top)))
	end
	return made
end

return EffectColor
