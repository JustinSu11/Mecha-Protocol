--!strict
-- The four kinds of body block, as in Robocraft: medium, heavy, light and compact. Justin asked for them on 2026-12-22.
-- Every shape comes in each kind, all shapes of a kind have the same numbers, and all of them are free.
local Chassis = {}

-- `prefix` starts the ID of each block of the kind, such as HeavyJunkCube. The numbers are for one grid cell.
-- `counts` is as how many parts one block counts toward the part limit, if it isn't one. `color` is what an unpainted
-- block looks like, and `surface` the MaterialVariant with its pattern, which stays on it when it is painted. The big
-- medium block has neither: it keeps the colors of its look.
export type Kind = {
	name: string,
	prefix: string,
	power: number,
	health: number,
	weight: number,
	counts: number?,
	color: { number }?,
	surface: string?,
}

-- The medium block has the numbers the plain cube always had. The others stand to it as in Robocraft, where a medium
-- block has 2000 health and weighs 10, a heavy one 2800 and 70, a light one 1500 and 0.8, and a compact one 4500 and 2.5
-- while it takes three times the CPU (https://wikiwiki.jp/robocraftjp/Chassis).
Chassis.KINDS = {
	{
		name = "Medium",
		prefix = "",
		power = 5,
		health = 32,
		weight = 2,
		color = { 161, 167, 175 },
		surface = "MediumBlock",
	},
	{
		name = "Heavy",
		prefix = "Heavy",
		power = 5,
		health = 45,
		weight = 14,
		color = { 101, 107, 115 },
		surface = "HeavyBlock",
	},
	{
		name = "Light",
		prefix = "Light",
		power = 5,
		health = 24,
		weight = 0.2,
		color = { 217, 221, 225 },
		surface = "LightBlock",
	},
	{
		name = "Compact",
		prefix = "Compact",
		power = 15,
		health = 72,
		weight = 0.5,
		counts = 3,
		color = { 115, 156, 162 },
		surface = "CompactBlock",
	},
} :: { Kind }

-- The shapes, in the order the builder lists them, and how many cells each one fills.
Chassis.SHAPES = {
	{ id = "JunkCube", cells = 1 },
	{ id = "JunkSlope", cells = 1 },
	{ id = "JunkCorner", cells = 1 },
	{ id = "JunkInnerCorner", cells = 1 },
	{ id = "JunkPyramid", cells = 1 },
	{ id = "JunkPoint", cells = 1 },
	{ id = "JunkCutCorner", cells = 1 },
	{ id = "JunkRoundSlope", cells = 1 },
	{ id = "JunkRoundCorner", cells = 1 },
	{ id = "JunkRoundInner", cells = 1 },
	{ id = "JunkHollowSlope", cells = 1 },
	{ id = "JunkHollowCorner", cells = 1 },
	{ id = "JunkHollowInner", cells = 1 },
	{ id = "JunkCone", cells = 1 },
	-- The big block, which comes in many looks. See Designs.
	{ id = "JunkFrame", cells = 8 },
}

-- The kind with this name.
function Chassis.kind(name: string): Kind?
	for _, kind in Chassis.KINDS do
		if kind.name == name then
			return kind
		end
	end
	return nil
end

return Chassis
