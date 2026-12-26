--!strict
-- At its lowest graphics level Roblox draws nothing that is more than 500 studs from the camera. In Studio on 2026-12-26 a rival at
-- 1,220 studs was missing there, and a mech of 33 cubes was missing in its own pilot's view. Boxes stand in for them then. On better
-- devices both are drawn, so a box must never show outside of its piece.
local roblox = require("@lune/roblox")
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Vector3 = roblox.Vector3
local FarShape = luau.load(fs.readFile("src/shared/FarShape.luau"), {
	debugName = "FarShape",
	environment = { Vector3 = Vector3 },
})() :: any

-- What Studio showed: complete with its middle at 401 studs and its far corner at 589, parts missing from 608, all gone at 691. The
-- pilot of a giant starts 760 studs behind it. A usual mech is complete in its own view, up to 355 studs away.
local GIANT, USUAL = 330, 100
assert(FarShape.isFar(608, GIANT, false), "A giant loses its first parts before its boxes are there")
assert(FarShape.isFar(760, GIANT, false), "The pilot of a giant looks at bare ground")
assert(FarShape.isFar(480, USUAL, false), "A rival vanishes at 500 studs")
assert(not FarShape.isFar(355, USUAL, false), "A usual mech gets boxes in its own pilot's view")
-- One that stays at the edge doesn't get and lose them again and again.
assert(FarShape.isFar(395, USUAL, true) and not FarShape.isFar(395, USUAL, false), "The boxes flicker at the edge")

local block = { size = Vector3.new(40, 10, 60), isMesh = false }
local inside = FarShape.inside(block)
assert(inside.X < 40 and inside.Y < 10 and inside.Z < 60, "The box in a block shows on its sides")
local model = FarShape.inside({ size = Vector3.new(40, 80, 40), isMesh = true })
assert(model.X <= 20 and model.Y <= 40 and model.Z <= 20, "The box in a model sticks out of it")

-- The biggest pieces make the outline, and a phone can't draw them all.
local pieces: { any } = {}
for index = 1, 300 do
	pieces[index] = { size = Vector3.one * (10 + index % 7), isMesh = index % 2 == 0 }
end
pieces[123] = { size = Vector3.new(90, 40, 70), isMesh = false }
pieces[222] = { size = Vector3.new(300, 300, 3), isMesh = false }
local picked = FarShape.pick(pieces)
assert(picked[1] == 123, "The biggest block of a mech has no box")
assert(
	#picked >= 10 and #picked * 16 <= 400,
	`{#picked} boxes on each mech are too few to tell it, or too many for a phone`
)
-- Weapons reach 3,000 studs (docs/DESIGN.md), and a rival has to be in sight that far away. The camera has to be between the specks.
for _, index in picked do
	local size = FarShape.inside(pieces[index])
	local reach = math.min(size.X, size.Y, size.Z) / FarShape.CUBE * FarShape.SPECK
	assert(reach > 3000, `A box of {size} vanishes from {reach} studs away`)
end
assert(#FarShape.pick({}) == 0, "A mech without parts gets boxes")
print("ok: a far mech stays in sight on weak phones, and its boxes stay inside of its pieces")
