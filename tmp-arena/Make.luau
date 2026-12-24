--!nocheck
-- For the test copy only. Makes the pictures and meshes of the wrecks in memory, once in a session, and builds the wrecks
-- from them. Nothing gets uploaded.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local Box = script.Parent
local SIDE = 1024
local made

local function text(name)
	local folder, all = Box.Pack[name], {}
	for index = 1, #folder:GetChildren() do
		all[index] = folder[tostring(index)].Value
	end
	return table.concat(all)
end

local function unpacked(name)
	local packed = EncodingService:Base64Decode(buffer.fromstring(text(name)))
	return EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
end

local function picture(name)
	local image = assert(AssetService:CreateEditableImage({ Size = Vector2.new(SIDE, SIDE) }), "no memory for " .. name)
	image:WritePixelsBuffer(Vector2.zero, Vector2.new(SIDE, SIDE), unpacked(name))
	task.wait()
	return Content.fromObject(image)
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
	local result, fixed = AssetService:CreateDataModelContentAsync(Content.fromObject(editable))
	assert(result == Enum.CreateContentResult.Success, `{item.name}: {result}`)
	local part = AssetService:CreateMeshPartAsync(fixed, {
		CollisionFidelity = if isRock then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	editable:Destroy()
	return part
end

return function()
	if made then
		return made
	end
	local began = os.clock()
	local list = HttpService:JSONDecode(text("list"))
	local base = AssetService:CreateSurfaceAppearanceAsync({
		ColorMap = picture("color"),
		NormalMap = picture("normal"),
		RoughnessMap = picture("rough"),
		MetalnessMap = picture("metal"),
	})
	-- The picture's alpha says where there is paint. Only that takes the color.
	base.AlphaMode = Enum.AlphaMode.TintMask
	local looks = {}
	for paint, hex in list.paints do
		local look = base:Clone()
		look.Color = Color3.fromHex(hex)
		looks[paint] = look
	end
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
	print(`{count} meshes, {triangles} triangles, made in {math.round(os.clock() - began)} seconds`)
	return made
end
