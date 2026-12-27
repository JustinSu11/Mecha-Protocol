-- Test only. The hand-painted sample of 2026-12-27 in Roblox, without an upload: every rock, stone, tank and patch of ground is a mesh with its
-- own picture from memory. It stands far away from the arena in the same light. pack.py makes the data.
-- workspace:SetAttribute("PaintFit", "build"), then "far", "rock", "tank" and "foot" for the four views, then "off".
local AssetService, EncodingService = game:GetService("AssetService"), game:GetService("EncodingService")
local Lighting = game:GetService("Lighting")
local HERE, SHARED = script.Parent, 125952188173765
local AWAY = Vector3.new(0, 400, -60000)
-- White all over (FxImages.Glow), so nothing shines.
local WHITE = "rbxassetid://79931591872664"

local function data(name): buffer
	local all = {}
	for index = 1, #HERE[name]:GetChildren() do
		all[index] = HERE[name][tostring(index)].Value
	end
	local packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(all)))
	return EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
end

-- A mesh part with its middle at the middle of its corners.
local function shaped(name): (MeshPart, Vector3)
	local from, size = data(`mesh_{name}`), buffer.readu16(data(`size_{name}`), 0)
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
		local face = mesh:AddTriangle(places[a], places[b], places[c])
		mesh:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
		mesh:SetFaceUVs(face, { spots[a], spots[b], spots[c] })
	end
	local part = AssetService:CreateMeshPartAsync(Content.fromObject(mesh), {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.Material, part.Color, part.CastShadow = Enum.Material.Plastic, Color3.new(1, 1, 1), true
	local image = AssetService:CreateEditableImage({ Size = Vector2.new(size, size) })
	image:WritePixelsBuffer(Vector2.zero, Vector2.new(size, size), data(`image_{name}`))
	local skin = Instance.new("SurfaceAppearance")
	skin.ColorMapContent = Content.fromObject(image)
	skin.RoughnessMap = WHITE
	skin.Parent = part
	return part, middle
end

local function build(): (number, number)
	local plan = require(HERE.Plan)
	-- The whole stage turns until the sun comes from where it came in the painted light.
	local sun = Lighting:GetSunDirection()
	local turned = math.atan2(-sun.Z, sun.X) - math.atan2(plan.sun[2], plan.sun[1])
	local stage = CFrame.new(AWAY) * CFrame.Angles(0, turned, 0)
	local folder = Instance.new("Folder")
	folder.Name = "PaintFit"
	folder:SetAttribute("Stage", stage)
	local models = {}
	for model, pages in plan.models do
		models[model] = {}
		for _, page in pages do
			local part, middle = shaped(page)
			table.insert(models[model], { part = part, middle = middle })
			task.wait()
		end
	end
	local count = 0
	for _, one in plan.things do
		local at = stage * CFrame.new(one[2], one[3], one[4]) * CFrame.Angles(0, one[5], 0)
		for _, piece in models[one[1]] do
			local part = piece.part:Clone()
			part.Size *= one[6]
			part.CFrame = at * CFrame.new(piece.middle * one[6])
			part.Parent = folder
			count += 1
		end
	end
	folder.Parent = workspace
	local cast = workspace:FindFirstChild("LookCast")
	local mech
	for _, one in if cast then cast:GetChildren() else {} do
		if one:IsA("Model") and one.Name ~= "ScenePilot" then
			mech = one
			break
		end
	end
	if mech then
		local copy = mech:Clone()
		copy:PivotTo(CFrame.identity)
		local box, size = copy:GetBoundingBox()
		local feet = box.Position - Vector3.yAxis * size.Y / 2
		local at = stage * CFrame.new(plan.mech[1], plan.mech[2] - 1, plan.mech[3]) * CFrame.Angles(0, plan.mech[4], 0)
		copy:PivotTo(at * CFrame.new(-feet))
		copy.Parent = folder
	end
	return count, if mech then 1 else 0
end

local function look(name)
	local folder = assert(workspace:FindFirstChild("PaintFit"), "build it first")
	local view, stage = assert(require(HERE.Plan).views[name], "there is no such view"), folder:GetAttribute("Stage")
	local from, to = stage * Vector3.new(view[1], view[2], view[3]), stage * Vector3.new(view[4], view[5], view[6])
	local camera = workspace.CurrentCamera
	local size = camera.ViewportSize
	camera.CameraType = Enum.CameraType.Scriptable
	-- The picture gets cut to 16:9, so the angle counts for that part.
	local wide = math.min(size.X, size.Y * 16 / 9)
	camera.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(view[7] / 2)) * size.Y / wide))
	camera.CFrame = CFrame.lookAt(from, to)
	camera.Focus = CFrame.new(to)
	task.wait(4)
end

workspace:GetAttributeChangedSignal("PaintFit"):Connect(function()
	local word = workspace:GetAttribute("PaintFit")
	if not word or game.PlaceId == SHARED or not workspace:GetAttribute("ArenaTrial") then
		return
	end
	workspace:SetAttribute("PaintFit", nil)
	local started = os.clock()
	local ok, first, second = pcall(function(): (any, any)
		if word == "build" or word == "off" then
			local before = workspace:FindFirstChild("PaintFit")
			if before then
				before:Destroy()
			end
			if word == "build" then
				return build()
			end
		else
			look(word)
		end
		return "", ""
	end)
	if ok then
		print(`PAINTFIT OK {word} {first} {second}, {math.round(os.clock() - started)} s`)
	else
		print(`PAINTFIT WRONG {word}: {first}`)
	end
end)
print("PAINTFIT is there and waits")
