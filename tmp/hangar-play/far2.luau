-- Test only. Run it with execute_luau in the Edit session of an EMPTY new place, never in one of the game's: is one huge SpecialMesh
-- drawn at graphics level 1 as long as the camera is inside the box around it? Roblox hides what is over 500 studs away there.
-- It blows an uploaded mesh with many beams up to 6,400 x 900 x 6,400 studs. HOW = "around": the camera is inside the box around it.
-- "above": the box starts 700 studs over the camera. "offset": as "around", but turned by 30 degrees, and its part stands 3,000 studs
-- away from its middle and only SpecialMesh.Offset brings the mesh back. It has to look like "around", turned.
-- LOOK = "in" looks at the middle, "out" looks away from it.
local HOW, LOOK = "around", "in"
local MESH, PICTURE = 106938277699609, 115731808140900
local V = Vector3.new

local old = workspace:FindFirstChild("FarTrial")
if old then
	old:Destroy()
end
local ids = "rbxassetid://"
local probe = game:GetService("AssetService"):CreateMeshPartAsync(Content.fromAssetId(MESH))
local part = Instance.new("Part")
part.Name, part.Size = "FarTrial", Vector3.one
part.Anchored, part.CastShadow, part.Material = true, false, Enum.Material.SmoothPlastic
part.Position = V(0, if HOW == "above" then 1300 else 400, 0)
local mesh = Instance.new("SpecialMesh")
mesh.MeshType, mesh.MeshId, mesh.TextureId = Enum.MeshType.FileMesh, ids .. MESH, ids .. PICTURE
mesh.Scale = V(6400, 900, 6400) / probe.MeshSize
if HOW == "offset" then
	local turned = CFrame.new(part.Position) * CFrame.Angles(0, math.rad(30), 0)
	part.CFrame, mesh.Offset = turned * CFrame.new(0, 0, 3000), V(0, 0, -3000)
end
mesh.Parent, part.Parent = part, workspace
local camera = workspace.CurrentCamera
camera.CameraType = Enum.CameraType.Fixed
camera.CFrame = CFrame.lookAt(V(0, 150, 1500), V(0, 200, if LOOK == "in" then 0 else 3000))
return `{HOW}, {LOOK}: the mesh is {probe.MeshSize}, scaled by {mesh.Scale}`
