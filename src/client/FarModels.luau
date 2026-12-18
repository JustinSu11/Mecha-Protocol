--!strict
-- Shows a lighter version of big map pieces, such as hangar docks, while they are far away. This is for looks on this
-- player's device. A piece has the tag `FarModel`, a folder `Near` and a folder `Far`. Everything outside those two
-- always shows.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Detail = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Detail"))

local FarModels = {}

local TAG = "FarModel"
local CHECK_EVERY = 0.25

-- `points` are what the distance is measured to. `far` is nothing until the first check.
type Watch = { points: { [PVInstance]: boolean }, far: boolean?, connections: { RBXScriptConnection } }

local watches: { [Model]: Watch } = {}

-- Pieces stay where they are and only turn invisible, so none gets lost when the map around them unloads.
local function showPiece(model: Model, item: Instance, far: boolean)
	if not item:IsA("BasePart") then
		return
	end
	local nearFolder, farFolder = model:FindFirstChild("Near"), model:FindFirstChild("Far")
	if nearFolder and item:IsDescendantOf(nearFolder) then
		item.LocalTransparencyModifier = if far then 1 else 0
	elseif farFolder and item:IsDescendantOf(farFolder) then
		item.LocalTransparencyModifier = if far then 0 else 1
	end
end

local function add(model: Instance)
	if not model:IsA("Model") or watches[model] then
		return
	end
	local watch: Watch = { points = {}, far = nil, connections = {} }
	watches[model] = watch
	local function found(item: Instance)
		if item:IsA("PVInstance") and item:GetAttribute("DetailPoint") == true then
			watch.points[item] = true
		end
		if watch.far ~= nil then
			showPiece(model, item, watch.far)
		end
	end
	for _, item in model:GetDescendants() do
		found(item)
	end
	table.insert(watch.connections, model.DescendantAdded:Connect(found))
	local leaving = model.DescendantRemoving:Connect(function(item)
		if item:IsA("PVInstance") then
			watch.points[item] = nil
		end
	end)
	table.insert(watch.connections, leaving)
end

local function remove(model: Instance)
	local watch = if model:IsA("Model") then watches[model] else nil
	if watch and model:IsA("Model") then
		watches[model] = nil
		for _, connection in watch.connections do
			connection:Disconnect()
		end
	end
end

local function distanceTo(model: Model, watch: Watch, eye: Vector3): number
	if next(watch.points) == nil then
		return (model:GetPivot().Position - eye).Magnitude
	end
	local nearest = math.huge
	for point in watch.points do
		nearest = math.min(nearest, (point:GetPivot().Position - eye).Magnitude)
	end
	return nearest
end

function FarModels.start()
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(remove)
	for _, model in CollectionService:GetTagged(TAG) do
		add(model)
	end
	while true do
		local camera = workspace.CurrentCamera
		for model, watch in if camera then watches else {} do
			local distance = distanceTo(model, watch, camera.CFrame.Position)
			local far = Detail.isFar(
				distance,
				watch.far == true,
				model:GetAttribute("FarFrom"),
				model:GetAttribute("NearWithin")
			)
			if far ~= watch.far then
				watch.far = far
				for _, item in model:GetDescendants() do
					showPiece(model, item, far)
				end
			end
		end
		task.wait(CHECK_EVERY)
	end
end

return FarModels
