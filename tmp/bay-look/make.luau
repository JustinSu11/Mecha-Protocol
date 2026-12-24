--!nocheck
-- Test only. Makes the pictures and pieces in memory, once in a session. Nothing gets uploaded, and none of it is kept when
-- the place closes. A mesh becomes fixed content, because a device has little memory for meshes that can still change.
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

local function mesh(blob, item)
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
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	editable:Destroy()
	part.Name = item.name
	part:SetAttribute("Middle", Vector3.new(item.middle[1], item.middle[2], item.middle[3]))
	return part
end

return function()
	if made then
		return made
	end
	local began = os.clock()
	local fine, looks = pcall(function()
		local p = {}
		for _, name in { "trim", "floor" } do
			for _, map in { "color", "normal", "rough" } do
				p[`{name}_{map}`] = picture(`{name}_{map}`)
			end
		end
		for _, name in { "machine_color", "trim_metal", "trim_glow", "marks_color", "screens_color" } do
			p[name] = picture(name)
		end
		local trim = AssetService:CreateSurfaceAppearanceAsync({
			ColorMap = p.trim_color,
			NormalMap = p.trim_normal,
			RoughnessMap = p.trim_rough,
			MetalnessMap = p.trim_metal,
			EmissiveMask = p.trim_glow,
		})
		trim.EmissiveStrength = 2
		local machine = AssetService:CreateSurfaceAppearanceAsync({
			ColorMap = p.machine_color,
			NormalMap = p.trim_normal,
			RoughnessMap = p.trim_rough,
			MetalnessMap = p.trim_metal,
			EmissiveMask = p.trim_glow,
		})
		machine.EmissiveStrength = 2
		local floor = AssetService:CreateSurfaceAppearanceAsync({
			ColorMap = p.floor_color,
			NormalMap = p.floor_normal,
			RoughnessMap = p.floor_rough,
		})
		local marks = AssetService:CreateSurfaceAppearanceAsync({ ColorMap = p.marks_color })
		marks.AlphaMode = Enum.AlphaMode.Transparency
		local screens =
			AssetService:CreateSurfaceAppearanceAsync({ ColorMap = p.screens_color, EmissiveMask = p.screens_color })
		screens.EmissiveStrength = 1.2
		return { trim = trim, machine = machine, floor = floor, marks = marks, screens = screens }
	end)
	if not fine then
		warn(`BAYTEST no pictures on this side, the pieces stay plain: {looks}`)
		looks = {}
	end

	local list = HttpService:JSONDecode(text("list"))
	local blob = unpacked("meshes")
	local source, triangles = {}, 0
	for _, item in list.pieces do
		local part = mesh(blob, item)
		if item.sheet ~= "dock" then
			part.Color = Color3.new(1, 1, 1)
			part.Material = Enum.Material.SmoothPlastic
			-- Roblox blends soft edges only when the part itself is a little see-through.
			if item.sheet == "marks" then
				part.Transparency = 0.02
			end
			local look = looks[item.sheet] and looks[item.sheet]:Clone()
			if look then
				if item.tint and item.sheet == "floor" then
					look.Color = Color3.fromHex(item.tint)
				end
				look.Parent = part
			end
		end
		source[item.name] = part
		triangles += item.tris
		task.wait()
	end
	made = {
		source = source,
		looks = looks,
		layouts = list.layouts,
		said = `{#list.pieces} meshes, {triangles} triangles, made in {math.round(os.clock() - began)} s`,
	}
	return made
end
