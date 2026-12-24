--!nocheck
-- Test only. Makes the pictures and meshes in memory, once in a session, by the names they get in models/assets.json. Nothing gets
-- uploaded, and none of it is kept when the place closes.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local Box = script.Parent

local SIDE = 1024
local made

local function text(name)
	local folder, all = Box[name], {}
	for index = 1, #folder:GetChildren() do
		all[index] = folder[tostring(index)].Value
	end
	return table.concat(all)
end
local function unpacked(name)
	return EncodingService:DecompressBuffer(
		EncodingService:Base64Decode(buffer.fromstring(text(name))),
		Enum.CompressionAlgorithm.Zstd
	)
end
local function picture(name)
	local image = assert(AssetService:CreateEditableImage({ Size = Vector2.new(SIDE, SIDE) }), "no memory for " .. name)
	image:WritePixelsBuffer(Vector2.zero, Vector2.new(SIDE, SIDE), unpacked(name))
	task.wait()
	return Content.fromObject(image)
end

-- As in bay_upload.luau, which uploads it instead.
local function mesh(blob, item)
	local editable = AssetService:CreateEditableMesh()
	local points, normals, uvs = {}, {}, {}
	for index = 1, item.corners do
		local at = item.at + (index - 1) * 28
		local function float(k)
			return buffer.readf32(blob, at + k)
		end
		local function short(k)
			return buffer.readi16(blob, at + k)
		end
		points[index] = editable:AddVertex(Vector3.new(float(0), float(4), float(8)))
		normals[index] = editable:AddNormal(Vector3.new(short(12), short(14), short(16)).Unit)
		uvs[index] = editable:AddUV(Vector2.new(float(20), float(24)))
	end
	local start = item.at + item.corners * 28
	for index = 0, item.triangles - 1 do
		local function corner(k)
			return buffer.readu16(blob, start + index * 6 + k * 2) + 1
		end
		local a, b, c = corner(0), corner(1), corner(2)
		local face = editable:AddTriangle(points[a], points[b], points[c])
		editable:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
		editable:SetFaceUVs(face, { uvs[a], uvs[b], uvs[c] })
	end
	local result, fixed = AssetService:CreateDataModelContentAsync(Content.fromObject(editable))
	assert(result == Enum.CreateContentResult.Success, `{item.name}: {result}`)
	local part = AssetService:CreateMeshPartAsync(fixed, {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	editable:Destroy()
	return part
end

return function()
	if made then
		return made
	end
	local began, ids, triangles = os.clock(), {}, 0
	ids.BayTrim = AssetService:CreateSurfaceAppearanceAsync({
		ColorMap = picture("trim_color"),
		NormalMap = picture("trim_normal"),
		RoughnessMap = picture("trim_rough"),
		MetalnessMap = picture("trim_metal"),
		EmissiveMask = picture("trim_glow"),
	})
	ids.BayFloor = AssetService:CreateSurfaceAppearanceAsync({
		ColorMap = picture("floor_color"),
		NormalMap = picture("floor_normal"),
		RoughnessMap = picture("floor_rough"),
	})
	ids.BayMarks = AssetService:CreateSurfaceAppearanceAsync({ ColorMap = picture("marks_color") })
	local screens = picture("screens_color")
	ids.BayScreens = AssetService:CreateSurfaceAppearanceAsync({ ColorMap = screens, EmissiveMask = screens })
	local list, blob = HttpService:JSONDecode(text("list")), unpacked("meshes")
	for _, item in list do
		ids[item.name] = mesh(blob, item)
		triangles += item.triangles
		task.wait()
	end
	made = { ids = ids, said = `{#list} meshes, {triangles} triangles, made in {math.round(os.clock() - began)} s` }
	return made
end
