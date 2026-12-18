--!strict
-- The palette, and the colors on one part. ColorLocks says who may use which color.
local Paint = {}

-- A palette number for the Primary, Secondary and Accent pieces, in that order. 0 leaves a piece as it came.
export type Coat = { number }
-- `level` is the level that unlocks a color, and `achievement` the ID of the achievement that does. Everyone has the
-- colors without either.
export type Color = { name: string, rgb: { number }, level: number?, achievement: string? }

-- A part has one finish for all its pieces. Saves store positions in this list, so only ever add to the end.
Paint.FINISHES = { "Matte", "Metal", "Glow" }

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
	{ name = "Arc Blue", rgb = { 60, 120, 255 }, level = 5 },
	{ name = "Signal Red", rgb = { 220, 30, 40 }, level = 5 },
	{ name = "Slime", rgb = { 170, 255, 60 }, level = 5 },
	{ name = "Ultraviolet", rgb = { 140, 60, 255 }, level = 5 },
	{ name = "Molten", rgb = { 255, 90, 10 }, level = 12 },
	{ name = "Brass", rgb = { 190, 150, 70 }, level = 12 },
	{ name = "Gunmetal", rgb = { 80, 88, 98 }, level = 12 },
	{ name = "Slag", rgb = { 95, 70, 60 }, level = 12 },
	{ name = "Showroom White", rgb = { 245, 245, 250 }, level = 20 },
	{ name = "Pitch Black", rgb = { 12, 12, 14 }, level = 20 },
	{ name = "Champagne", rgb = { 225, 200, 160 }, level = 20 },
	{ name = "Cherry", rgb = { 120, 10, 30 }, level = 20 },
	{ name = "Bumper Yellow", rgb = { 255, 220, 0 }, achievement = "RamKills10" },
	{ name = "Grinder Sparks", rgb = { 255, 165, 75 }, achievement = "BladeKills100" },
	{ name = "Giant Teal", rgb = { 0, 110, 110 }, achievement = "GiantKills10" },
	{ name = "Victory Gold", rgb = { 255, 200, 60 }, achievement = "Wins10" },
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

-- Reads a finish from a client or a save without trusting it. 0 leaves the part as it came.
function Paint.readFinish(raw: unknown): number?
	if type(raw) == "number" and (raw == 0 or Paint.FINISHES[raw]) then
		return raw
	end
	return nil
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
