-- Run once in EDIT mode of the local copy, after the swap. Builds every new part on a grey cube, on each side it can go on, prints one line
-- for each, and gives _G.WeakView(n) for the camera: page n shows 12 parts.
local NAMES: { string } = { "CataclysmMortar2", "CataclysmScattergun2", "CataclysmScattergun3", "CataclysmSpiderLeg", "CataclysmSpiderLeg2", "ColossusArchSpiderLeg2", "ColossusMortar", "ColossusSpiderLeg2", "MilitaryArchSpiderLeg", "MilitaryArchSpiderLeg3", "MilitaryLauncher2", "MilitaryLauncher3", "MilitaryLeg2", "MilitaryLeg3", "MilitaryMortar", "MilitaryMortar3", "MilitaryQuadLeg", "MilitaryQuadLeg2", "MilitaryQuadLeg3", "MilitaryRailgun2", "MilitaryScattergun", "MilitaryScattergun2", "MilitaryScattergun3", "MilitarySpiderLeg", "MilitarySpiderLeg2", "MilitarySpiderLeg3", "RiotArchSpiderLeg", "RiotArchSpiderLeg2", "RiotArchSpiderLeg3", "RiotMortar2", "RiotQuadLeg2", "RiotSpiderLeg", "RiotSpiderLeg2", "RiotSpiderLeg3", "SiegeArchSpiderLeg", "SiegeArchSpiderLeg2", "SiegeArchSpiderLeg3", "SiegeLauncher2", "SiegeLauncher3", "SiegeLeg", "SiegeLeg2", "SiegeLeg3", "SiegeMortar", "SiegeMortar2", "SiegeMortar3", "SiegeQuadLeg", "SiegeQuadLeg2", "SiegeQuadLeg3", "SiegeRailgun2", "SiegeScattergun", "SiegeSpiderLeg2", "SiegeSpiderLeg3", "StreetArchSpiderLeg", "StreetArchSpiderLeg2", "StreetSpiderLeg3", "WarlordArchSpiderLeg", "WarlordArchSpiderLeg2", "WarlordArchSpiderLeg3", "WarlordLauncher2", "WarlordLauncher3", "WarlordLeg", "WarlordLeg2", "WarlordLeg3", "WarlordMortar", "WarlordMortar2", "WarlordQuadLeg2", "WarlordQuadLeg3", "WarlordRailgun", "WarlordRailgun2", "WarlordRailgun3", "WarlordScattergun", "WarlordScattergun2", "WarlordScattergun3", "WarlordSpiderLeg", "WarlordSpiderLeg2", "WarlordSpiderLeg3", "SiegeSpiderLeg", "WarlordMortar3", "ColossusLauncher", "ColossusLauncher2", "ColossusLauncher3", "ColossusRailgun", "ColossusRailgun2", "ColossusRailgun3", "ColossusScattergun", "ColossusScattergun2", "ColossusScattergun3", "ColossusMortar2", "ColossusMortar3", "ColossusLeg", "ColossusLeg2", "ColossusLeg3", "ColossusQuadLeg2", "ColossusQuadLeg3", "ColossusSpiderLeg", "ColossusSpiderLeg3", "ColossusArchSpiderLeg", "ColossusArchSpiderLeg3", "CataclysmLauncher", "CataclysmLauncher2", "CataclysmLauncher3", "CataclysmRailgun2", "CataclysmRailgun3", "CataclysmScattergun", "CataclysmMortar", "CataclysmMortar3", "CataclysmLeg", "CataclysmLeg2", "CataclysmLeg3", "CataclysmQuadLeg", "CataclysmQuadLeg2", "CataclysmQuadLeg3", "CataclysmSpiderLeg3", "CataclysmArchSpiderLeg", "CataclysmArchSpiderLeg2", "CataclysmArchSpiderLeg3", "ExtinctionLauncher", "ExtinctionLauncher2", "ExtinctionLauncher3", "ExtinctionRailgun", "ExtinctionRailgun2", "ExtinctionRailgun3", "ExtinctionScattergun", "ExtinctionScattergun2", "ExtinctionScattergun3", "ExtinctionMortar", "ExtinctionMortar2", "ExtinctionMortar3", "ExtinctionLeg2", "ExtinctionLeg3", "ExtinctionQuadLeg2", "ExtinctionQuadLeg3", "ExtinctionSpiderLeg", "ExtinctionSpiderLeg2", "ExtinctionSpiderLeg3", "ExtinctionArchSpiderLeg", "ExtinctionArchSpiderLeg2", "ExtinctionArchSpiderLeg3", "GodLauncher", "GodLauncher2", "GodLauncher3", "GodRailgun", "GodRailgun2", "GodRailgun3", "GodScattergun2", "GodScattergun3", "GodMortar", "GodMortar2", "GodMortar3", "GodLeg", "GodLeg2", "GodLeg3", "GodQuadLeg", "GodSpiderLeg", "GodSpiderLeg2", "GodArchSpiderLeg2", "ForbiddenLauncher", "ForbiddenLauncher2", "ForbiddenLauncher3", "ForbiddenRailgun2", "ForbiddenRailgun3", "ForbiddenScattergun", "ForbiddenScattergun3", "ForbiddenMortar", "ForbiddenMortar2", "ForbiddenMortar3", "ForbiddenLeg", "ForbiddenLeg2", "ForbiddenLeg3", "ForbiddenQuadLeg", "ForbiddenQuadLeg2", "ForbiddenQuadLeg3", "ForbiddenSpiderLeg", "ForbiddenSpiderLeg3", "ForbiddenArchSpiderLeg", "ForbiddenArchSpiderLeg2", "ForbiddenArchSpiderLeg3", "ExtinctionQuadLeg", "GodQuadLeg2", "GodQuadLeg3", "GodSpiderLeg3", "GodArchSpiderLeg3", "ForbiddenScattergun2", "CataclysmSkateLeg", "ColossusQuadLeg", "ColossusSkateLeg", "ExtinctionDrone", "ExtinctionFist", "ForbiddenBlink2", "ForbiddenEmp2", "ForbiddenRamPlate2", "ForbiddenShield2", "ForbiddenSpiderLeg2", "ForbiddenThruster2", "ForbiddenWheel2", "GodArchSpiderLeg", "GodFist", "GodShield", "MilitaryEmp", "RiotEmp", "RiotShield", "SalvageRepairBeam", "SalvageSeeker", "SiegeEmp", "StreetEmp", "WarlordLauncher", "WarlordReverseLeg", "WarlordReverseLeg2", "WarlordSkateLeg" }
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
	local center = CFrame.new(page * 1500 + (k % 4) * STEP, 12900 - (k // 4) * STEP, 0)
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
	local middle = Vector3.new((n - 1) * 1500 + 1.5 * STEP, 12900 - STEP, 0)
	local camera = workspace.CurrentCamera
	camera.CameraType, camera.FieldOfView = Enum.CameraType.Scriptable, 50
	camera.CFrame = CFrame.lookAt(middle + Vector3.new(-90, 70, if side == "back" then 520 else -520), middle)
end
print(`WEAK grid is ready, {(#NAMES - 1) // PER + 1} pages`)
