--!strict
-- MEASUREMENT BRANCH ONLY, never merged. Lays one picture of 60 studs over all body blocks of a mech, so a shape runs on
-- from block to block. Workspace attribute TextureTest: "" (off), "all" (all six sides) or "visible" (without the
-- sides that lie against another cube). TextureName picks a picture, or "mixed" for another one on each mech.
local TextureSkin = {}

TextureSkin.TILE = 60
-- Fill in after the upload. `glow` is only there for ember and conduit.
TextureSkin.IDS = {
	grid = { paint = "" },
	splinter = { paint = "" },
	digital = { paint = "" },
	worn = { paint = "" },
	rust = { paint = "" },
	plated = { paint = "" },
	conduit = { paint = "", glow = "" },
	folded = { paint = "" },
	ember = { paint = "", glow = "" },
} :: { [string]: { paint: string, glow: string? } }
TextureSkin.NAMES = { "splinter", "digital", "worn", "rust", "plated", "conduit", "folded", "ember" }

-- What the calibration may change. For each side, seen from outside with the block upright: which way the picture's
-- right and down point. The guess for Top and Bottom is the least sure one.
TextureSkin.SIDES = {
	Front = { right = Vector3.new(-1, 0, 0), down = Vector3.new(0, -1, 0) },
	Back = { right = Vector3.new(1, 0, 0), down = Vector3.new(0, -1, 0) },
	Right = { right = Vector3.new(0, 0, -1), down = Vector3.new(0, -1, 0) },
	Left = { right = Vector3.new(0, 0, 1), down = Vector3.new(0, -1, 0) },
	Top = { right = Vector3.new(1, 0, 0), down = Vector3.new(0, 0, 1) },
	Bottom = { right = Vector3.new(1, 0, 0), down = Vector3.new(0, 0, -1) },
}
-- 1 if a bigger OffsetStuds shows a later part of the picture, -1 if it moves the picture along.
TextureSkin.OFFSET_SIGN = 1
TextureSkin.TURN_SIGN = 1
-- Where the picture starts on a mesh: 0 in the corner of its side, 0.5 in the middle.
TextureSkin.MESH_START = 0

local function sideOf(out: Vector3): string
	for name in TextureSkin.SIDES do
		if Vector3.FromNormalId((Enum.NormalId :: any)[name]):Dot(out) > 0.9 then
			return name
		end
	end
	error("No side faces that way")
end

-- `at` is where the block is in its mech. `hidden` tells whether nobody can see a side, from the way it faces.
function TextureSkin.cover(block: BasePart, at: CFrame, name: string, hidden: ((Vector3) -> boolean)?)
	local ids = TextureSkin.IDS[name]
	local start = if block:IsA("MeshPart") then TextureSkin.MESH_START else 0
	for side, own in TextureSkin.SIDES do
		local normal = Vector3.FromNormalId((Enum.NormalId :: any)[side])
		local out = at:VectorToWorldSpace(normal)
		if hidden and hidden(out) then
			continue
		end
		-- The picture lies on the mech as if every block stood upright, however this one is turned.
		local want = TextureSkin.SIDES[sideOf(out)]
		local right, down = at:VectorToWorldSpace(own.right), at:VectorToWorldSpace(own.down)
		local wide, high = math.abs(own.right:Dot(block.Size)), math.abs(own.down:Dot(block.Size))
		local corner = at.Position - right * wide * (0.5 - start) - down * high * (0.5 - start)
		local turn = math.round(math.deg(math.atan2(right:Dot(want.down), right:Dot(want.right))) / 90) * 90
		local texture = Instance.new("Texture")
		texture.Name = "Surface"
		texture.Face = (Enum.NormalId :: any)[side]
		texture.StudsPerTileU, texture.StudsPerTileV = TextureSkin.TILE, TextureSkin.TILE
		texture.OffsetStudsU = TextureSkin.OFFSET_SIGN * corner:Dot(want.right) % TextureSkin.TILE
		texture.OffsetStudsV = TextureSkin.OFFSET_SIGN * corner:Dot(want.down) % TextureSkin.TILE
		texture.Rotation = TextureSkin.TURN_SIGN * turn
		texture.ColorMapContent = Content.fromUri(ids.paint)
		if ids.glow then
			texture.EmissiveMaskContent = Content.fromUri(ids.glow)
			texture.EmissiveStrength = 3
		end
		texture.Parent = block
	end
end

-- For parts with a model of their own, such as legs and guns. Only the two main colors get the picture: the accent, the
-- bare metal and the glow stay. How it gets there: "texture" lays the see-through picture on every side of a mesh,
-- "material" gives the mesh a MaterialVariant named `Test_<name>` with the picture in its own colors.
function TextureSkin.coverModel(block: BasePart, name: string, how: string)
	local ids, skin = TextureSkin.IDS[name], block:FindFirstChild("Skin")
	for _, channel in { "Primary", "Secondary" } do
		local folder = skin and skin:FindFirstChild(channel)
		for _, item in if folder then folder:GetDescendants() else {} do
			if not item:IsA("MeshPart") then
				continue
			elseif how == "material" then
				item.Color = Color3.new(1, 1, 1)
				item.Material = Enum.Material.Metal
				item.MaterialVariant = `Test_{name}`
				continue
			end
			for side in TextureSkin.SIDES do
				local texture = Instance.new("Texture")
				texture.Name = "Surface"
				texture.Face = (Enum.NormalId :: any)[side]
				texture.StudsPerTileU, texture.StudsPerTileV = TextureSkin.TILE, TextureSkin.TILE
				texture.ColorMapContent = Content.fromUri(ids.paint)
				if ids.glow then
					texture.EmissiveMaskContent = Content.fromUri(ids.glow)
					texture.EmissiveStrength = 3
				end
				texture.Parent = item
			end
		end
	end
end

return TextureSkin
