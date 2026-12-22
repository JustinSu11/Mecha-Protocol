--!strict
local ShapePieces = require("../src/shared/ShapePieces")

-- How high a piece is above the cube's bottom at a point, both as shares of the cube, or 0 beside the piece. Roblox's
-- own pieces, as measured in Studio: a wedge rises toward +Z, and a corner wedge has its tall edge at +X and -Z.
local function heightOf(piece: ShapePieces.Piece, x: number, z: number): number
	local dx, dz = x - piece.at[1], z - piece.at[3]
	local cos, sin = math.cos(math.rad(piece.yaw)), math.sin(math.rad(piece.yaw))
	-- Back from the turned piece to an unturned one, then from 0 to 1 across it.
	local ownX = (dx * cos - dz * sin) / piece.size[1] + 0.5
	local ownZ = (dx * sin + dz * cos) / piece.size[3] + 0.5
	if ownX < 0 or ownX > 1 or ownZ < 0 or ownZ > 1 then
		return 0
	end
	return piece.size[2] * (if piece.kind == "Corner" then math.min(ownX, 1 - ownZ) else ownZ)
end

-- What each shape should be, by the design doc: a slope rises from front (-Z) to back, an inner corner also to its
-- right (+X), a corner only where its back and right meet, and a pyramid from every side to its middle.
local wanted: { [string]: (number, number) -> number } = {
	Slope = function(_, z)
		return z + 0.5
	end,
	InnerCorner = function(x, z)
		return math.max(x, z) + 0.5
	end,
	Corner = function(x, z)
		return math.min(x, z) + 0.5
	end,
	Pyramid = function(x, z)
		return 1 - 2 * math.max(math.abs(x), math.abs(z))
	end,
}
local shapes: { "Slope" | "Corner" | "InnerCorner" | "Pyramid" } = { "Slope", "Corner", "InnerCorner", "Pyramid" }
for _, shape in shapes do
	for x = -0.45, 0.46, 0.1 do
		for z = -0.45, 0.46, 0.1 do
			local height = 0
			for _, piece in assert(ShapePieces.of(shape)) do
				height = math.max(height, heightOf(piece, x, z))
			end
			local should = wanted[shape](x, z)
			assert(math.abs(height - should) < 1e-6, `{shape} is {height} high at {x}, {z}, not {should}`)
		end
	end
end
print("ok: the stand-in for each shaped cube rises where the design doc says")
