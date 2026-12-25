--!nocheck
-- Test only: how bright a mesh in the sky gets in the light of each moment of the film.
local Lighting = game:GetService("Lighting")
local StarterGui = game:GetService("StarterGui")
local film = require(game.ReplicatedStorage.KingpinTest.run)
local Shots = require(game.ReplicatedStorage.KingpinTest.Client.KingpinShots)
local test = {}
local folder, held
local AWAY, WIDE, HIGH = 6000, 0.72, 0.6
local VERTEX = { 1, 2, 4, 8, 16, 32 }
function test.show(T, name)
	test.back()
	film.still(T)
	local crate = workspace:FindFirstChild("CrateFilm")
	if crate then held = crate; crate.Parent = nil end
	for _, gui in StarterGui:GetChildren() do if gui.Name == "KingpinGui" then gui.Enabled = false end end
	local camera = workspace.CurrentCamera
	local yard = workspace:FindFirstChild("SoloYard")
	local trial = game.ReplicatedStorage:FindFirstChild("HangarPlay")
	local turn = if trial and yard then require(trial.giant_plan).axes(yard, 2).Rotation else CFrame.identity
	local pane = Shots.PANES[name] or Shots.NIGHT[name]
	local toward = turn * CFrame.lookAlong(Vector3.zero, pane.facing, pane.up or Vector3.yAxis)
	local eye = CFrame.new(0, 14000, 0) * toward
	camera.CameraType, camera.FieldOfView, camera.CFrame = Enum.CameraType.Scriptable, 70, eye
	folder = Instance.new("Folder")
	folder.Name, folder.Parent = "PaneLight", workspace
	for i, bright in VERTEX do
		local x, y = ((i - 1) % 3 - 1) * 0.76, if i <= 3 then 0.32 else -0.32
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.CFrame, p.Size, p.Material, p.Parent = eye * CFrame.new(x * AWAY, y * AWAY, 0), Vector3.one, Enum.Material.SmoothPlastic, folder
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType, mesh.MeshId, mesh.TextureId = Enum.MeshType.FileMesh, "rbxasset://crate-film/pane.mesh", "rbxasset://crate-film/pane-chart.png"
		mesh.Scale, mesh.VertexColor, mesh.Parent = Vector3.new(WIDE * AWAY, HIGH * AWAY, AWAY), Vector3.one * bright, p
	end
	local sun, tint = Lighting:GetSunDirection(), Lighting.ColorShift_Top
	return string.format("LIGHT %s %s ambient #%s outdoor #%s sun %.3f dir %.4f,%.4f,%.4f facing %.4f,%.4f,%.4f tint #%s exposure %.3f diffuse %.2f clock %.2f", T, name, Lighting.Ambient:ToHex(), Lighting.OutdoorAmbient:ToHex(), Lighting.Brightness, sun.X, sun.Y, sun.Z, toward.LookVector.X, toward.LookVector.Y, toward.LookVector.Z, tint:ToHex(), Lighting.ExposureCompensation, Lighting.EnvironmentDiffuseScale, Lighting.ClockTime)
end
function test.back()
	if folder then folder:Destroy(); folder = nil end
	if held then held.Parent = workspace; held = nil end
	for _, gui in StarterGui:GetChildren() do if gui.Name == "KingpinGui" then gui.Enabled = true end end
end
function test.off() test.back(); film.off(); settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21 end
return test
