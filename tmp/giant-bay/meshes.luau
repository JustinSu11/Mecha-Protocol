-- Makes the dock's meshes from the numbers in the Jobs folder, without an upload. They only live in this session.
-- Returns them as parts, by a name such as "DockFrame.Accent2".
local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")

local function make(mesh)
	local editable = AssetService:CreateEditableMesh()
	local points, normals, corners = mesh.v, mesh.n, mesh.f
	local vertexIds, normalIds = {}, {}
	for i = 1, #points, 3 do
		table.insert(vertexIds, editable:AddVertex(Vector3.new(points[i], points[i + 1], points[i + 2])))
	end
	for i = 1, #normals, 3 do
		table.insert(normalIds, editable:AddNormal(Vector3.new(normals[i], normals[i + 1], normals[i + 2])))
	end
	for i = 1, #corners, 6 do
		local face = editable:AddTriangle(
			vertexIds[corners[i] + 1],
			vertexIds[corners[i + 2] + 1],
			vertexIds[corners[i + 4] + 1]
		)
		editable:SetFaceNormals(
			face,
			{ normalIds[corners[i + 1] + 1], normalIds[corners[i + 3] + 1], normalIds[corners[i + 5] + 1] }
		)
	end
	-- A player's device has little room for editable meshes, so each one becomes fixed content at once.
	local result, content = AssetService:CreateDataModelContentAsync(Content.fromObject(editable))
	assert(result == Enum.CreateContentResult.Success, `no fixed mesh: {result}`)
	editable:Destroy()
	return AssetService:CreateMeshPartAsync(content, {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
end

return function(jobs)
	local made, count = {}, 0
	for _, folder in jobs:GetChildren() do
		local text = {}
		for index = 1, #folder:GetChildren() do
			text[index] = folder:WaitForChild(tostring(index)).Value
		end
		for _, mesh in HttpService:JSONDecode(table.concat(text)).part.meshes do
			made[`{folder.Name}.{mesh.c}`] = make(mesh)
			count += 1
			task.wait()
		end
	end
	return made, count
end
