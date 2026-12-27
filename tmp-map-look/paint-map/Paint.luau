-- Test only. The hand-painted look on a whole map that stands there, from memory, so nothing gets uploaded. pack.py makes the data.
-- workspace:SetAttribute("MapPaint", "on") gives each rock its own painted picture and the ground its painted tiles, "off" takes them away.
local AssetService, EncodingService = game:GetService("AssetService"), game:GetService("EncodingService")
local MaterialService = game:GetService("MaterialService")
local HERE, SHARED = script.Parent, 125952188173765
-- White all over (FxImages.Glow), so nothing shines.
local WHITE = "rbxassetid://79931591872664"
local made: { [string]: { { part: MeshPart, middle: Vector3 } } }, tiles, undo = {}, {}, {}

local function data(name): buffer
	local all = {}
	for index = 1, #HERE[name]:GetChildren() do
		all[index] = HERE[name][tostring(index)].Value
	end
	local packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(all)))
	return EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
end

local function picture(name, size): any
	local image = AssetService:CreateEditableImage({ Size = Vector2.new(size, size) })
	image:WritePixelsBuffer(Vector2.zero, Vector2.new(size, size), data(`image_{name}`))
	return Content.fromObject(image)
end

-- A mesh part with its middle at the middle of its corners.
local function shaped(name, size, share): (MeshPart, Vector3)
	local from = data(`mesh_{name}`)
	local corners, faces = buffer.readu32(from, 0), buffer.readu32(from, 4)
	local mesh = AssetService:CreateEditableMesh()
	local places, normals, spots = table.create(corners), table.create(corners), table.create(corners)
	-- Studio draws the mesh around its own zero, so the corners have to lie around the middle of the piece.
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for index = 0, corners - 1 do
		local at = 8 + index * 32
		local place = Vector3.new(buffer.readf32(from, at), buffer.readf32(from, at + 4), buffer.readf32(from, at + 8))
		low, high = low:Min(place), high:Max(place)
	end
	local middle = (low + high) / 2
	for index = 1, corners do
		local at = 8 + (index - 1) * 32
		local function read(skip)
			return buffer.readf32(from, at + skip * 4)
		end
		places[index] = mesh:AddVertex(Vector3.new(read(0), read(1), read(2)) - middle)
		normals[index] = mesh:AddNormal(Vector3.new(read(3), read(4), read(5)))
		spots[index] = mesh:AddUV(Vector2.new(read(6), read(7)))
	end
	for index = 1, faces do
		local at = 8 + corners * 32 + (index - 1) * 6
		local a = buffer.readu16(from, at) + 1
		local b = buffer.readu16(from, at + 2) + 1
		local c = buffer.readu16(from, at + 4) + 1
		if a ~= b and b ~= c and a ~= c then
			local face = mesh:AddTriangle(places[a], places[b], places[c])
			mesh:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
			mesh:SetFaceUVs(face, { spots[a], spots[b], spots[c] })
		end
	end
	local part = AssetService:CreateMeshPartAsync(Content.fromObject(mesh), {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	part.Name = "Painted"
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.Material, part.Color = Enum.Material.Plastic, Color3.new(1, 1, 1)
	local skin = Instance.new("SurfaceAppearance")
	tiles[share or name] = tiles[share or name] or picture(share or name, size)
	skin.ColorMapContent = tiles[share or name]
	skin.RoughnessMap = WHITE
	skin.Parent = part
	return part, middle
end

local function set(thing, values)
	local before = {}
	for key, value in values do
		before[key] = thing[key]
		thing[key] = value
	end
	table.insert(undo, function()
		for key, value in before do
			thing[key] = value
		end
	end)
end

local function rocks(plan, folder): number
	local count, waited, kinds = 0, os.clock(), {}
	for name, look in plan.models do
		kinds[look.mesh] = name
	end
	-- By the name of the mesh, because a rock or a stack of cars can also be a piece of something larger.
	for _, like in folder:GetDescendants() do
		local name = if like:IsA("MeshPart") then kinds[like.Name] else nil
		if not name then
			continue
		end
		local model, look = like.Parent, plan.models[name]
		if not made[name] then
			made[name] = {}
			for _, page in look.pages do
				local part, middle = shaped(page[1], page[2], page[3])
				table.insert(made[name], { part = part, middle = middle })
			end
		end
		-- How large this one stands there, from the mesh that it had before.
		local scale = like.Size / look.size
		local home = like.CFrame * CFrame.new(look.middle * -scale)
		for _, part in model:GetChildren() do
			if part:IsA("MeshPart") and look.names[part.Name] and part.Transparency < 1 then
				set(part, { Transparency = 1, CastShadow = false })
			end
		end
		for _, piece in made[name] do
			local part = piece.part:Clone()
			part.Size *= scale
			part.CFrame = home * CFrame.new(piece.middle * scale)
			part.Parent = model
			table.insert(undo, function()
				part:Destroy()
			end)
			count += 1
		end
		if os.clock() - waited > 0.5 then
			task.wait()
			waited = os.clock()
		end
	end
	return count
end

local function ground(plan): number
	local terrain, count = workspace.Terrain, 0
	for name, look in plan.ground do
		local material = (Enum.Material :: any)[name]
		local before = terrain:GetMaterialColor(material)
		terrain:SetMaterialColor(material, Color3.fromHex(look.color))
		table.insert(undo, function()
			terrain:SetMaterialColor(material, before)
		end)
		for _, kind in { `YardTerrain{name}`, `ArenaNear{name}` } do
			local variant = MaterialService:FindFirstChild(kind)
			if variant and look.tile then
				tiles[look.tile] = tiles[look.tile] or picture(look.tile, 1024)
				-- The brush lies on flat ground, so there is no picture of bumps.
				local studs, color, normal = variant.StudsPerTile, variant.ColorMap, variant.NormalMap
				variant.ColorMapContent, variant.NormalMap = tiles[look.tile], ""
				variant.StudsPerTile = look.studs * (if kind:find("Near") then 0.5 else 1)
				table.insert(undo, function()
					variant.ColorMap, variant.NormalMap, variant.StudsPerTile = color, normal, studs
				end)
				count += 1
			end
		end
	end
	return count
end

-- Stones, banks and rubble that keep their mesh: only their color changes with the ground.
local function colors(plan, folder): number
	local count = 0
	for _, part in folder:GetDescendants() do
		if not part:IsA("BasePart") or part.Name == "Painted" or part.Transparency == 1 then
			continue
		end
		local code = plan.colors["#" .. part.Color:ToHex()]
		if string.find(part.Name, "^Rubble") then
			code = plan.rubble
		end
		if code then
			set(part, { Color = Color3.fromHex(code) })
			count += 1
		end
	end
	return count
end

workspace:GetAttributeChangedSignal("MapPaint"):Connect(function()
	local word = workspace:GetAttribute("MapPaint")
	if not word or game.PlaceId == SHARED or not workspace:GetAttribute("ArenaTrial") then
		return
	end
	workspace:SetAttribute("MapPaint", nil)
	local started = os.clock()
	local ok, text = pcall(function(): string
		assert(word == "on" or word == "off", "the words are on and off")
		for index = #undo, 1, -1 do
			undo[index]()
		end
		table.clear(undo)
		if word == "off" then
			return "off"
		end
		local plan = require(HERE.Plan)
		local folder = workspace.SoloYard.Arena:FindFirstChild("Landmarks")
			or workspace.SoloYard.Arena:FindFirstChild("Landmarks", true)
		assert(folder, "no map stands there")
		local kinds = ground(plan)
		local tinted, painted = colors(plan, workspace.SoloYard.Arena), rocks(plan, folder)
		assert(painted > 0 and kinds > 0, `{painted} rocks and {kinds} materials: this is another map`)
		return `on: {painted} painted pieces, {kinds} materials, {tinted} parts in new colors`
	end)
	print(`PAINT {if ok then "OK" else "WRONG"} {text}, {math.round(os.clock() - started)} s`)
end)
print("PAINT is there and waits")
