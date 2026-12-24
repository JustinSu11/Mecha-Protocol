-- Builds the wrecks of the arena in Studio from what wrecks.py wrote. Run it from a script that has the meshes and the
-- looks: made in memory for a test, or from their asset IDs.
--
--   local wrecks = require(folder.wrecks)(list, meshes, looks)
--   wrecks.kit()           puts the modules into ServerStorage.ScrapyardKit.Modules, where ArenaRotation takes them from,
--                          and the wall for the lifts into ScrapyardKit.BlastWall
--   wrecks.landmarks(yard) puts the fallen giant, the scrap walls and the rocks into the yard's Arena.Landmarks, around
--                          the arena's attribute Middle, or else the middle of the yard
--
-- list: wrecks.json, and in `fixed` the place of each landmark. meshes: a MeshPart for each mesh, by name. looks: a
-- SurfaceAppearance for each paint.
local ServerStorage = game:GetService("ServerStorage")

-- The rock of the ground (arena_ground.luau). The terrain's texture override colors parts of this material, too.
local ROCK = Color3.fromRGB(118, 92, 70)

export type Mesh = { name: string, paint: string?, middle: { number } }
export type Solid = { shape: string, size: { number }, at: { number } }
export type Item = {
	name: string,
	group: string,
	material: string,
	meshes: { Mesh },
	solid: { Solid },
	scrap: { { number } },
}
export type Place = { piece: string, at: { number }, scale: { number }? }
export type List = { models: { Item }, fixed: { Place } }

local function vector(list: { number }): Vector3
	return Vector3.new(list[1], list[2], list[3])
end

local function hidden(part: BasePart)
	part.Anchored = true
	part.Transparency = 1
	part.CastShadow = false
	part.CanTouch = false
end

return function(list: List, meshes: { [string]: MeshPart }, looks: { [string]: SurfaceAppearance })
	local items: { [string]: Item } = {}
	for _, item in list.models do
		items[item.name] = item
	end

	-- One wreck around the middle of the ground under it: the meshes that players see, the solid shapes that mechs and
	-- shots touch, and the marks where Scrap can come up.
	local function build(item: Item): Model
		local model = Instance.new("Model")
		model.Name = item.name
		-- Every player's device keeps all of them, or the far ones would be missing on the horizon.
		model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		local root = Instance.new("Part")
		root.Name = "Root"
		root.Size = Vector3.one
		hidden(root)
		root.CanCollide, root.CanQuery = false, false
		root.CFrame = CFrame.identity
		root.Parent = model
		model.PrimaryPart = root
		local isRock = item.group == "rock"
		for _, mesh in item.meshes do
			local part = meshes[mesh.name]:Clone()
			part.Name = mesh.name
			part.Position = vector(mesh.middle)
			part.Anchored = true
			part.CanTouch = false
			-- A rock is its own solid shape.
			part.CanCollide, part.CanQuery = isRock, isRock
			part.Material = if isRock then Enum.Material.Rock else Enum.Material.Metal
			part.Color = if isRock then ROCK else Color3.new(1, 1, 1)
			if mesh.paint then
				looks[mesh.paint]:Clone().Parent = part
			end
			part.Parent = model
		end
		if #item.solid > 0 then
			local solid = Instance.new("Model")
			solid.Name = "Solid"
			for _, shape in item.solid do
				local part = Instance.new("Part")
				hidden(part)
				part.Material = (Enum.Material :: any)[item.material]
				part.Size = vector(shape.size)
				part.CFrame = CFrame.new(table.unpack(shape.at))
				if shape.shape == "Cylinder" then
					-- A cylinder in Roblox lies along X.
					part.Shape = Enum.PartType.Cylinder
					part.Size = Vector3.new(shape.size[2], shape.size[1], shape.size[3])
					part.CFrame *= CFrame.Angles(0, 0, math.pi / 2)
				end
				part.Parent = solid
			end
			solid.Parent = model
		end
		if #item.scrap > 0 then
			local spots = Instance.new("Folder")
			spots.Name = "ScrapSpots"
			for _, at in item.scrap do
				local mark = Instance.new("Part")
				mark.Name = "ScrapSpot"
				mark.Size = Vector3.one
				hidden(mark)
				mark.CanCollide, mark.CanQuery = false, false
				mark.Position = vector(at)
				mark.Parent = spots
			end
			spots.Parent = model
		end
		return model
	end

	-- Where a rock lies on the ground: its lowest third is in it, also where the ground is lowest under it.
	local function seated(at: CFrame, rock: Model): CFrame
		local ground = RaycastParams.new()
		ground.FilterType = Enum.RaycastFilterType.Include
		ground.FilterDescendantsInstances = { workspace.Terrain }
		local size = rock:GetExtentsSize()
		local lowest = math.huge
		for _, side in { Vector3.zero, Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis } do
			local over = at.Position + side * size * 0.35 + Vector3.yAxis * 500
			local hit = workspace:Raycast(over, Vector3.yAxis * -1000, ground)
			if hit then
				lowest = math.min(lowest, hit.Position.Y)
			end
		end
		assert(lowest < math.huge, "There is no ground under a rock")
		return at.Rotation + Vector3.new(at.X, lowest + size.Y / 6, at.Z)
	end

	local Wrecks = {}

	function Wrecks.kit(): number
		local folder = ServerStorage.ScrapyardKit.Modules
		folder:ClearAllChildren()
		for _, item in list.models do
			if item.group == "module" then
				build(item).Parent = folder
				task.wait()
			elseif item.group == "wall" then
				local old = ServerStorage.ScrapyardKit:FindFirstChild(item.name)
				if old then
					old:Destroy()
				end
				build(item).Parent = ServerStorage.ScrapyardKit
			end
		end
		return #folder:GetChildren()
	end

	function Wrecks.landmarks(yard: Model): number
		local arena = (yard :: any).Arena
		local set = arena:GetAttribute("Middle")
		local middle: Vector3 = if typeof(set) == "Vector3" then set else yard:GetPivot().Position
		local old = arena:FindFirstChild("Landmarks")
		if old then
			old:Destroy()
		end
		local folder = Instance.new("Folder")
		folder.Name = "Landmarks"
		local made: { [string]: Model } = {}
		for _, place in list.fixed do
			made[place.piece] = made[place.piece] or build(items[place.piece])
			local model = made[place.piece]:Clone()
			if place.scale then
				for _, part in model:GetChildren() do
					if part:IsA("MeshPart") then
						part.Size *= vector(place.scale)
						part.Position *= vector(place.scale)
					end
				end
			end
			local at = CFrame.new(table.unpack(place.at)) + middle
			if items[place.piece].group == "rock" then
				at = seated(at, model)
			end
			model:PivotTo(at)
			model.Parent = folder
		end
		folder.Parent = arena
		return #folder:GetChildren()
	end

	return Wrecks
end
