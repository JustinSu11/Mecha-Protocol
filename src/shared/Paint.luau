--!strict
-- The palette, and the colors on one part. ColorLocks says who may use which color.
local Paint = {}

-- A palette number for the Primary, Secondary and Accent pieces and for the effects, in that order. 0 leaves an area in
-- the default color of its part.
export type Coat = { number }
-- `level` is the level that unlocks a color, and `achievement` the ID of the achievement that does. Everyone has the
-- colors without any of these. `pack` is the ID of the pack that has the color.
export type Color = { name: string, rgb: { number }, level: number?, achievement: string?, pack: string? }
-- A pack with a `season` only comes from the premium track of that season. The shop never sells it. A `limited` one has
-- numbered copies and sells out. See LimitedStock.
export type Pack = { id: string, name: string, season: number?, limited: boolean?, colors: { Color } }

-- A part has one finish for all its pieces. Saves store positions in this list, so only ever add to the end.
Paint.FINISHES = { "Matte", "Metal", "Glow", "Rust", "Tread", "Foil", "Concrete" }
-- Everyone has the first ones. The shop sells the others.
Paint.FREE_FINISHES = 3

-- How many color schemes a player can save.
Paint.MAX_SCHEMES = 8

-- The areas of a part that have a color of their own. EffectColor says what the last one does. Saves store positions in
-- this list, so only ever add to the end.
Paint.CHANNELS = { "Primary", "Secondary", "Accent", "Effects" }
-- Coats from before the effects had a color are this long.
local OLD_COAT = 3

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

-- The palettes from the shop and from the season pass. Their colors follow the ones above in this order, so only ever add
-- whole palettes to the end. Saves and products store the IDs.
local packs: { Pack } = {
	{
		id = "Frostbite",
		name = "Frostbite",
		colors = {
			{ name = "Frost White", rgb = { 232, 244, 250 } },
			{ name = "Ice Sheet", rgb = { 196, 225, 238 } },
			{ name = "Glacier", rgb = { 143, 191, 214 } },
			{ name = "Cold Steel", rgb = { 108, 138, 156 } },
			{ name = "Deep Freeze", rgb = { 46, 90, 122 } },
			{ name = "Polar Night", rgb = { 21, 38, 56 } },
			{ name = "Breath Fog", rgb = { 213, 219, 223 } },
			{ name = "Blue Ice", rgb = { 95, 180, 229 } },
			{ name = "Icicle", rgb = { 169, 232, 242 } },
			{ name = "Snow Shadow", rgb = { 154, 168, 188 } },
			{ name = "Frozen Mud", rgb = { 92, 87, 80 } },
			{ name = "Numb Violet", rgb = { 138, 143, 196 } },
		},
	},
	{
		id = "Wasteland",
		name = "Wasteland",
		colors = {
			{ name = "Dune", rgb = { 217, 185, 138 } },
			{ name = "Sandstorm", rgb = { 196, 154, 98 } },
			{ name = "Dry Clay", rgb = { 168, 111, 72 } },
			{ name = "Canyon", rgb = { 140, 74, 48 } },
			{ name = "Dust", rgb = { 184, 168, 150 } },
			{ name = "Dead Grass", rgb = { 166, 154, 91 } },
			{ name = "Cactus", rgb = { 95, 122, 76 } },
			{ name = "Sun Bleach", rgb = { 240, 226, 196 } },
			{ name = "Scorched Earth", rgb = { 74, 51, 40 } },
			{ name = "Salt Flat", rgb = { 230, 221, 210 } },
			{ name = "Mirage", rgb = { 143, 176, 174 } },
			{ name = "Vulture", rgb = { 51, 41, 31 } },
		},
	},
	{
		id = "Biohazard",
		name = "Biohazard",
		colors = {
			{ name = "Acid", rgb = { 182, 240, 0 } },
			{ name = "Radium", rgb = { 124, 255, 79 } },
			{ name = "Sludge", rgb = { 79, 97, 40 } },
			{ name = "Mutagen", rgb = { 0, 194, 110 } },
			{ name = "Bile", rgb = { 157, 161, 36 } },
			{ name = "Petri", rgb = { 201, 242, 176 } },
			{ name = "Swamp Gas", rgb = { 110, 143, 106 } },
			{ name = "Infection", rgb = { 142, 47, 99 } },
			{ name = "Hazmat", rgb = { 245, 216, 0 } },
			{ name = "Spore", rgb = { 168, 143, 176 } },
			{ name = "Quarantine", rgb = { 240, 138, 0 } },
			{ name = "Vat Black", rgb = { 20, 31, 20 } },
		},
	},
	{
		id = "Furnace",
		name = "Furnace",
		colors = {
			{ name = "White Heat", rgb = { 255, 241, 207 } },
			{ name = "Forge", rgb = { 255, 181, 46 } },
			{ name = "Ember", rgb = { 242, 100, 26 } },
			{ name = "Cinder", rgb = { 181, 54, 26 } },
			{ name = "Blood Iron", rgb = { 122, 26, 20 } },
			{ name = "Charcoal", rgb = { 42, 38, 36 } },
			{ name = "Smelter", rgb = { 217, 138, 61 } },
			{ name = "Hot Copper", rgb = { 199, 104, 63 } },
			{ name = "Ash Cloud", rgb = { 140, 133, 128 } },
			{ name = "Burnt Umber", rgb = { 90, 51, 34 } },
			{ name = "Flare", rgb = { 255, 74, 46 } },
			{ name = "Clinker", rgb = { 76, 64, 60 } },
		},
	},
	{
		id = "Neon",
		name = "Dead Neon",
		colors = {
			{ name = "Hot Pink", rgb = { 255, 46, 147 } },
			{ name = "Cyan Tube", rgb = { 0, 229, 255 } },
			{ name = "Lime Tube", rgb = { 174, 255, 0 } },
			{ name = "Violet Tube", rgb = { 157, 59, 255 } },
			{ name = "Laser Red", rgb = { 255, 23, 68 } },
			{ name = "Orange Tube", rgb = { 255, 122, 0 } },
			{ name = "Electric Blue", rgb = { 41, 98, 255 } },
			{ name = "Mint Tube", rgb = { 61, 255, 181 } },
			{ name = "Yellow Tube", rgb = { 255, 240, 0 } },
			{ name = "Magenta Tube", rgb = { 230, 0, 214 } },
			{ name = "Night Street", rgb = { 16, 16, 31 } },
			{ name = "Wet Asphalt", rgb = { 43, 45, 61 } },
		},
	},
	{
		id = "Regal",
		name = "Crown Jewels",
		colors = {
			{ name = "Crown Gold", rgb = { 212, 167, 44 } },
			{ name = "Royal Purple", rgb = { 91, 42, 134 } },
			{ name = "Ruby", rgb = { 176, 18, 46 } },
			{ name = "Emerald", rgb = { 11, 122, 75 } },
			{ name = "Sapphire", rgb = { 23, 70, 162 } },
			{ name = "Ivory", rgb = { 244, 236, 218 } },
			{ name = "Old Silver", rgb = { 180, 184, 188 } },
			{ name = "Velvet", rgb = { 92, 15, 44 } },
			{ name = "Amethyst", rgb = { 148, 96, 196 } },
			{ name = "Onyx", rgb = { 23, 21, 26 } },
			{ name = "Rose Gold", rgb = { 214, 154, 134 } },
			{ name = "Topaz", rgb = { 224, 160, 48 } },
		},
	},
	{
		id = "Surplus",
		name = "Army Surplus",
		colors = {
			{ name = "Olive Drab", rgb = { 90, 95, 53 } },
			{ name = "Field Gray", rgb = { 107, 112, 104 } },
			{ name = "Khaki", rgb = { 181, 166, 120 } },
			{ name = "Canvas", rgb = { 143, 132, 101 } },
			{ name = "Tent Green", rgb = { 63, 79, 56 } },
			{ name = "Gun Oil", rgb = { 44, 47, 46 } },
			{ name = "Webbing", rgb = { 117, 105, 74 } },
			{ name = "Ration Tin", rgb = { 163, 166, 156 } },
			{ name = "Medic Red", rgb = { 168, 42, 42 } },
			{ name = "Naval Blue", rgb = { 52, 70, 94 } },
			{ name = "Desert Tan", rgb = { 203, 179, 140 } },
			{ name = "Boot Brown", rgb = { 75, 56, 40 } },
		},
	},
	{
		id = "Candy",
		name = "Sugar Crash",
		colors = {
			{ name = "Bubblegum", rgb = { 255, 155, 200 } },
			{ name = "Cotton Candy", rgb = { 255, 196, 227 } },
			{ name = "Mint Cream", rgb = { 189, 242, 218 } },
			{ name = "Lemon Drop", rgb = { 255, 240, 154 } },
			{ name = "Blueberry", rgb = { 127, 140, 240 } },
			{ name = "Grape Soda", rgb = { 165, 107, 214 } },
			{ name = "Peach Ring", rgb = { 255, 180, 143 } },
			{ name = "Cherry Pop", rgb = { 240, 67, 106 } },
			{ name = "Sky Taffy", rgb = { 154, 216, 255 } },
			{ name = "Lime Sherbet", rgb = { 207, 240, 138 } },
			{ name = "Vanilla", rgb = { 255, 246, 224 } },
			{ name = "Cocoa", rgb = { 107, 68, 51 } },
		},
	},
	{
		id = "Abyss",
		name = "Deep Abyss",
		colors = {
			{ name = "Trench", rgb = { 7, 26, 43 } },
			{ name = "Kelp", rgb = { 31, 74, 58 } },
			{ name = "Coral", rgb = { 232, 112, 90 } },
			{ name = "Lagoon", rgb = { 22, 128, 140 } },
			{ name = "Sea Foam", rgb = { 168, 220, 203 } },
			{ name = "Anglerfish", rgb = { 242, 232, 92 } },
			{ name = "Squid Ink", rgb = { 27, 23, 38 } },
			{ name = "Barnacle", rgb = { 154, 148, 132 } },
			{ name = "Tide", rgb = { 47, 111, 168 } },
			{ name = "Jellyfish", rgb = { 201, 162, 230 } },
			{ name = "Shipwreck", rgb = { 90, 70, 54 } },
			{ name = "Pearl", rgb = { 236, 230, 228 } },
		},
	},
	{
		id = "Graveyard",
		name = "Graveyard",
		colors = {
			{ name = "Tombstone", rgb = { 139, 142, 140 } },
			{ name = "Grave Moss", rgb = { 94, 111, 78 } },
			{ name = "Coffin", rgb = { 74, 47, 34 } },
			{ name = "Shroud", rgb = { 207, 203, 192 } },
			{ name = "Old Blood", rgb = { 87, 20, 20 } },
			{ name = "Moonlight", rgb = { 185, 198, 218 } },
			{ name = "Wilted Rose", rgb = { 156, 74, 92 } },
			{ name = "Raven", rgb = { 28, 30, 38 } },
			{ name = "Candle Wax", rgb = { 235, 221, 176 } },
			{ name = "Ghost", rgb = { 221, 232, 230 } },
			{ name = "Marrow", rgb = { 217, 195, 168 } },
			{ name = "Night Soil", rgb = { 48, 40, 32 } },
		},
	},
	{
		id = "Aurora",
		name = "Northern Lights",
		colors = {
			{ name = "Aurora Green", rgb = { 75, 227, 160 } },
			{ name = "Aurora Teal", rgb = { 34, 184, 176 } },
			{ name = "Aurora Rose", rgb = { 229, 115, 181 } },
			{ name = "Aurora Violet", rgb = { 124, 92, 224 } },
			{ name = "Starlight", rgb = { 240, 243, 255 } },
			{ name = "Solar Wind", rgb = { 244, 201, 93 } },
			{ name = "Twilight", rgb = { 59, 63, 122 } },
			{ name = "Horizon", rgb = { 242, 154, 126 } },
			{ name = "Comet", rgb = { 165, 200, 240 } },
			{ name = "Void Blue", rgb = { 14, 16, 48 } },
			{ name = "Nebula", rgb = { 147, 64, 126 } },
			{ name = "Meteor", rgb = { 94, 100, 112 } },
		},
	},
	{
		id = "Circus",
		name = "Broken Circus",
		colors = {
			{ name = "Big Top Red", rgb = { 211, 32, 46 } },
			{ name = "Ringmaster", rgb = { 122, 15, 31 } },
			{ name = "Juggler Green", rgb = { 47, 168, 79 } },
			{ name = "Greasepaint", rgb = { 247, 243, 238 } },
			{ name = "Popcorn", rgb = { 249, 231, 160 } },
			{ name = "Balloon", rgb = { 242, 92, 154 } },
			{ name = "Cage Iron", rgb = { 77, 82, 87 } },
			{ name = "Tent Stripe", rgb = { 232, 120, 42 } },
			{ name = "Clown Blue", rgb = { 47, 125, 225 } },
			{ name = "Tightrope", rgb = { 199, 155, 91 } },
			{ name = "Ticket Stub", rgb = { 242, 193, 78 } },
			{ name = "Midway Violet", rgb = { 108, 63, 166 } },
		},
	},
	{
		id = "FreshWeld",
		name = "Fresh Weld",
		season = 1,
		colors = {
			{ name = "Arc White", rgb = { 242, 248, 255 } },
			{ name = "Weld Glow", rgb = { 111, 211, 255 } },
			{ name = "Torch Violet", rgb = { 122, 92, 255 } },
			{ name = "Heat Tint", rgb = { 217, 139, 74 } },
		},
	},
	{
		id = "ChromeWorks",
		name = "Chrome Works",
		season = 1,
		colors = {
			{ name = "Mirror Chrome", rgb = { 214, 221, 228 } },
			{ name = "Black Chrome", rgb = { 58, 64, 72 } },
			{ name = "Machine Teal", rgb = { 31, 143, 138 } },
			{ name = "Polish Cream", rgb = { 241, 232, 210 } },
		},
	},
	{
		id = "ForemansGold",
		name = "Foreman's Gold",
		season = 1,
		colors = {
			{ name = "Foreman Gold", rgb = { 229, 178, 43 } },
			{ name = "Crane Yellow", rgb = { 255, 200, 0 } },
			{ name = "Deep Enamel", rgb = { 20, 48, 92 } },
			{ name = "Signal Enamel", rgb = { 200, 16, 46 } },
		},
	},
	-- The limited palettes. The names and colors are Claude's choice.
	{
		id = "MoltenSlag",
		name = "Molten Slag",
		limited = true,
		colors = {
			{ name = "Burnt Crust", rgb = { 43, 26, 18 } },
			{ name = "Cooling Slag", rgb = { 107, 42, 16 } },
			{ name = "Molten Pour", rgb = { 255, 106, 0 } },
			{ name = "Furnace Mouth", rgb = { 255, 207, 46 } },
			{ name = "Ladle Steel", rgb = { 90, 95, 102 } },
			{ name = "Baked Clay", rgb = { 138, 59, 18 } },
			{ name = "Ember Drip", rgb = { 255, 154, 60 } },
			{ name = "Ash Bed", rgb = { 36, 39, 44 } },
			{ name = "Red Heat", rgb = { 196, 74, 8 } },
			{ name = "Melt White", rgb = { 255, 224, 138 } },
			{ name = "Tap Iron", rgb = { 59, 63, 70 } },
			{ name = "Dead Coal", rgb = { 21, 23, 25 } },
		},
	},
	{
		id = "CoolantLeak",
		name = "Coolant Leak",
		limited = true,
		colors = {
			{ name = "Sump Water", rgb = { 11, 43, 42 } },
			{ name = "Reactor Coolant", rgb = { 0, 224, 198 } },
			{ name = "Coolant Mist", rgb = { 182, 255, 244 } },
			{ name = "Pipe Grey", rgb = { 58, 63, 70 } },
			{ name = "Deep Tank", rgb = { 15, 92, 87 } },
			{ name = "Verdigris Line", rgb = { 34, 166, 153 } },
			{ name = "Pressure Foam", rgb = { 230, 255, 251 } },
			{ name = "Pump Black", rgb = { 28, 32, 36 } },
			{ name = "Drip Tray", rgb = { 8, 127, 120 } },
			{ name = "Leak Glow", rgb = { 106, 242, 224 } },
			{ name = "Radiator Fin", rgb = { 89, 98, 109 } },
			{ name = "Drain Hole", rgb = { 16, 19, 22 } },
		},
	},
	{
		id = "GildedWreck",
		name = "Gilded Wreck",
		limited = true,
		colors = {
			{ name = "Vault Dark", rgb = { 29, 22, 8 } },
			{ name = "Gold Leaf", rgb = { 212, 160, 23 } },
			{ name = "Gold Glint", rgb = { 255, 241, 184 } },
			{ name = "Worn Brass", rgb = { 107, 91, 62 } },
			{ name = "Old Lacquer", rgb = { 59, 45, 16 } },
			{ name = "Heavy Gold", rgb = { 168, 120, 8 } },
			{ name = "Pale Gilt", rgb = { 242, 209, 107 } },
			{ name = "Wreck Soot", rgb = { 42, 38, 32 } },
			{ name = "Tarnish", rgb = { 125, 90, 8 } },
			{ name = "Bullion", rgb = { 232, 185, 58 } },
			{ name = "Dusty Trim", rgb = { 143, 130, 102 } },
			{ name = "Hull Black", rgb = { 18, 16, 12 } },
		},
	},
	{
		id = "BluedSteel",
		name = "Blued Steel",
		season = 1,
		colors = {
			{ name = "Gun Blue", rgb = { 38, 62, 104 } },
			{ name = "Straw Temper", rgb = { 201, 168, 92 } },
			{ name = "Peacock Temper", rgb = { 24, 104, 158 } },
			{ name = "Purple Temper", rgb = { 96, 58, 122 } },
		},
	},
	{
		id = "NightShift",
		name = "Night Shift",
		season = 1,
		colors = {
			{ name = "Floodlight", rgb = { 255, 238, 196 } },
			{ name = "Sodium Lamp", rgb = { 255, 158, 44 } },
			{ name = "Yard Tarmac", rgb = { 44, 46, 52 } },
			{ name = "Reflector Lime", rgb = { 196, 255, 0 } },
		},
	},
}

for _, pack in packs do
	for _, color in pack.colors do
		table.insert(palette, { name = color.name, rgb = color.rgb, pack = pack.id })
	end
end

Paint.palette = palette
Paint.packs = packs

-- Reads a coat from a client or a save without trusting it. Returns nothing if it isn't one.
function Paint.read(raw: unknown): Coat?
	if type(raw) ~= "table" then
		return nil
	end
	local count = 0
	for _ in raw :: { [unknown]: unknown } do
		count += 1
	end
	local coat: Coat = {}
	for channel in Paint.CHANNELS do
		local color = (raw :: { unknown })[channel]
		if channel > OLD_COAT and count == OLD_COAT then
			color = 0
		end
		if type(color) ~= "number" or (color ~= 0 and not palette[color]) then
			return nil
		end
		coat[channel] = color
	end
	return if count == #coat or count == OLD_COAT then coat else nil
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
