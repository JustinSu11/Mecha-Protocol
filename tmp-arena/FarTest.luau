--!nocheck
-- For the test copy only, in Edit, as the very last thing: takes the real arena away and shows the far backdrop in its
-- place, the way a weak phone sees it beyond 500 studs. The real one will be a few large uploaded meshes, and this one is the
-- same cut into pieces that Studio can make in memory. THE GROUND IS GONE AFTERWARDS, so never save the file after this.
local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local SIDE = 1024

return function(yard)
	local made = require(script.Parent.Make)()
	local list = HttpService:JSONDecode(made.text("list", "FarPack"))
	local blob = made.unpacked("meshes", "FarPack")
	local pictures = {}
	for _, name in { "FarGround", "FarWrecks" } do
		local image = AssetService:CreateEditableImage({ Size = Vector2.new(SIDE, SIDE) })
		image:WritePixelsBuffer(Vector2.zero, Vector2.new(SIDE, SIDE), made.unpacked(name, "FarPack"))
		pictures[name] = Content.fromObject(image)
	end
	local shown = Instance.new("Folder")
	shown.Name = "FarShown"
	local middle = CFrame.new(yard.Arena:GetAttribute("Middle") or yard:GetPivot().Position)
	local places = {}
	for _, module in yard.Arena.Layout:GetChildren() do
		places["Far" .. module:GetAttribute("ModuleId")] = module:GetPivot()
	end
	local triangles = 0
	for _, item in list do
		local at = if item.still then middle else places[item.piece]
		if at then
			local part = made.mesh(blob, item, false)
			part.Name = item.piece
			part.CFrame = at * CFrame.new(item.middle[1], item.middle[2], item.middle[3])
			part.Anchored, part.CastShadow = true, false
			part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
			part.Material, part.Color = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1)
			part.TextureContent = pictures[item.picture]
			part.Parent = shown
			triangles += item.tris
		end
	end
	yard.Arena.Landmarks.Parent = nil
	yard.Arena.Layout.Parent = nil
	workspace.Terrain:Clear()
	shown.Parent = workspace
	return #shown:GetChildren(), triangles
end
