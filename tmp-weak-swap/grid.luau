-- Run once in EDIT mode of the local copy, after the swap. Builds every new part on a grey cube, on each side it can go on, prints one line
-- for each, and gives _G.WeakView(n) for the camera: page n shows 12 parts.
local NAMES: { string } = { "JunkLauncher", "JunkLauncher2", "JunkLauncher3", "JunkRailgun", "JunkRailgun2", "JunkRailgun3", "JunkScattergun", "JunkScattergun2", "JunkScattergun3", "JunkMortar", "JunkMortar2", "JunkMortar3", "JunkLeg", "JunkLeg2", "JunkLeg3", "JunkQuadLeg", "JunkQuadLeg2", "JunkQuadLeg3", "JunkSpiderLeg", "JunkSpiderLeg2", "JunkSpiderLeg3", "JunkArchSpiderLeg", "JunkArchSpiderLeg2", "JunkArchSpiderLeg3", "SalvageLauncher", "SalvageLauncher2", "SalvageLauncher3", "SalvageRailgun", "SalvageRailgun2", "SalvageRailgun3", "SalvageScattergun", "SalvageScattergun2", "SalvageScattergun3", "SalvageMortar", "SalvageMortar2", "SalvageMortar3", "SalvageLeg", "SalvageLeg2", "SalvageLeg3", "SalvageQuadLeg", "SalvageQuadLeg2", "SalvageQuadLeg3", "SalvageSpiderLeg", "SalvageSpiderLeg2", "SalvageSpiderLeg3", "SalvageArchSpiderLeg", "SalvageArchSpiderLeg2", "SalvageArchSpiderLeg3", "StreetLauncher", "StreetLauncher2", "StreetLauncher3", "StreetRailgun", "StreetRailgun2", "StreetRailgun3", "StreetScattergun", "StreetScattergun2", "StreetScattergun3", "StreetMortar", "StreetMortar2", "StreetMortar3", "StreetLeg", "StreetLeg2", "StreetLeg3", "StreetQuadLeg", "StreetQuadLeg2", "StreetQuadLeg3", "StreetSpiderLeg", "StreetSpiderLeg2", "StreetArchSpiderLeg3", "RiotLauncher", "RiotLauncher2", "RiotLauncher3", "RiotRailgun", "RiotRailgun2", "RiotRailgun3", "RiotScattergun", "RiotScattergun2", "RiotScattergun3", "RiotMortar", "RiotMortar3", "RiotLeg", "RiotLeg2", "RiotLeg3", "RiotQuadLeg", "RiotQuadLeg3", "MilitaryLauncher", "MilitaryRailgun", "MilitaryRailgun3", "MilitaryMortar2", "MilitaryLeg", "MilitaryArchSpiderLeg2", "SiegeLauncher", "SiegeRailgun", "SiegeRailgun3", "SiegeScattergun2", "SiegeScattergun3", "WarlordQuadLeg", "CataclysmRailgun", "ExtinctionLeg", "GodScattergun" }
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local PartBlock = require(Shared.PartBlock)
local MechLayout = require(Shared.MechLayout)
local Parts = require(Shared.Parts)
local old = workspace:FindFirstChild("WeakGrid")
if old then
	old:Destroy()
end
local grid = Instance.new("Folder")
grid.Name, grid.Parent = "WeakGrid", workspace
local STEP, PER = 150, 12

local function frames(id)
	local found = {}
	local isGun = Parts.list[id].gun ~= nil
	for snap = 1, 6 do
		for turn = 0, 3 do
			local ok, placed = pcall(MechLayout.place, { { id = "JunkFrame" }, { id = id, parent = 1, snap = snap, turn = turn } })
			local spot = ok and placed[2]
			if spot then
				local p = spot.position
				local at = if p.x > 1 and math.abs(p.y) < 1 and math.abs(p.z) < 6 then "right" elseif p.x < -1 and math.abs(p.y) < 1 and math.abs(p.z) < 6 then "left" elseif p.y > 1 then "roof" elseif p.y < -1 then "bottom" else nil
				if at and not found[at] and (not isGun or spot.back.z > 0.9) then
					found[at] = PartBlock.frame(spot)
				end
			end
		end
	end
	return found
end

for n, id in NAMES do
	local page, k = (n - 1) // PER, (n - 1) % PER
	local center = CFrame.new(page * 1500 + (k % 4) * STEP, 900 - (k // 4) * STEP, 0)
	local cube = Instance.new("Part")
	cube.Size, cube.CFrame, cube.Anchored = Vector3.new(10, 10, 10), center, true
	cube.Color, cube.Material, cube.Parent = Color3.fromRGB(120, 124, 130), Enum.Material.Metal, grid
	for side, frame in frames(id) do
		local ok, block = pcall(PartBlock.create, id, 2, center * frame)
		if not ok then
			print("WEAK", id, side, "FAILED", block)
			continue
		end
		block.Anchored, block.Parent = true, grid
		local skin = block:FindFirstChild("Skin")
		if not skin then
			print("WEAK", id, side, "HAS NO MODEL")
			continue
		end
		local axis = if side == "right" then Vector3.xAxis elseif side == "left" then -Vector3.xAxis elseif side == "roof" then Vector3.yAxis else -Vector3.yAxis
		local closest = math.huge
		for _, item in skin:GetDescendants() do
			if item:IsA("MeshPart") then
				local half = item.Size / 2
				local reach = math.abs(item.CFrame.RightVector:Dot(axis)) * half.X + math.abs(item.CFrame.UpVector:Dot(axis)) * half.Y + math.abs(item.CFrame.LookVector:Dot(axis)) * half.Z
				closest = math.min(closest, (item.Position - center.Position):Dot(axis) - reach - 5)
			end
		end
		local up = skin.PrimaryPart.CFrame.UpVector.Y
		print("WEAK", id, side, string.format("up %.2f gap %.2f model %s", up, closest, tostring(skin:GetAttribute("Model"))))
	end
end
-- side: "front" (default) or "back".
_G.WeakView = function(n, side)
	local middle = Vector3.new((n - 1) * 1500 + 1.5 * STEP, 900 - STEP, 0)
	local camera = workspace.CurrentCamera
	camera.CameraType, camera.FieldOfView = Enum.CameraType.Scriptable, 50
	camera.CFrame = CFrame.lookAt(middle + Vector3.new(-90, 70, if side == "back" then 520 else -520), middle)
end
print(`WEAK grid is ready, {(#NAMES - 1) // PER + 1} pages`)
