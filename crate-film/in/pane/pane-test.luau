--!nocheck
-- Test only: can a sky be a mesh whose box reaches around the camera, so that weak devices draw it too?
local Lighting = game:GetService("Lighting")
local test = {}
local folder, undo, kinds, cards = nil, {}, {}, {}
local AWAY = 6000
local MESH, CHART = "rbxasset://crate-film/pane.mesh", "rbxasset://crate-film/pane-chart.png"
local EYE = CFrame.new(0, 14000, 0)
local function part(at)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.CFrame = at
	p.Parent = folder
	return p
end
local WIDE, HIGH = 0.72, 0.6
local function cell(i) return ((i - 1) % 3 - 1) * 0.76, if i <= 3 then 0.32 else -0.32 end
local function pane(i, material, bright, through, color)
	local x, y = cell(i)
	local p = part(EYE * CFrame.new(x * AWAY, y * AWAY, 0))
	p.Size = Vector3.one
	p.Material, p.Transparency, p.Color = material, through, color
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.FileMesh
	mesh.MeshId, mesh.TextureId = MESH, CHART
	mesh.Scale = Vector3.new(WIDE * AWAY, HIGH * AWAY, AWAY)
	mesh.VertexColor = Vector3.one * bright
	mesh.Parent = p
	kinds[i] = `{i}: {material.Name}, VertexColor {bright}, Transparency {through}, Color #{color:ToHex()}`
end
local function card(i, away)
	local x, y = cell(i)
	local p = part(EYE * CFrame.new(x * away, y * away, -away))
	p.Size, p.Transparency = Vector3.new(WIDE * away, HIGH * away, 0.2), 1
	local face = Instance.new("SurfaceGui")
	face.Face, face.LightInfluence, face.SizingMode = Enum.NormalId.Back, 0, Enum.SurfaceGuiSizingMode.FixedSize
	face.CanvasSize, face.MaxDistance, face.Parent = Vector2.new(512, 512), 1e6, p
	local label = Instance.new("ImageLabel")
	label.Size, label.BackgroundTransparency, label.Image, label.Parent = UDim2.fromScale(1, 1), 1, CHART, face
	cards[face] = true
	kinds[i] = `{i}: SurfaceGui {away} studs away`
end
function test.on()
	test.off()
	folder = Instance.new("Folder")
	folder.Name, folder.Parent = "PaneTest", workspace
	for _, item in Lighting:GetChildren() do
		if item:IsA("Atmosphere") or item:IsA("PostEffect") then item.Parent = nil; table.insert(undo, function() item.Parent = Lighting end) end
	end
	local camera = workspace.CurrentCamera
	local own = { Lighting.ExposureCompensation, Lighting.Brightness, Lighting.FogStart, Lighting.FogEnd, camera.CFrame, camera.FieldOfView, camera.CameraType }
	table.insert(undo, function()
		Lighting.ExposureCompensation, Lighting.Brightness, Lighting.FogStart, Lighting.FogEnd = own[1], own[2], own[3], own[4]
		camera.CameraType, camera.FieldOfView, camera.CFrame = own[7], own[6], own[5]
	end)
	local white = Color3.new(1, 1, 1)
	pane(1, Enum.Material.Neon, 1, 0, white)
	pane(2, Enum.Material.Neon, 2, 0, white)
	pane(3, Enum.Material.Neon, 1, 0.5, white)
	pane(4, Enum.Material.SmoothPlastic, 1, 0, white)
	pane(5, Enum.Material.Neon, 1, 0, Color3.new(0.25, 0.25, 0.25))
	card(6, 1900)
	return "TEST " .. table.concat(kinds, " | ")
end
-- level 1, 3 or 21
function test.show(level, exposure, sun)
	local camera = workspace.CurrentCamera
	camera.CameraType, camera.FieldOfView, camera.CFrame = Enum.CameraType.Scriptable, 70, EYE
	Lighting.ExposureCompensation, Lighting.Brightness, Lighting.FogStart, Lighting.FogEnd = exposure, sun, 99000, 100000
	settings().Rendering.EditQualityLevel = Enum.QualityLevel[string.format("Level%02d", level)]
	for face in cards do face.Brightness = 1 end
	return `level {level}, exposure {exposure}, sun {sun}`
end
function test.off()
	for i = #undo, 1, -1 do pcall(undo[i]) end
	undo, cards = {}, {}
	if folder then folder:Destroy(); folder = nil end
	settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21
end
return test
