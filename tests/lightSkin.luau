--!strict
local LightSkin = require("../src/shared/LightSkin")

local pieces: { LightSkin.Piece } = {}
for volume = 1, 20 do
	table.insert(pieces, { volume = volume, neon = volume % 4 == 0 })
end
local kept: { number } = {}
for index, stays in LightSkin.keep(pieces) do
	if stays then
		table.insert(kept, index)
	end
end
assert(table.concat(kept, " ") == "12 13 14 15 16 17 18 19 20", "The biggest glowing piece and the 8 biggest others")

-- A part painted with Glow all over keeps as many pieces as any other.
local glow: { LightSkin.Piece } = {}
for volume = 1, 20 do
	table.insert(glow, { volume = volume, neon = true })
end
local glowing = 0
for _, stays in LightSkin.keep(glow) do
	glowing += if stays then 1 else 0
end
assert(glowing == 9, `A glowing part kept {glowing} pieces`)

-- A simple part keeps everything, and equal pieces always give the same choice.
local few = LightSkin.keep({ { volume = 1, neon = false }, { volume = 1, neon = true } })
assert(#few == 2 and few[1] and few[2])
assert(#LightSkin.keep({}) == 0)
local same: { LightSkin.Piece } = {}
for _ = 1, 12 do
	table.insert(same, { volume = 5, neon = false })
end
local choice = LightSkin.keep(same)
assert(choice[1] and choice[8] and not choice[9])

assert(not LightSkin.wanted(799, false) and LightSkin.wanted(800, false))
assert(LightSkin.wanted(750, true) and not LightSkin.wanted(699, true), "A mech at the edge would flicker")
print("ok: which pieces stay, ties, simple parts and the switching distance")
