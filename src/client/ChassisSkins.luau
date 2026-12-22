--!strict
-- Draws the plain cubes of other mechs as a few big boxes on this player's device, because hundreds of cubes on each of
-- 32 mechs cost too much. The cubes stay where they are and still get hit. The player's own mech keeps its cubes, so
-- ClearAim can fade the ones in the way. Cubes with a model of their own are left alone.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ChassisBoxes = require(Shared:WaitForChild("ChassisBoxes"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))

local ChassisSkins = {}

local CUBE = "JunkCube"
-- Seconds between two looks for mechs that changed, so a burst of hits only costs one redraw.
local TICK = 0.1
-- The most time to spend on redraws in one frame, in seconds.
local BUDGET = 0.004

local function isCube(item: Instance): boolean
	return item.Name == CUBE and item:IsA("BasePart")
end

local function draw(mech: Model, root: BasePart)
	local old = mech:FindFirstChild("ChassisSkin")
	local blocks: { BasePart } = {}
	local cubes: { ChassisBoxes.Cube } = {}
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") and isCube(block) and not block:FindFirstChild("Skin") then
			local at = root.CFrame:PointToObjectSpace(block.Position)
			table.insert(blocks, block)
			table.insert(cubes, {
				cell = MechLayout.cellAt({ x = at.X, y = at.Y, z = at.Z }),
				look = `{block.Color:ToHex()} {block.Material.Name}`,
			})
		end
	end
	local skin = Instance.new("Folder")
	skin.Name = "ChassisSkin"
	for _, box in ChassisBoxes.of(cubes) do
		local first = blocks[box.members[1]]
		if #box.members == 1 then
			first.Transparency = 0
			continue
		end
		local low, high = MechLayout.cellMiddle(box.low), MechLayout.cellMiddle(box.high)
		local from, to = Vector3.new(low.x, low.y, low.z), Vector3.new(high.x, high.y, high.z)
		local piece = Instance.new("Part")
		piece.Name = "Chassis"
		piece.Size = to - from + Vector3.one * MechLayout.CELL
		piece.CFrame = root.CFrame * CFrame.new((from + to) / 2)
		piece.Color = first.Color
		piece.Material = first.Material
		piece.Massless = true
		piece.CanCollide = false
		piece.CanTouch = false
		piece.CanQuery = false
		local hold = Instance.new("WeldConstraint")
		hold.Part0 = root
		hold.Part1 = piece
		hold.Parent = piece
		piece.Parent = skin
		for _, index in box.members do
			blocks[index].Transparency = 1
		end
	end
	skin.Parent = mech
	if old then
		old:Destroy()
	end
end

function ChassisSkins.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local own = tostring(Players.LocalPlayer.UserId)
	-- The mechs whose cubes changed since they were drawn.
	local changed: { [Model]: boolean } = {}
	local function watch(mech: Instance)
		if not mech:IsA("Model") or mech.Name == own or workspace:GetAttribute("CrowdSkins") == false then
			return
		end
		mech.ChildAdded:Connect(function(item)
			if isCube(item) then
				changed[mech] = true
			end
		end)
		mech.ChildRemoved:Connect(function(item)
			if item:IsA("BasePart") and isCube(item) and not item:FindFirstChild("Skin") then
				-- It broke off, or the whole mech is leaving, so it is on its own again.
				item.Transparency = 0
				changed[mech] = true
			end
		end)
		changed[mech] = true
	end
	mechs.ChildAdded:Connect(watch)
	mechs.ChildRemoved:Connect(function(mech)
		if mech:IsA("Model") then
			changed[mech] = nil
		end
	end)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
	while true do
		task.wait(TICK)
		local stopAt = os.clock() + BUDGET
		for mech in table.clone(changed) do
			local root = mech.PrimaryPart
			if root and mech.Parent == mechs then
				changed[mech] = nil
				draw(mech, root)
			end
			if os.clock() >= stopAt then
				break
			end
		end
	end
end

return ChassisSkins
