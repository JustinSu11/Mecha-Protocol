--!strict
-- Makes a color light enough to read as small text. The contrast is the one web pages are checked with (WCAG):
-- https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html
local TextColor = {}

-- The least contrast for small text.
TextColor.LEAST = 4.5
-- How finely it mixes.
local STEPS = 20

local function channels(hex: string): { number }
	local found: { number } = {}
	for pair in string.gmatch(string.gsub(hex, "#", ""), "%x%x") do
		table.insert(found, assert(tonumber(pair, 16)))
	end
	return found
end

local function brightness(hex: string): number
	local parts: { number } = {}
	for _, channel in channels(hex) do
		local share = channel / 255
		table.insert(parts, if share <= 0.04045 then share / 12.92 else ((share + 0.055) / 1.055) ^ 2.4)
	end
	return 0.2126 * parts[1] + 0.7152 * parts[2] + 0.0722 * parts[3]
end

-- From 1 for the same color to 21 for black on white. Colors are written like "#f7941d".
function TextColor.contrast(one: string, other: string): number
	local a, b = brightness(one), brightness(other)
	return (math.max(a, b) + 0.05) / (math.min(a, b) + 0.05)
end

-- `color` with just enough of `light` in it to be read on `back`.
function TextColor.on(color: string, light: string, back: string): string
	local from, to = channels(color), channels(light)
	for step = 0, STEPS do
		local mixed = "#"
		for at, channel in from do
			mixed ..= string.format("%02x", math.round(channel + (to[at] - channel) * step / STEPS))
		end
		if TextColor.contrast(mixed, back) >= TextColor.LEAST then
			return mixed
		end
	end
	return light
end

return TextColor
