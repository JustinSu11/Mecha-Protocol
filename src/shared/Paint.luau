--!strict
-- The starter palette, and the colors on one part. Everyone owns every color here.
local Paint = {}

-- A palette number for the Primary, Secondary and Accent pieces, in that order. 0 leaves a piece as it came.
export type Coat = { number }
export type Color = { name: string, rgb: { number } }

-- How many color schemes a player can save.
Paint.MAX_SCHEMES = 8

Paint.CHANNELS = { "Primary", "Secondary", "Accent" }

-- Saves store positions in this list, so only ever add to the end.
local palette: { Color } = {
	{ name = "Bone", rgb = { 226, 218, 200 } },
	{ name = "Ash", rgb = { 140, 140, 140 } },
	{ name = "Soot", rgb = { 38, 38, 42 } },
	{ name = "Rust", rgb = { 150, 72, 38 } },
	{ name = "Oxide Red", rgb = { 160, 40, 36 } },
	{ name = "Jumpsuit", rgb = { 235, 110, 30 } },
	{ name = "Hazard", rgb = { 240, 190, 40 } },
	{ name = "Mustard", rgb = { 170, 135, 50 } },
	{ name = "Moss", rgb = { 88, 104, 54 } },
	{ name = "Toxic", rgb = { 130, 210, 60 } },
	{ name = "Copper Green", rgb = { 70, 150, 130 } },
	{ name = "Coolant", rgb = { 70, 180, 220 } },
	{ name = "Tarp", rgb = { 40, 85, 160 } },
	{ name = "Midnight", rgb = { 30, 36, 75 } },
	{ name = "Bruise", rgb = { 105, 60, 130 } },
	{ name = "Faded Pink", rgb = { 215, 130, 150 } },
}

Paint.palette = palette

-- Reads a coat from a client or a save without trusting it. Returns nothing if it isn't one.
function Paint.read(raw: unknown): Coat?
	if type(raw) ~= "table" then
		return nil
	end
	local coat: Coat = {}
	for channel in Paint.CHANNELS do
		local color = (raw :: { unknown })[channel]
		if type(color) ~= "number" or (color ~= 0 and not palette[color]) then
			return nil
		end
		coat[channel] = color
	end
	local count = 0
	for _ in raw :: { [unknown]: unknown } do
		count += 1
	end
	return if count == #coat then coat else nil
end

-- Reads a player's saved color schemes, each of them a coat, without trusting them. Returns nothing if any is wrong.
function Paint.readSchemes(raw: unknown): { Coat }?
	if type(raw) ~= "table" then
		return nil
	end
	local count = 0
	for _ in raw :: { [unknown]: unknown } do
		count += 1
	end
	if count > Paint.MAX_SCHEMES then
		return nil
	end
	local schemes: { Coat } = {}
	for index = 1, count do
		local coat = Paint.read((raw :: { unknown })[index])
		if not coat then
			return nil
		end
		schemes[index] = coat
	end
	return schemes
end

return Paint
