--!strict
local LightSkin = require("../src/shared/LightSkin")

local pieces: { LightSkin.Piece } = {}
for volume = 1, 20 do
	table.insert(pieces, { volume = volume, neon = volume % 4 == 0, fine = false })
end
local kept: { number } = {}
for index, stays in LightSkin.keep(pieces, 2) do
	if stays then
		table.insert(kept, index)
	end
end
assert(table.concat(kept, " ") == "12 13 14 15 16 17 18 19 20", "The biggest glowing piece and the 8 biggest others")

-- A part painted with Glow all over keeps as many pieces as any other.
local glow: { LightSkin.Piece } = {}
for volume = 1, 20 do
	table.insert(glow, { volume = volume, neon = true, fine = false })
end
local glowing = 0
for _, stays in LightSkin.keep(glow, 2) do
	glowing += if stays then 1 else 0
end
assert(glowing == 9, `A glowing part kept {glowing} pieces`)

-- A simple part keeps everything, and equal pieces always give the same choice.
local few = LightSkin.keep({
	{ volume = 1, neon = false, fine = false },
	{ volume = 1, neon = true, fine = false },
}, 2)
assert(#few == 2 and few[1] and few[2])
assert(#LightSkin.keep({}, 2) == 0)
local same: { LightSkin.Piece } = {}
for _ = 1, 12 do
	table.insert(same, { volume = 5, neon = false, fine = false })
end
local choice = LightSkin.keep(same, 2)
assert(choice[1] and choice[8] and not choice[9])

-- A pair stays together when the limit would cut between its two pieces.
local pair: { LightSkin.Piece } = {}
for _, volume in { 20, 19, 18, 17, 16, 15, 14, 5, 5, 3, 2 } do
	table.insert(pair, { volume = volume, neon = false, fine = false })
end
local both = LightSkin.keep(pair, 2)
assert(both[8] and both[9] and not both[10] and not both[11], "A beam lost one of its two grips")

-- The real beam has a pin that is almost as big as its two grips, and that doesn't make three of them.
local beam: { LightSkin.Piece } = {}
for _, volume in { 900, 800, 700, 600, 500, 400, 173.2803, 172.5, 172.5, 90 } do
	table.insert(beam, { volume = volume, neon = false, fine = false })
end
local grips = LightSkin.keep(beam, 2)
assert(grips[8] and grips[9] and not grips[10], "The pin made a beam lose one of its grips")

-- Fine pieces go first, however big they are, and everything else stays until the mech is far away.
local mixed: { LightSkin.Piece } = {
	{ volume = 9, neon = false, fine = true },
	{ volume = 1, neon = false, fine = false },
	{ volume = 8, neon = true, fine = true },
	{ volume = 1, neon = true, fine = false },
}
for level = 0, 2 do
	local stays = LightSkin.keep(mixed, level)
	assert(stays[1] == (level == 0) and stays[3] == (level == 0), `Fine pieces at step {level}`)
	assert(stays[2] and stays[4], `A model lost its outline at step {level}`)
end

-- A Blender leg has 15 meshes. Far away it only loses its fine ones, or the foot would lose its shape.
local leg: { LightSkin.Piece } = {}
for mesh = 1, 15 do
	table.insert(leg, { volume = mesh, neon = false, fine = mesh % 5 == 0 })
end
for mesh, stays in LightSkin.keep(leg, 2) do
	assert(stays == (mesh % 5 ~= 0), `Mesh {mesh} of a leg`)
end

-- The claw of Aftershock, the first arched spider leg of grade 9, is a fine piece. The rest of its foot ends 4.7 studs higher, so
-- without the claw the mech hangs in the air. The bolts further up still go.
local claw: { LightSkin.Piece } = {
	{ volume = 60, neon = false, fine = false, bottom = -15.2 },
	{ volume = 50, neon = false, fine = true, bottom = -20 },
	{ volume = 40, neon = false, fine = true, bottom = -12 },
	{ volume = 30, neon = false, fine = true },
}
-- This foot stands on a piece that stays anyway.
local sole: { LightSkin.Piece } = {
	{ volume = 60, neon = false, fine = false, bottom = -20 },
	{ volume = 50, neon = false, fine = true, bottom = -19.9 },
}
for level = 1, 2 do
	local stays = LightSkin.keep(claw, level)
	assert(stays[1] and stays[2], `A leg lost the claw it stands on at step {level}`)
	assert(not stays[3] and not stays[4], `A leg kept its bolts at step {level}`)
	assert(not LightSkin.keep(sole, level)[2], `A foot kept a piece it doesn't stand on at step {level}`)
end

assert(LightSkin.level(249, 0) == 0 and LightSkin.level(250, 0) == 1)
assert(LightSkin.level(225, 1) == 1 and LightSkin.level(224, 1) == 0, "A mech at the edge would flicker")
assert(LightSkin.level(799, 1) == 1 and LightSkin.level(800, 1) == 2 and LightSkin.level(800, 0) == 2)
assert(LightSkin.level(700, 2) == 2 and LightSkin.level(699, 2) == 1, "A mech at the edge would flicker")
assert(LightSkin.level(100, 2) == 0)
print("ok: which pieces stay, ties, simple parts, fine detail and the switching distances")
