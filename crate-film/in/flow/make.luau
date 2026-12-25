--!nocheck
-- Test only: everything the film needs, made in memory from the folder "Data" next to this. Nothing gets uploaded.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Data = script.Parent:WaitForChild("Data")
local SIDE = 1024
local kit

local function text(name)
	local all, folder = {}, Data[name]
	for index = 1, #folder:GetChildren() do all[index] = folder[tostring(index)].Value end
	return table.concat(all)
end
local function unpacked(name)
	return EncodingService:DecompressBuffer(EncodingService:Base64Decode(buffer.fromstring(text(name))), Enum.CompressionAlgorithm.Zstd)
end
local function json(name) return HttpService:JSONDecode(text(name)) end
local function picture(name)
	if not Data:FindFirstChild(name) then return nil end
	local image = assert(AssetService:CreateEditableImage({ Size = Vector2.new(SIDE, SIDE) }), "no memory for " .. name)
	image:WritePixelsBuffer(Vector2.zero, Vector2.new(SIDE, SIDE), unpacked(name))
	task.wait()
	return Content.fromObject(image)
end
local function mesh(blob, item)
	local editable = AssetService:CreateEditableMesh()
	local points, normals, uvs = {}, {}, {}
	for index = 1, item.corners do
		local at = item.at + (index - 1) * 28
		local function float(k) return buffer.readf32(blob, at + k) end
		local function short(k) return buffer.readi16(blob, at + k) end
		points[index] = editable:AddVertex(Vector3.new(float(0), float(4), float(8)))
		normals[index] = editable:AddNormal(Vector3.new(short(12), short(14), short(16)).Unit)
		uvs[index] = editable:AddUV(Vector2.new(float(20), float(24)))
	end
	local start = item.at + item.corners * 28
	for index = 0, item.triangles - 1 do
		local function corner(k) return buffer.readu16(blob, start + index * 6 + k * 2) + 1 end
		local a, b, c = corner(0), corner(1), corner(2)
		local face = editable:AddTriangle(points[a], points[b], points[c])
		editable:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
		editable:SetFaceUVs(face, { uvs[a], uvs[b], uvs[c] })
	end
	local result, fixed = AssetService:CreateDataModelContentAsync(Content.fromObject(editable))
	assert(result == Enum.CreateContentResult.Success, `{item.name}: {result}`)
	local part = AssetService:CreateMeshPartAsync(fixed, { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise })
	editable:Destroy()
	return part
end
local function surface(name)
	local maps = { ColorMap = picture(name .. "_color"), NormalMap = picture(name .. "_normal"), RoughnessMap = picture(name .. "_rough"), MetalnessMap = picture(name .. "_metal") }
	local glow = picture(name .. "_glow")
	local made = AssetService:CreateSurfaceAppearanceAsync(maps)
	if name == "steel" then made.AlphaMode = Enum.AlphaMode.Overlay end
	if glow then
		local ok, why = pcall(function() made.EmissiveMaskContent = glow; made.EmissiveStrength = if name == "void" then 2 else 1.5 end)
		if not ok then print("no glow on", name, why) end
	end
	return made
end

-- frame: where the crate lands, z toward the gate. ground: the look of the yard's floor, or nil. plain: only what metal reflects,
-- no other pictures
return function(frame, ground, gui, plain)
	if not kit then
		local began = os.clock()
		local blob, meshes, looks = unpacked("meshes"), {}, {}
		local count = 0
		for _, item in json("list") do
			meshes[item.name] = mesh(blob, item)
			count += 1
			if count % 4 == 0 then task.wait() end
		end
		for _, name in { "case", "steel", "side", "void" } do looks[name] = surface(name) end
		looks.ground = ground or looks.side
		kit = { pieces = json("Pieces"), plates = json("Plates"), heads = json("Heads"), tracks = unpacked("Tracks") }
		kit.said = `{count} meshes and 4 looks made in memory in {math.round(os.clock() - began)} s`
		kit.mesh = function(name) return assert(meshes[name], name):Clone() end
		kit.surface = function(name) return assert(looks[name], name):Clone() end
	end
	kit.picture = function(name)
		if plain and not (name:find("^gold%-") or name:find("^gun%-")) then return "" end
		return `rbxasset://crate-film/{name}.png`
	end
	local Skies = require(ReplicatedStorage.Shared.Skies)
	local clear = Skies.list.Clear
	kit.day = { grade = clear.grade, ambient = clear.ambient, outdoors = clear.outdoors, sun = clear.sun, specular = Skies.SPECULAR, diffuse = Skies.DIFFUSE, exposure = Skies.EXPOSURE }
	kit.frame, kit.gui = frame, gui
	kit.groundColor = Color3.fromHex("827D74")
	kit.color = Color3.fromHex("FF3B3B")
	kit.label = { grade = "Calamity", type = "Weapon · Railgun", name = "Null Lance" }
	return kit
end
