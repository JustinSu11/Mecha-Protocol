-- Run once in EDIT mode of the local copy, after both packages built their models. Builds 36 mounted weapons on grey cubes, each on the
-- right, the left and the roof, prints one line for each, and gives _G.LeftView(kind, isHigh, view) for the camera.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local PartBlock = require(Shared.PartBlock)
local MechLayout = require(Shared.MechLayout)
local GRADES = { "Junk", "Salvage", "Street", "Riot", "Military", "Siege", "Warlord", "Colossus", "Cataclysm", "Extinction", "God", "Forbidden" }
local KINDS = { "Missile", "Seeker", "RepairBeam" }
local old = workspace:FindFirstChild("LeftGrid")
if old then
	old:Destroy()
end
local grid = Instance.new("Folder")
grid.Name, grid.Parent = "LeftGrid", workspace
local middles = {}

local function frameOn(id, side)
	for snap = 1, 6 do
		for turn = 0, 3 do
			local placed = MechLayout.place({ { id = "JunkFrame" }, { id = id, parent = 1, snap = snap, turn = turn } })
			local spot = placed[2]
			local p = spot.position
			local at = if p.x > 1 and math.abs(p.y) < 1 then "right" elseif p.x < -1 and math.abs(p.y) < 1 then "left" elseif p.y > 1 then "roof" else "other"
			if at == side and spot.back.z > 0.9 then
				return PartBlock.frame(spot)
			end
		end
	end
	error(`{id} doesn't fit on the {side}`)
end

for k, kind in KINDS do
	for g, grade in GRADES do
		local id = grade .. kind
		local isHigh = g > 6
		local column, row = (g - 1) % 6 % 3, (g - 1) % 6 // 3
		local center = CFrame.new(k * 1000 + (if isHigh then 400 else 0) + column * 62, 600 - row * 52, 0)
		middles[`{kind}{isHigh}`] = CFrame.new(k * 1000 + (if isHigh then 400 else 0) + 62, 574, 0)
		local cube = Instance.new("Part")
		cube.Size, cube.CFrame, cube.Anchored = Vector3.new(20, 20, 20), center, true
		cube.Color, cube.Material, cube.Parent = Color3.fromRGB(120, 124, 130), Enum.Material.Metal, grid
		for _, side in { "right", "left", "roof" } do
			local block = PartBlock.create(id, 2, center * frameOn(id, side))
			block.Anchored, block.Parent = true, grid
			local skin = block:FindFirstChild("Skin")
			if not skin then
				print("LEFT", id, side, "HAS NO MODEL")
				continue
			end
			-- How far the closest point of the model's meshes is from the cube, in studs.
			local axis = if side == "right" then Vector3.xAxis elseif side == "left" then -Vector3.xAxis else Vector3.yAxis
			local closest = math.huge
			for _, item in skin:GetDescendants() do
				if item:IsA("MeshPart") and item ~= skin.PrimaryPart then
					local half = item.Size / 2
					local reach = math.abs(item.CFrame.RightVector:Dot(axis)) * half.X + math.abs(item.CFrame.UpVector:Dot(axis)) * half.Y + math.abs(item.CFrame.LookVector:Dot(axis)) * half.Z
					closest = math.min(closest, (item.Position - center.Position):Dot(axis) - reach - 10)
				end
			end
			local up = skin.PrimaryPart.CFrame.UpVector.Y
			print("LEFT", id, side, string.format("up %.2f gap %.2f moved %s model %s", up, closest, tostring(block:GetAttribute("Gap")), tostring(skin:GetAttribute("Model"))))
		end
	end
end

-- view: "front" looks at the front of the mechs, "left" at their left side from a little above.
_G.LeftView = function(kind, isHigh, view)
	local middle = middles[`{kind}{isHigh}`].Position
	local from = if view == "front" then Vector3.new(0, 6, -165) else Vector3.new(-120, 45, -110)
	workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
	workspace.CurrentCamera.FieldOfView = 50
	workspace.CurrentCamera.CFrame = CFrame.lookAt(middle + from, middle)
end
print("LEFT grid is ready")
