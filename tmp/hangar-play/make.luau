--!nocheck
-- Test only. The IDs of models/assets.json, and in their place an Instance for each mesh and picture that isn't uploaded yet: made in
-- memory, once in a session, from the very package that the upload would send. Nothing gets uploaded, and none of it is kept when the
-- place closes. In Play the player's side doesn't get these.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local Trial = script.Parent

local SIDE = 1024
local made

local function text(folder)
	local all = {}
	for index = 1, #folder:GetChildren() do
		all[index] = folder[tostring(index)].Value
	end
	return table.concat(all)
end
local function unpacked(folder)
	return EncodingService:DecompressBuffer(
		EncodingService:Base64Decode(buffer.fromstring(text(folder))),
		Enum.CompressionAlgorithm.Zstd
	)
end
local function picture(folder)
	local image =
		assert(AssetService:CreateEditableImage({ Size = Vector2.new(SIDE, SIDE) }), "no memory for " .. folder.Name)
	image:WritePixelsBuffer(Vector2.zero, Vector2.new(SIDE, SIDE), unpacked(folder))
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
		return made.ids, made.said
	end
	local ids = table.clone(require(Trial.ids))
	local missing = Trial:FindFirstChild("Missing")
	if not missing then
		made = { ids = ids, said = "everything comes from the uploads" }
		return made.ids, made.said
	end
	-- The far backdrop only takes uploaded meshes.
	if not ids["YardFar.Color"] then
		require(Trial.yard_pieces).layouts.Far = {}
	end
	local began, count, triangles = os.clock(), 0, 0
	local blob = unpacked(missing.meshes)
	for _, item in HttpService:JSONDecode(text(missing.list)) do
		if not ids[item.name] and not string.find(item.name, "^YardFar") then
			ids[item.name] = mesh(blob, item)
			count += 1
			triangles += item.triangles
			task.wait()
		end
	end
	if not ids["YardGround.Color"] then
		ids.YardGround = AssetService:CreateSurfaceAppearanceAsync({
			ColorMap = picture(missing.yard_color),
			NormalMap = picture(missing.yard_normal),
			RoughnessMap = picture(missing.yard_rough),
		})
	end
	made = {
		ids = ids,
		said = `{count} meshes with {triangles} triangles made in memory in {math.round(os.clock() - began)} s`,
	}
	return made.ids, made.said
end
