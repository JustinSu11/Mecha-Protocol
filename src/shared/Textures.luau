--!strict
-- The textures. Justin decided on 2026-12-22 that they work like palettes, that they are free, and that players can put
-- one on whatever piece they want. A texture changes no numbers. It covers the first two colors of a part. The accent, the
-- bare metal, the glow and the aura stay, so a part still shows its grade and its set.
--
-- A build stores a texture as the finish of a part, as FIRST plus its place in this list. So only ever add to the end.
local Textures = {}

-- `id` is what models/kit/textures.py calls its pictures. The rest are their addresses on Roblox, empty until they are
-- uploaded: `color` is the texture in its own colors, `paint` the see-through one that lies over a paint color, and
-- `glow` says which lines of it glow.
export type Texture = { id: string, name: string, color: string, paint: string, glow: string? }

Textures.list = {
	{ id = "splinter", name = "Splinter Camo", color = "", paint = "" },
	{ id = "worn", name = "Worn Paint", color = "", paint = "" },
	{ id = "rust", name = "Rust", color = "", paint = "" },
	{ id = "plated", name = "Armor Panels", color = "", paint = "" },
	{ id = "folded", name = "Folded Steel", color = "", paint = "" },
	{ id = "ember", name = "Ember Cracks", color = "", paint = "", glow = "" },
	{ id = "digital", name = "Digital Camo", color = "", paint = "" },
	{ id = "woodland", name = "Field Camo", color = "", paint = "" },
	{ id = "frost", name = "Ice", color = "", paint = "" },
	{ id = "verdigris", name = "Old Bronze", color = "", paint = "" },
	{ id = "conduit", name = "Power Lines", color = "", paint = "", glow = "" },
	{ id = "carbon", name = "Forged Carbon", color = "", paint = "" },
	{ id = "gilded", name = "Gold Cracks", color = "", paint = "" },
	{ id = "scrapyard", name = "Welded Scrap", color = "", paint = "" },
} :: { Texture }

-- The finishes have the numbers below. The first texture is one above.
Textures.FIRST = 100

-- The texture with this finish number. Nothing for a finish such as Matte.
function Textures.get(finish: number?): Texture?
	return if finish then Textures.list[finish - Textures.FIRST] else nil
end

return Textures
