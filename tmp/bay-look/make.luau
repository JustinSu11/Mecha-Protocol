--!nocheck
-- Test only. Makes the meshes that aren't uploaded yet in memory, once in a session, by the names they get in models/assets.json.
-- Everything else comes by its ID. Nothing gets uploaded, and none of it is kept when the place closes.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local Box = script.Parent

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
	local began, triangles = os.clock(), 0
	-- What is uploaded already, from models/assets.json. bay_look.luau and dock.luau load it by ID, as in the shared place.
	local ids = HttpService:JSONDecode(text("known"))
	local list, blob = HttpService:JSONDecode(text("list")), unpacked("meshes")
	for _, item in list do
		ids[item.name] = mesh(blob, item)
		triangles += item.triangles
		task.wait()
	end
	made = { ids = ids, said = `{#list} meshes, {triangles} triangles, made in {math.round(os.clock() - began)} s` }
	return made
end
