--!strict
-- The textures. Justin decided on 2026-12-22 that they work like palettes, that they are free, and that players can put
-- one on whatever piece they want. A texture changes no numbers. It covers the first two colors of a part. The accent, the
-- bare metal, the glow and the aura stay, so a part still shows its grade and its set.
--
-- A build stores a texture as the finish of a part, as FIRST plus its place in this list. So only ever add to the end.
local Textures = {}

-- `id` is what models/kit/textures.py calls its pictures.
export type Texture = { id: string, name: string }

Textures.list = {
	{ id = "splinter", name = "Splinter Camo" },
	{ id = "worn", name = "Worn Paint" },
	{ id = "rust", name = "Rust" },
	{ id = "plated", name = "Armor Panels" },
	{ id = "folded", name = "Folded Steel" },
	{ id = "ember", name = "Ember Cracks" },
	{ id = "digital", name = "Digital Camo" },
	{ id = "woodland", name = "Field Camo" },
	{ id = "frost", name = "Ice" },
	{ id = "verdigris", name = "Old Bronze" },
	{ id = "conduit", name = "Power Lines" },
	{ id = "carbon", name = "Forged Carbon" },
	{ id = "gilded", name = "Gold Cracks" },
	{ id = "scrapyard", name = "Welded Scrap" },
} :: { Texture }

-- The finishes have the numbers below. The first texture is one above.
Textures.FIRST = 100

-- The texture with this finish number. Nothing for a finish such as Matte.
function Textures.get(finish: number?): Texture?
	return if finish then Textures.list[finish - Textures.FIRST] else nil
end

return Textures
