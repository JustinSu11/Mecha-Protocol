--!nocheck
-- For the test copy only. Makes the pictures and meshes of the wrecks in memory, once in a session, and builds the wrecks
-- from them. Nothing gets uploaded.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")
local Box = script.Parent
local SIDE = 1024
-- Pictures in memory have no mipmaps, so far wrecks would flicker into dots. Each one comes with its smaller copies, down
-- to 16 pixels, and Look.sharp picks one for each part by how far off it is. Uploaded pictures do that by themselves.
local LEVELS = 7
local made

local function text(name, from)
	local folder, all = Box[from or "Pack"][name], {}
	for index = 1, #folder:GetChildren() do
		all[index] = folder[tostring(index)].Value
	end
	return table.concat(all)
end

local function unpacked(name, from)
	local packed = EncodingService:Base64Decode(buffer.fromstring(text(name, from)))
	return EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
end

local function pictures(name)
	local all, at, list = unpacked(name), 0, {}
	for level = 1, LEVELS do
		local side = SIDE / 2 ^ (level - 1)
		local own = buffer.create(side * side * 4)
		buffer.copy(own, 0, all, at, side * side * 4)
		at += side * side * 4
		local image =
			assert(AssetService:CreateEditableImage({ Size = Vector2.new(side, side) }), "no memory for " .. name)
		image:WritePixelsBuffer(Vector2.zero, Vector2.new(side, side), own)
		list[level] = Content.fromObject(image)
		task.wait()
	end
	return list
end

local function mesh(blob, item, isRock)
	local editable = AssetService:CreateEditableMesh()
	local points, normals, uvs = {}, {}, {}
	for index = 1, item.verts do
		local at = item.at + (index - 1) * 24
		local function float(k)
			return buffer.readf32(blob, at + k)
		end
		local function byte(k)
			return buffer.readi8(blob, at + k) / 127
		end
		points[index] = editable:AddVertex(Vector3.new(float(0), float(4), float(8)))
		normals[index] = editable:AddNormal(Vector3.new(byte(12), byte(13), byte(14)).Unit)
		uvs[index] = editable:AddUV(Vector2.new(float(16), float(20)))
	end
	local start = item.at + item.verts * 24
	for index = 0, item.tris - 1 do
		local a = buffer.readu16(blob, start + index * 6) + 1
		local b = buffer.readu16(blob, start + index * 6 + 2) + 1
		local c = buffer.readu16(blob, start + index * 6 + 4) + 1
		local face = editable:AddTriangle(points[a], points[b], points[c])
		editable:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
		editable:SetFaceUVs(face, { uvs[a], uvs[b], uvs[c] })
	end
	local content = Content.fromObject(editable)
	local ok, result, fixed = pcall(AssetService.CreateDataModelContentAsync, AssetService, content)
	local isFixed = ok and result == Enum.CreateContentResult.Success
	if not isFixed then
		-- A player's side may not be allowed to do this. Then the part keeps the mesh that can still change.
		assert(RunService:IsClient(), `{item.name}: {result}`)
	end
	local part = AssetService:CreateMeshPartAsync(if isFixed then fixed else content, {
		CollisionFidelity = if isRock then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	if isFixed then
		editable:Destroy()
	end
	return part
end

return function()
	if made then
		return made
	end
	local began = os.clock()
	local list = HttpService:JSONDecode(text("list"))
	local colors, normals, roughs, metals = pictures("color"), pictures("normal"), pictures("rough"), pictures("metal")
	local crowds, screens = pictures("crowd"), pictures("screen")
	local levels = {}
	for level = 1, LEVELS do
		local base = AssetService:CreateSurfaceAppearanceAsync({
			ColorMap = colors[level],
			NormalMap = normals[level],
			RoughnessMap = roughs[level],
			MetalnessMap = metals[level],
		})
		-- The picture's alpha says where there is paint. Only that takes the color.
		base.AlphaMode = Enum.AlphaMode.TintMask
		local looks = {}
		for paint, hex in list.paints do
			local look = base:Clone()
			look.Color = Color3.fromHex(hex)
			looks[paint] = look
		end
		-- The stadium wall has two pictures of its own: its crowd, and a still on its big screens.
		looks.crowd = AssetService:CreateSurfaceAppearanceAsync({ ColorMap = crowds[level] })
		looks.screen = AssetService:CreateSurfaceAppearanceAsync({ ColorMap = screens[level] })
		levels[level] = looks
	end
	local looks = levels[1]
	local blob = unpacked("meshes")
	local meshes, count, triangles = {}, 0, 0
	for _, item in list.models do
		for _, own in item.meshes do
			meshes[own.name] = mesh(blob, own, item.group == "rock")
			count += 1
			triangles += own.tris
			task.wait()
		end
	end
	made = require(Box.Wrecks)(list, meshes, looks)
	made.looks = looks
	made.levels = levels
	made.meshes = meshes
	made.mesh, made.text, made.unpacked = mesh, text, unpacked
	made.paints = {}
	for _, item in list.models do
		for _, own in item.meshes do
			made.paints[own.name] = own.paint
		end
	end
	print(`{count} meshes, {triangles} triangles, made in {math.round(os.clock() - began)} seconds`)
	return made
end
