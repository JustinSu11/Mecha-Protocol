--!strict
-- The wedges and blocks that stand in for each shaped piece until it has a model. No Roblox objects, so Lune can test the shape.
local Parts = require("./Parts")

local ShapePieces = {}

-- `size` and `at` are shares of the cube, measured from its middle. `yaw` is how far the piece is turned about the
-- cube's up line, in degrees.
export type Piece = { kind: "Wedge" | "Corner" | "Block", size: { number }, at: { number }, yaw: number }

-- An unturned WedgePart rises toward its back, +Z. An unturned CornerWedgePart has its tall edge at front right, +X and
-- -Z, as Danny's agent measured in Studio (HANDOFF D128). This turns that edge to the back right.
local CORNER_YAW = -90

local function bar(size: { number }, at: { number }): Piece
	return { kind = "Block", size = size, at = at, yaw = 0 }
end

local pieces: { [Parts.Shape]: { Piece } } = {
	Slope = { { kind = "Wedge", size = { 1, 1, 1 }, at = { 0, 0, 0 }, yaw = 0 } },
	-- One wedge rises toward the back and one toward the right.
	InnerCorner = {
		{ kind = "Wedge", size = { 1, 1, 1 }, at = { 0, 0, 0 }, yaw = 0 },
		{ kind = "Wedge", size = { 1, 1, 1 }, at = { 0, 0, 0 }, yaw = 90 },
	},
	Corner = { { kind = "Corner", size = { 1, 1, 1 }, at = { 0, 0, 0 }, yaw = CORNER_YAW } },
	-- Four corners, each on a quarter of the base with its tall edge in the middle.
	Pyramid = {
		{ kind = "Corner", size = { 0.5, 1, 0.5 }, at = { -0.25, 0, -0.25 }, yaw = CORNER_YAW },
		{ kind = "Corner", size = { 0.5, 1, 0.5 }, at = { -0.25, 0, 0.25 }, yaw = CORNER_YAW + 90 },
		{ kind = "Corner", size = { 0.5, 1, 0.5 }, at = { 0.25, 0, 0.25 }, yaw = CORNER_YAW + 180 },
		{ kind = "Corner", size = { 0.5, 1, 0.5 }, at = { 0.25, 0, -0.25 }, yaw = CORNER_YAW - 90 },
	},
	-- A bar with a collar at each end, where it holds.
	Rod = {
		bar({ 0.6, 1, 0.6 }, { 0, 0, 0 }),
		bar({ 1, 0.06, 1 }, { 0, -0.47, 0 }),
		bar({ 1, 0.06, 1 }, { 0, 0.47, 0 }),
	},
	Elbow = {
		bar({ 0.24, 0.62, 0.24 }, { 0, -0.19, 0 }),
		bar({ 0.24, 0.24, 0.38 }, { 0, 0, 0.31 }),
		bar({ 0.4, 0.12, 0.4 }, { 0, -0.44, 0 }),
		bar({ 0.4, 0.4, 0.12 }, { 0, 0, 0.44 }),
	},
	Hub = {
		bar({ 0.4, 0.4, 0.4 }, { 0, 0, 0 }),
		bar({ 1, 0.24, 0.24 }, { 0, 0, 0 }),
		bar({ 0.24, 1, 0.24 }, { 0, 0, 0 }),
		bar({ 0.24, 0.24, 1 }, { 0, 0, 0 }),
	},
}

-- Nothing for a curved shape, which wedges can't show. Until its model is there, it looks like a plain cube.
function ShapePieces.of(shape: Parts.Shape): { Piece }?
	return pieces[shape]
end

return ShapePieces
