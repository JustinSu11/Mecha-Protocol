--!strict
-- What a mech is made of when Roblox doesn't draw it any more. At its lowest graphics levels it draws nothing whose box is more than
-- 500 to 1,600 studs from the camera (docs/DESIGN.md), so a weak phone showed no rival beyond that, and the pilot of a giant
-- looked at bare ground, because the camera hangs 760 studs behind it. Roblox measures to the box around a mesh. So a few boxes
-- with a mesh of their own stand in the biggest pieces of a mech: a cube with a speck in two far corners (models/fx/far_box.py).
-- The camera is always inside the box around that mesh, so it is always drawn.
local FarShape = {}

-- The cube of the mesh is this wide, and its specks are this far from its middle along each side, in studs.
FarShape.CUBE, FarShape.SPECK = 1, 1020
-- The boxes are there once some of the mech is this far from the camera, in studs. That is before Roblox stops drawing it. They go
-- once all of it is this much closer.
local FROM, BACK = 450, 60
-- So many boxes at most for one mech. A phone may have to draw 16 mechs.
local MOST = 20
-- A box ends this far under the sides of a block, in studs, so nobody sees it where the block itself is drawn. The model of a
-- part isn't a full box, so there it is this share of its size.
local UNDER, SHARE = 1, 0.5
-- The mesh stretches with its box, so in a thinner one the specks wouldn't be far enough away.
local THINNEST = 4

export type Piece = { size: Vector3, isMesh: boolean }

-- Whether a mech needs its boxes. `size` is the mech's longest side, and `now` is whether it has them.
function FarShape.isFar(distance: number, size: number, now: boolean): boolean
	return distance + size / 2 > (if now then FROM - BACK else FROM)
end

-- How big the box in a piece is.
function FarShape.inside(piece: Piece): Vector3
	return if piece.isMesh then piece.size * SHARE else piece.size - Vector3.one * 2 * UNDER
end

-- Which pieces get a box, as places in the list: the biggest ones.
function FarShape.pick(pieces: { Piece }): { number }
	local order: { number }, volumes: { number } = {}, {}
	for index, piece in pieces do
		local size = FarShape.inside(piece)
		volumes[index] = size.X * size.Y * size.Z
		if math.min(size.X, size.Y, size.Z) >= THINNEST then
			table.insert(order, index)
		end
	end
	table.sort(order, function(a: number, b: number): boolean
		return volumes[a] > volumes[b]
	end)
	return table.move(order, 1, math.min(MOST, #order), 1, {})
end

return FarShape
