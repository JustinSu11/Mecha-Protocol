--!strict
-- The wedges that stand in for each shaped cube until it has a model. No Roblox objects, so Lune can test the shape.
local Parts = require("./Parts")

local ShapePieces = {}

-- `size` and `at` are shares of the cube, measured from its middle. `yaw` is how far the piece is turned about the
-- cube's up line, in degrees.
export type Piece = { corner: boolean, size: { number }, at: { number }, yaw: number }

-- An unturned WedgePart rises toward its back, +Z. An unturned CornerWedgePart has its tall edge at front right, +X and
-- -Z, as Danny's agent measured in Studio (HANDOFF D128). This turns that edge to the back right.
local CORNER_YAW = -90

local pieces: { [Parts.Shape]: { Piece } } = {
	Slope = { { corner = false, size = { 1, 1, 1 }, at = { 0, 0, 0 }, yaw = 0 } },
	-- One wedge rises toward the back and one toward the right.
	InnerCorner = {
		{ corner = false, size = { 1, 1, 1 }, at = { 0, 0, 0 }, yaw = 0 },
		{ corner = false, size = { 1, 1, 1 }, at = { 0, 0, 0 }, yaw = 90 },
	},
	Corner = { { corner = true, size = { 1, 1, 1 }, at = { 0, 0, 0 }, yaw = CORNER_YAW } },
	-- Four corners, each on a quarter of the base with its tall edge in the middle.
	Pyramid = {
		{ corner = true, size = { 0.5, 1, 0.5 }, at = { -0.25, 0, -0.25 }, yaw = CORNER_YAW },
		{ corner = true, size = { 0.5, 1, 0.5 }, at = { -0.25, 0, 0.25 }, yaw = CORNER_YAW + 90 },
		{ corner = true, size = { 0.5, 1, 0.5 }, at = { 0.25, 0, 0.25 }, yaw = CORNER_YAW + 180 },
		{ corner = true, size = { 0.5, 1, 0.5 }, at = { 0.25, 0, -0.25 }, yaw = CORNER_YAW - 90 },
	},
}

function ShapePieces.of(shape: Parts.Shape): { Piece }
	return pieces[shape]
end

return ShapePieces
