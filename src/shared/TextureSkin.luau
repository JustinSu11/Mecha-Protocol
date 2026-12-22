--!strict
-- Lays the texture a player picked over a part of a mech, see Textures. One picture is 60 studs wide and lies over the
-- whole mech, so its shapes run on from one part to the next. It goes on as Roblox `Texture` objects and not as a
-- material, because the tiles of a material start again at the corner of every block.
local Textures = require("./Textures")

local TextureSkin = {}

-- What PartBlock marks the pieces with that a texture covers: "Color" shows the texture in its own colors, "Dark" the
-- same but darker, and "Paint" lays it over the paint. The accent, the bare metal and the glow of a part have no mark.
TextureSkin.MARK = "Texture"

local TILE = 60
-- How bright the glowing lines of a texture are.
local GLOW = 3

-- For each side of a block, seen from outside with the block upright: which way the right and the bottom of a picture point.
type Side = { right: Vector3, down: Vector3 }
local SIDES: { [Enum.NormalId]: Side } = {
	[Enum.NormalId.Front] = { right = Vector3.new(-1, 0, 0), down = Vector3.new(0, -1, 0) },
	[Enum.NormalId.Back] = { right = Vector3.new(1, 0, 0), down = Vector3.new(0, -1, 0) },
	[Enum.NormalId.Right] = { right = Vector3.new(0, 0, -1), down = Vector3.new(0, -1, 0) },
	[Enum.NormalId.Left] = { right = Vector3.new(0, 0, 1), down = Vector3.new(0, -1, 0) },
	[Enum.NormalId.Top] = { right = Vector3.new(1, 0, 0), down = Vector3.new(0, 0, 1) },
	[Enum.NormalId.Bottom] = { right = Vector3.new(1, 0, 0), down = Vector3.new(0, 0, -1) },
}

-- The side of the mech that something facing `out` belongs to.
local function sideOf(out: Vector3): Side
	local best, most = SIDES[Enum.NormalId.Front], -math.huge
	for normal, side in SIDES do
		local share = Vector3.FromNormalId(normal):Dot(out)
		if share > most then
			best, most = side, share
		end
	end
	return best
end

local function cover(piece: BasePart, at: CFrame, scale: number, picture: string, glow: string?, tint: Color3)
	local tile = TILE * scale
	for normal, own in SIDES do
		local want = sideOf(at:VectorToWorldSpace(Vector3.FromNormalId(normal)))
		local right, down = at:VectorToWorldSpace(own.right), at:VectorToWorldSpace(own.down)
		local wide, high = math.abs(own.right:Dot(piece.Size)), math.abs(own.down:Dot(piece.Size))
		local corner = at.Position - right * wide / 2 - down * high / 2
		local texture = Instance.new("Texture")
		texture.Face = normal
		texture.StudsPerTileU, texture.StudsPerTileV = tile, tile
		-- The picture stays upright on the mech, however the part is turned.
		texture.OffsetStudsU, texture.OffsetStudsV = corner:Dot(want.right) % tile, corner:Dot(want.down) % tile
		texture.Rotation = math.round(math.deg(math.atan2(right:Dot(want.down), right:Dot(want.right))) / 90) * 90
		texture.Color3 = tint
		texture.ColorMapContent = Content.fromUri(picture)
		if glow and glow ~= "" then
			texture.EmissiveMaskContent = Content.fromUri(glow)
			texture.EmissiveStrength = GLOW
		end
		texture.Parent = piece
	end
end

-- Covers the marked pieces of a part. `origin` is where the mech's CPU is, and `scale` how big the mech is shown.
function TextureSkin.lay(block: BasePart, origin: CFrame, pictures: Textures.Texture, scale: number)
	local pieces: { Instance } = block:GetDescendants()
	table.insert(pieces, block)
	for _, piece in pieces do
		local mark = piece:GetAttribute(TextureSkin.MARK)
		if not piece:IsA("BasePart") or not mark then
			continue
		end
		local picture = if mark == "Paint" then pictures.paint else pictures.color
		-- A texture that isn't uploaded yet has no picture.
		if picture ~= "" then
			-- The second color of a part is a bit darker, as on a part without a texture.
			local tint = if mark == "Dark" then Color3.new(0.7, 0.7, 0.7) else Color3.new(1, 1, 1)
			cover(piece, origin:ToObjectSpace(piece.CFrame), scale, picture, pictures.glow, tint)
		end
	end
end

return TextureSkin
