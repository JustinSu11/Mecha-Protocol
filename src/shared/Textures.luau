--!strict
-- The textures for body blocks. Justin decided on 2026-12-22 that the 36 designs of the big block become textures that work
-- like palettes: the player puts one on a single block or on all of them, and only those blocks show it. They are free
-- and change no numbers.
--
-- A build stores a texture as the finish of a block, as FIRST plus its place in this list. So only ever add to the end.
local Textures = {}

export type Texture = { id: string, name: string }

-- `id` is the build script in models/parts/ the picture is made from, by models/kit/textures.py. It is also what the
-- big block with this look was called before, see `update`.
Textures.list = {
	{ id = "JunkFrame", name = "Scrap Frame" },
	{ id = "SalvageFrame", name = "Patched Frame" },
	{ id = "StreetFrame", name = "Roll Cage" },
	{ id = "RiotFrame", name = "Barricade Frame" },
	{ id = "MilitaryFrame", name = "Steel Core" },
	{ id = "SiegeFrame", name = "Bunker Block" },
	{ id = "WarlordFrame", name = "Iron Throne" },
	{ id = "ColossusFrame", name = "Colossus Core" },
	{ id = "CataclysmFrame", name = "Faultline Frame" },
	{ id = "ExtinctionFrame", name = "Fossil Frame" },
	{ id = "GodFrame", name = "Halo Frame" },
	{ id = "ForbiddenFrame", name = "Null Frame" },
	{ id = "JunkFrame2", name = "Crusher Bale" },
	{ id = "JunkFrame3", name = "Broken Crate" },
	{ id = "SalvageFrame2", name = "Freight Block" },
	{ id = "SalvageFrame3", name = "Strongbox Block" },
	{ id = "StreetFrame2", name = "Muscle Block" },
	{ id = "StreetFrame3", name = "Arrow Block" },
	{ id = "RiotFrame2", name = "Shield Block" },
	{ id = "RiotFrame3", name = "Zipper Block" },
	{ id = "MilitaryFrame2", name = "Reactive Block" },
	{ id = "MilitaryFrame3", name = "Glacis Block" },
	{ id = "SiegeFrame2", name = "Castle Gate" },
	{ id = "SiegeFrame3", name = "Lockstone" },
	{ id = "WarlordFrame2", name = "Ivory Guard" },
	{ id = "WarlordFrame3", name = "Claw Mark Block" },
	{ id = "ColossusFrame2", name = "Basalt Block" },
	{ id = "ColossusFrame3", name = "Split Sky" },
	{ id = "CataclysmFrame2", name = "Storm Eye Block" },
	{ id = "CataclysmFrame3", name = "Warning Block" },
	{ id = "ExtinctionFrame2", name = "Drift Ice Block" },
	{ id = "ExtinctionFrame3", name = "Scythe Block" },
	{ id = "GodFrame2", name = "Golden Doors" },
	{ id = "GodFrame3", name = "First Light Block" },
	{ id = "ForbiddenFrame2", name = "Night Jaws" },
	{ id = "ForbiddenFrame3", name = "Last Minute" },
} :: { Texture }

-- Finishes have the numbers below. The first texture is one above.
Textures.FIRST = 100

local numbers: { [string]: number } = {}
for at, texture in Textures.list do
	numbers[texture.id] = Textures.FIRST + at
end

-- The texture with this finish number. Nothing for a finish such as Matte.
function Textures.get(finish: number?): Texture?
	return if finish then Textures.list[finish - Textures.FIRST] else nil
end

-- The finish number of a texture.
function Textures.number(id: string): number?
	return numbers[id]
end

-- What a big block with a look of its own, such as HeavyGodFrame, is now: its ID, and the number of its texture.
-- Nothing for any other part.
function Textures.update(id: string): (string?, number?)
	for _, prefix in { "", "Heavy", "Light", "Compact" } do
		if string.sub(id, 1, #prefix) == prefix then
			local number = numbers[string.sub(id, #prefix + 1)]
			if number and number > Textures.FIRST + 1 then
				return `{prefix}JunkFrame`, number
			end
		end
	end
	return nil, nil
end

return Textures
