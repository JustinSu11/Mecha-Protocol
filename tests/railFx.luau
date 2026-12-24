-- Checks the effects of the railguns. Justin on 2026-12-22: "railguns need vfx, right now therees just a glow", parts of one
-- set have the same effect, and rarity shows through effects.
local Parts = require("../src/shared/Parts")
local RailFx = require("../src/shared/RailFx")
local Sets = require("../src/shared/Sets")

local GRADES = {
	"Junk",
	"Salvage",
	"Street",
	"Riot",
	"Military",
	"Siege",
	"Warlord",
	"Colossus",
	"Cataclysm",
	"Extinction",
	"God",
	"Forbidden",
}

local before: RailFx.Look? = nil
for index, grade in GRADES do
	local id = `{grade}Railgun`
	local look = assert(RailFx.looks[id], `{id} has nothing but its glow`)
	assert(look.arcs >= 1 and look.arcsLight >= 1, `{id}: no current jumps between its rails`)
	assert(look.arcsLight < look.arcs or look.arcs == 1, `{id}: a phone draws as much as a PC`)
	-- The old line of every gun was 1 stud wide, next to a mech of about 100.
	assert(look.wide >= 3, `{id}: its beam is as thin as the shot of any other gun`)
	-- On 2026-12-24 the beam was pale in front of the bright sky.
	for channel = 1, 3 do
		assert(look.dark[channel] <= look.color[channel] / 2, `{id}: its beam has no dark edge`)
	end
	if index >= 7 then
		local set = assert(Sets.of[id], `{id} is in no set`)
		assert(table.concat(look.color, ",") == table.concat(set.color, ","), `{id}: its shot isn't in its set's color`)
	end
	if before then
		assert(look.arcs >= before.arcs and look.rings >= before.rings, `{id}: a rarer gun shows less`)
		assert(look.wide > before.wide, `{id}: a rarer gun has no bigger beam`)
	end
	before = look
end
-- A player can color the effects (Justin, 2026-12-22), which changes the color and nothing else.
local usual, green = RailFx.looks.GodRailgun, RailFx.of("GodRailgun", 10)
assert(green and green.color[2] > green.color[1] and green.color[2] > green.color[3], "Toxic current isn't green")
assert(
	green.arcs == usual.arcs and green.rings == usual.rings and green.wide == usual.wide and green.winds == usual.winds
)
assert(
	RailFx.of("GodRailgun", 0) == usual and RailFx.of("GodRailgun", nil) == usual,
	"The default isn't the set's color"
)
assert(RailFx.of("GodCannon", 10) == nil, "A cannon got the current of a railgun")
local count = 0
for id in RailFx.looks do
	count += if Parts.first[id] == id then 1 else 0
	assert(Parts.jobs[id] == "Railgun", `{id} is no railgun`)
end
assert(count == #GRADES, "Every railgun has its effects, and nothing else")

-- The arcs stay inside a railgun: its block is 10 wide, 10 high and 48 deep, and its hub sits around the middle.
assert(RailFx.GAP_FROM > 3 and RailFx.GAP_TO + RailFx.STRAY < 24 and RailFx.GAP_HALF < 5)
-- They jump often enough to read as electricity, but not on every picture.
assert(RailFx.ARC_EVERY >= 1 / 30 and RailFx.ARC_EVERY <= 0.2)
-- The core goes first, the glow stays behind, and both are gone long before the fastest railgun fires again.
assert(RailFx.CORE_LASTS < RailFx.GLOW_LASTS and RailFx.GLOW_LASTS < 1)
