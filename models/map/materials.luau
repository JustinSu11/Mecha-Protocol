--!nocheck
-- Gives the hangar its own materials (hangar_textures.py) in place of Roblox's, whose patterns repeat every few studs
-- and read as noise or stone on surfaces for a 100-stud mech.
--
-- Run it in the Studio command bar or a plugin, because scripts can't set the maps of a material. `ids` holds the
-- uploaded pictures: { deck = { color = 1, normal = 2, rough = 3, metal = 4 }, wall = ..., steel = ... }.
-- `require(materials).apply(ids, workspace.SoloYard.HangarRing.Docks.Dock01)`. Try one dock and look at it before
-- running it on the whole ring. `undo(root)` puts everything back.

local MaterialService = game:GetService("MaterialService")

local KINDS = {
	deck = { name = "HangarDeck", base = Enum.Material.Concrete, studs = 64 },
	wall = { name = "HangarWall", base = Enum.Material.Metal, studs = 96 },
	steel = { name = "HangarSteel", base = Enum.Material.Metal, studs = 48 },
	-- The same pictures, finer: on a barrel or a railing the big scratches look like cracks.
	small = { name = "HangarSteelSmall", base = Enum.Material.Metal, studs = 16, ids = "steel" },
}
-- These glow, shine or are seen through, so they stay.
local KEEP = {
	[Enum.Material.Neon] = true,
	[Enum.Material.Glass] = true,
	[Enum.Material.ForceField] = true,
}
-- A side longer than WIDE shows whole panels, a floor lies lower than FLOOR, and a piece with no side longer than SMALL
-- is one that only a pilot sees up close. In studs.
local WIDE, FLOOR, SMALL = 40, 8, 16

-- How far a part reaches along the axes of the world. Swapped pieces have turned axes, so Size alone can't tell a wall
-- from a floor. Docks stand at an angle on the ring, so only the height is exact, and that is all it decides.
local function height(part)
	local c, s = part.CFrame, part.Size
	return math.abs(c.RightVector.Y) * s.X + math.abs(c.UpVector.Y) * s.Y + math.abs(c.LookVector.Y) * s.Z
end

-- One mesh of a dock can hold a whole frame, so its size says nothing about its beams. Such a part names its kind in the
-- attribute "Surface". "own" keeps the look it came with.
local function kindOf(part)
	local named = part:GetAttribute("Surface")
	if named then
		return named
	end
	local sides = { part.Size.X, part.Size.Y, part.Size.Z }
	table.sort(sides)
	if sides[2] < WIDE then
		return if sides[3] <= SMALL then "small" else "steel"
	end
	local tall = height(part)
	return if tall < WIDE and part.Position.Y + tall / 2 < FLOOR then "deck" else "wall"
end

-- The root counts too, so a single wall can be done on its own.
local function withSelf(root)
	local all = root:GetDescendants()
	table.insert(all, root)
	return all
end

local function variant(kind, ids)
	local v = MaterialService:FindFirstChild(kind.name) or Instance.new("MaterialVariant")
	v.Name = kind.name
	v.BaseMaterial = kind.base
	v.StudsPerTile = kind.studs
	v.MaterialPattern = Enum.MaterialPattern.Regular
	-- Never Overlay: it was a Studio beta in 2026, and where it is ignored, see-through places of a picture turn black.
	v.AlphaMode = Enum.AlphaMode.Opaque
	v.ColorMap = `rbxassetid://{ids.color}`
	v.NormalMap = `rbxassetid://{ids.normal}`
	v.RoughnessMap = `rbxassetid://{ids.rough}`
	v.MetalnessMap = `rbxassetid://{ids.metal}`
	v.Parent = MaterialService
end

local function apply(ids, root)
	for name, set in ids do
		assert(set.color ~= 0, `Upload {name}_color of hangar_textures.py first`)
	end
	for key, kind in KINDS do
		variant(kind, ids[kind.ids or key])
	end
	local count = { deck = 0, wall = 0, steel = 0, small = 0 }
	for i, part in withSelf(root) do
		if
			part:IsA("BasePart")
			and not KEEP[part.Material]
			and part.Transparency < 1
			and not part:GetAttribute("MaterialBefore")
			and part:GetAttribute("Surface") ~= "own"
		then
			local key = kindOf(part)
			part:SetAttribute("MaterialBefore", part.Material.Name)
			part:SetAttribute("VariantBefore", part.MaterialVariant)
			if not part.CustomPhysicalProperties then
				-- The new material must not change the grip of a floor.
				part:SetAttribute("OwnPhysics", true)
				part.CustomPhysicalProperties = part.CurrentPhysicalProperties
			end
			part.Material = KINDS[key].base
			part.MaterialVariant = KINDS[key].name
			count[key] += 1
		end
		if i % 2000 == 0 then
			task.wait()
		end
	end
	return `{count.deck} deck, {count.wall} wall, {count.steel} steel, {count.small} small`
end

local function undo(root)
	for _, part in withSelf(root) do
		local before = part:GetAttribute("MaterialBefore")
		if before then
			part.Material = Enum.Material[before]
			part.MaterialVariant = part:GetAttribute("VariantBefore")
			if part:GetAttribute("OwnPhysics") then
				part.CustomPhysicalProperties = nil
			end
			for _, name in { "MaterialBefore", "VariantBefore", "OwnPhysics" } do
				part:SetAttribute(name, nil)
			end
		end
	end
end

return { apply = apply, undo = undo, kindOf = kindOf }
