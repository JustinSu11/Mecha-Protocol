--!nocheck
-- Swaps every plain block and cylinder in the arena's modules for a modeled piece of the same size.
--
-- Run it in Studio after pieces.luau has uploaded the pieces: `require(...)(roots)`, where `roots` are the folders
-- to swap, such as ServerStorage.ScrapyardKit.Modules and the modules already standing in the arena. Each new
-- MeshPart keeps the old part's name, color, material, collision, attributes, tags and children, and stands where it
-- stood, with the attribute `YardPiece` naming its piece (not `Piece`, which MapPieces reads). Glowing parts,
-- invisible markers and the bank wedges (which turn into terrain) stay as they are. An optional `skip(part)` keeps
-- the parts it returns true for (hangar.luau uses it).

local AssetService = game:GetService("AssetService")
local CollectionService = game:GetService("CollectionService")

-- Groups of loose scrap. Their parts get the battered pieces, and the rest get the clean ones that keep an outline.
local LOOSE = { Shrapnel = true, Slide = true, Windrow = true, Scree = true, Spall = true }
local COPIED = {
	"Name",
	"Color",
	"Material",
	"MaterialVariant",
	"Reflectance",
	"Transparency",
	"Anchored",
	"CanCollide",
	"CanQuery",
	"CanTouch",
	"CastShadow",
	"Locked",
	"Massless",
	"CollisionGroup",
}

local function template(folder, cache, name)
	if cache[name] then
		return cache[name]
	end
	local id = folder:GetAttribute(name)
	assert(id, `{name} has no uploaded mesh`)
	local part
	for attempt = 1, 5 do
		local ok, result = pcall(function()
			return AssetService:CreateMeshPartAsync(Content.fromAssetId(id), {
				CollisionFidelity = Enum.CollisionFidelity.Box,
				RenderFidelity = Enum.RenderFidelity.Automatic,
			})
		end)
		if ok then
			part = result
			break
		end
		task.wait(attempt * 2)
	end
	assert(part, `{name} could not be loaded`)
	cache[name] = part
	return part
end

local function loose(part, root)
	local node = part.Parent
	while node and node ~= root do
		for word in LOOSE do
			if string.find(node.Name, word) then
				return true
			end
		end
		node = node.Parent
	end
	return string.find(part.Name, "Scree") ~= nil or string.find(part.Name, "Spall") ~= nil
end

local function pick(part, a, b)
	local p = part.Position
	return if math.floor(p.X * 7 + p.Y * 3 + p.Z * 5) % 2 == 0 then a else b
end

-- Which piece a part becomes, and how the piece's own axes lie in the part.
local function plan(part, rough)
	local size = part.Size
	if part.Shape == Enum.PartType.Cylinder then
		local length, across = size.X, math.max(size.Y, size.Z)
		local name = if string.find(string.lower(part.Name), "tire")
			then "Tire"
			elseif length / across < 0.6 then "Disc"
			elseif length / across <= 1.3 then (if rough then "Barrel" else "Drum")
			else (if rough then "Pipe" else "Rod")
		local spin = if rough
			then CFrame.Angles((part.Position.X * 13 + part.Position.Z * 7) % (2 * math.pi), 0, 0)
			else CFrame.identity
		return name, part.CFrame * spin, Vector3.new(length, across, across)
	end
	-- A block: its longest axis becomes the piece's X, and its shortest the piece's Y (Z for the girder).
	local cf = part.CFrame
	local axes = {
		{ size.X, cf.XVector },
		{ size.Y, cf.YVector },
		{ size.Z, cf.ZVector },
	}
	table.sort(axes, function(a, b)
		return a[1] > b[1]
	end)
	local long, mid, short = axes[1], axes[2], axes[3]
	local name
	if short[1] / mid[1] < 0.3 then
		name = if rough then pick(part, "SheetA", "SheetB") else "Armor"
	elseif mid[1] / long[1] < 0.45 then
		name = if rough then "Girder" else "Beam"
	elseif short[1] / long[1] < 0.6 then
		name = "Slab"
	else
		name = if rough then "Lump" else "Chunk"
	end
	local x, y, z = long, short, mid
	if name == "Girder" then
		y, z = mid, short
	end
	local zv = z[2]
	if x[2]:Cross(y[2]):Dot(zv) < 0 then
		zv = -zv
	end
	return name, CFrame.fromMatrix(cf.Position, x[2], y[2], zv), Vector3.new(x[1], y[1], z[1])
end

return function(roots, skip)
	local folder = game:GetService("ServerStorage").ModulePieces
	local cache = {}
	local count, kinds = 0, {}
	for _, root in roots do
		local parts = {}
		for _, d in root:GetDescendants() do
			if
				d.ClassName == "Part"
				and (d.Shape == Enum.PartType.Block or d.Shape == Enum.PartType.Cylinder)
				and d.Material ~= Enum.Material.Neon
				and d.Transparency < 1
				and d.Name ~= "Pivot"
				and not (skip and skip(d))
			then
				table.insert(parts, d)
			end
		end
		for i, old in parts do
			local name, cf, size = plan(old, loose(old, root))
			local new = template(folder, cache, name):Clone()
			for _, key in COPIED do
				new[key] = old[key]
			end
			new.Size = size
			new.CFrame = cf
			for key, value in old:GetAttributes() do
				new:SetAttribute(key, value)
			end
			new:SetAttribute("YardPiece", name)
			for _, tag in CollectionService:GetTags(old) do
				CollectionService:AddTag(new, tag)
			end
			for _, child in old:GetChildren() do
				child.Parent = new
			end
			new.Parent = old.Parent
			old:Destroy()
			kinds[name] = (kinds[name] or 0) + 1
			count += 1
			if i % 500 == 0 then
				task.wait()
			end
		end
	end
	local report = { `{count} parts swapped` }
	for name, n in kinds do
		table.insert(report, `{name} {n}`)
	end
	return table.concat(report, ", ")
end
