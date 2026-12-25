--!nocheck
-- Test only, in the Edit session: does one huge SpecialMesh stay visible at graphics level 1, where a part whose nearest point is
-- over about 500 studs away vanishes? `far(false)` puts a pink floor and a green mesh over the whole yard, both on parts in the
-- middle. `far(true)` keeps the parts right at the camera instead and moves only what they show, with SpecialMesh.Offset.
local V = Vector3.new

return function(atCamera)
	local old = workspace:FindFirstChild("FarTrial")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "FarTrial"
	local yard = workspace.SoloYard
	local middle = yard:GetAttribute("HangarMiddle")
	-- Any uploaded mesh does, as long as it is wide and deep.
	local best, most = nil, 0
	for _, part in yard.HangarRing:GetDescendants() do
		if part:IsA("MeshPart") and string.find(part.MeshId, "%d%d%d%d") then
			local least = math.min(part.MeshSize.X, part.MeshSize.Z)
			if least > most then
				best, most = part, least
			end
		end
	end
	local function show(name, at, color, build)
		local part = Instance.new("Part")
		part.Name, part.Size = name, Vector3.one
		part.Anchored, part.CanCollide, part.CanQuery, part.CastShadow = true, false, false, false
		part.Color, part.Material = color, Enum.Material.SmoothPlastic
		local mesh = Instance.new("SpecialMesh")
		build(mesh)
		local spot = if atCamera then workspace.CurrentCamera.CFrame.Position - V(0, 20, 0) else at
		part.Position, mesh.Offset = spot, at - spot
		mesh.Parent, part.Parent = part, folder
	end
	show("Floor", middle - V(0, 3, 0), Color3.fromHex("#ff40c0"), function(mesh)
		mesh.MeshType, mesh.Scale = Enum.MeshType.Brick, V(9000, 1, 9000)
	end)
	show("Mesh", middle + V(0, 900, 0), Color3.fromHex("#40ff60"), function(mesh)
		mesh.MeshType, mesh.MeshId = Enum.MeshType.FileMesh, best.MeshId
		mesh.Scale = V(6400, 200, 6400) / best.MeshSize
	end)
	folder.Parent = workspace
	return `{best.Name}, {best.MeshSize}, parts {if atCamera then "at the camera" else "in the middle"}`
end
