--!nocheck
-- Test only. Run once in the Edit session, after the setup of BayTrial: makes the pictures and pieces in memory and dresses
-- bays 21, 22 and 23. Nothing gets uploaded, and none of it is kept when the place closes.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local ServerStorage = game:GetService("ServerStorage")
local Box = script.Parent

local SIDE = 1024
local ORANGE = Color3.fromHex("#E8761E")
-- The colors of the dock in this look, by piece and channel.
local FRAME, DECK, STEEL, LIGHT = "#5D646A", "#7D8184", "#9A9D9E", "#BFC2C3"
local DOCK = {
	Primary = FRAME,
	Secondary = DECK,
	Hardware = STEEL,
	Detail = LIGHT,
	["DockFrame Secondary"] = "#E8761E",
	["DockFrame Hardware"] = LIGHT,
	["DockFloor Secondary"] = "#565D63",
	["DockFloor Accent"] = "#E8761E",
	["DockSpine Secondary"] = "#1B2A31",
	["DockDesk Secondary"] = "#1B2A31",
	["DockSpine Accent"] = "#E8761E",
	["DockClamp Accent"] = "#E8761E",
	["DockRig Accent"] = "#E8761E",
	["DockDesk Accent"] = "#E8761E",
	["DockLiftCar Accent"] = "#E8761E",
	Accent = "#E8A32A",
}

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
	return Content.fromObject(image)
end

return function()
	local said, began = {}, os.clock()
	local function say(line)
		table.insert(said, line)
	end
	local pictures = {}
	for _, name in
		{
			"trim_color",
			"trim_normal",
			"trim_rough",
			"trim_metal",
			"trim_glow",
			"floor_color",
			"floor_normal",
			"floor_rough",
			"marks_color",
			"screens_color",
		}
	do
		pictures[name] = picture(name)
		task.wait()
	end
	say(`pictures made in {math.round(os.clock() - began)} s`)

	local trim = AssetService:CreateSurfaceAppearanceAsync({
		ColorMap = pictures.trim_color,
		NormalMap = pictures.trim_normal,
		RoughnessMap = pictures.trim_rough,
		MetalnessMap = pictures.trim_metal,
		EmissiveMask = pictures.trim_glow,
	})
	trim.EmissiveStrength = 2.5
	local floor = AssetService:CreateSurfaceAppearanceAsync({
		ColorMap = pictures.floor_color,
		NormalMap = pictures.floor_normal,
		RoughnessMap = pictures.floor_rough,
	})
	local marks = AssetService:CreateSurfaceAppearanceAsync({ ColorMap = pictures.marks_color })
	marks.AlphaMode = Enum.AlphaMode.Transparency
	local screens = AssetService:CreateSurfaceAppearanceAsync({
		ColorMap = pictures.screens_color,
		EmissiveMask = pictures.screens_color,
	})
	screens.EmissiveStrength = 1.5
	local looks = { trim = trim, floor = floor, marks = marks, screens = screens }

	local list = HttpService:JSONDecode(text("list"))
	local blob = unpacked("meshes")
	local source, triangles = {}, 0
	for _, item in list.pieces do
		local editable = AssetService:CreateEditableMesh()
		local points, normals, uvs = {}, {}, {}
		for index = 1, item.verts do
			local at = item.at + (index - 1) * 32
			local function number(k)
				return buffer.readf32(blob, at + k * 4)
			end
			points[index] = editable:AddVertex(Vector3.new(number(0), number(1), number(2)))
			normals[index] = editable:AddNormal(Vector3.new(number(3), number(4), number(5)))
			uvs[index] = editable:AddUV(Vector2.new(number(6), number(7)))
		end
		local start = item.at + item.verts * 32
		for index = 0, item.tris - 1 do
			local a, b, c =
				buffer.readu16(blob, start + index * 6) + 1,
				buffer.readu16(blob, start + index * 6 + 2) + 1,
				buffer.readu16(blob, start + index * 6 + 4) + 1
			local face = editable:AddTriangle(points[a], points[b], points[c])
			editable:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
			editable:SetFaceUVs(face, { uvs[a], uvs[b], uvs[c] })
		end
		local part = AssetService:CreateMeshPartAsync(Content.fromObject(editable), {
			CollisionFidelity = Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Automatic,
		})
		part.Name = item.name
		part:SetAttribute("Middle", Vector3.new(item.middle[1], item.middle[2], item.middle[3]))
		part:SetAttribute("Shadow", item.shadow)
		part.Color = Color3.new(1, 1, 1)
		part.Material = Enum.Material.SmoothPlastic
		-- Roblox blends soft edges only when the part itself is a little see-through.
		if item.sheet == "marks" then
			part.Transparency = 0.02
		end
		local look = looks[item.sheet]:Clone()
		if item.tint then
			look.Color = Color3.fromHex(item.tint)
		end
		look.Parent = part
		source[item.name] = part
		triangles += item.tris
		task.wait()
	end
	say(`{#list.pieces} pieces, {triangles} triangles, {math.round(os.clock() - began)} s`)

	local yard = workspace.SoloYard
	for slot, layout in list.layouts do
		say(require(Box.bay_look)(yard, tonumber(slot), layout, source))
	end
	local dressed = 0
	for _, part in yard.HangarRing.Docks.Dock22:GetDescendants() do
		if part:IsA("BasePart") and part:GetAttribute("DockPiece") then
			local color = DOCK[part.Name] or DOCK[string.match(part.Name, "%a+ (%a+)") or ""]
			if color then
				part.Color = Color3.fromHex(color)
				dressed += 1
			end
		end
	end
	say(`{dressed} pieces of the dock have the new colors`)
	-- The crane's bridge is part of the look, but no piece of its own yet.
	local crane = ServerStorage:FindFirstChild("BayCrane")
	if crane then
		crane:Destroy()
	end
	workspace:SetAttribute("BayLook", true)
	return table.concat(said, "\n")
end
