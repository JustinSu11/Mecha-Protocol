--!strict
-- MEASUREMENT BRANCH ONLY, never merged. Walks 32 mechs close together through a list of setups, one after the other.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ChassisBoxes = require(ReplicatedStorage.Shared.ChassisBoxes)
local LoadTestBuild = require(ReplicatedStorage.Shared.LoadTestBuild)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local MechAssembly = require(script.Parent.MechAssembly)

local CrowdBench = {}

local COUNT, COLUMNS, GAP = 32, 8, 150
local PAD = CFrame.new(0, 3000, 0)
local SETTLE, SAMPLE = 14, 10

type Setup = { name: string, parts: number, skins: boolean, merged: boolean, still: boolean }
local function setup(name: string, parts: number, how: string?): Setup
	return { name = name, parts = parts, skins = how == "skins", merged = how == "merged", still = how == "still" }
end
-- 400 plain comes back at the end, to see whether the numbers drift.
local SETUPS = {
	setup("empty", 0),
	setup("400 plain", 400),
	setup("400 skins", 400, "skins"),
	setup("400 merged hit blocks", 400, "merged"),
	setup("400 standing still", 400, "still"),
	setup("300 plain", 300),
	setup("200 plain", 200),
	setup("200 skins", 200, "skins"),
	setup("150 plain", 150),
	setup("100 plain", 100),
	setup("400 skins again", 400, "skins"),
	setup("400 plain again", 400),
}

-- One block for each box of cubes in place of the cubes themselves, to see what fewer parts would gain.
local function merge(mech: Model)
	local root = assert(mech.PrimaryPart)
	local blocks: { BasePart } = {}
	local cubes: { ChassisBoxes.Cube } = {}
	for _, block in mech:GetChildren() do
		if block.Name == "JunkCube" and block:IsA("BasePart") then
			local at = root.CFrame:PointToObjectSpace(block.Position)
			table.insert(blocks, block)
			table.insert(cubes, { cell = MechLayout.cellAt({ x = at.X, y = at.Y, z = at.Z }), look = "" })
		end
	end
	for _, box in ChassisBoxes.of(cubes) do
		local low, high = MechLayout.cellMiddle(box.low), MechLayout.cellMiddle(box.high)
		local from, to = Vector3.new(low.x, low.y, low.z), Vector3.new(high.x, high.y, high.z)
		local whole = blocks[box.members[1]]:Clone()
		for _, item in whole:GetChildren() do
			item:Destroy()
		end
		whole.Size = to - from + Vector3.one * MechLayout.CELL
		whole.CFrame = root.CFrame * CFrame.new((from + to) / 2)
		local hold = Instance.new("WeldConstraint")
		hold.Part0 = root
		hold.Part1 = whole
		hold.Parent = whole
		whole.Parent = mech
	end
	for _, block in blocks do
		block:Destroy()
	end
end

function CrowdBench.start(folder: Folder)
	local pad = Instance.new("Part")
	pad.Name = "CrowdPad"
	pad.Anchored = true
	pad.Size = Vector3.new(2000, 20, 2000)
	pad.CFrame = PAD * CFrame.new(0, -10, 0)
	pad.Parent = workspace
	local walkers: { Model } = {}
	RunService.PreSimulation:Connect(function(seconds)
		local angle = os.clock()
		for _, mech in walkers do
			MechDrive.step(mech, Vector3.new(math.cos(angle), 0, math.sin(angle)), seconds, false)
		end
	end)
	task.spawn(function()
		-- The player's mech comes along, so the crowd streams in.
		local own: Model? = nil
		while not own do
			task.wait(1)
			for _, mech in folder:GetChildren() do
				if tonumber(mech.Name) and mech:IsA("Model") then
					own = mech
				end
			end
		end
		task.wait(3)
		assert(own):PivotTo(PAD * CFrame.new(0, 80, 420))
		for round = 1, 2 do
			for at = 1, #SETUPS do
				-- The second round goes backward, so a slow drift doesn't favor one setup.
				local now = SETUPS[if round == 1 then at else #SETUPS + 1 - at]
				workspace:SetAttribute("CrowdSkins", now.skins)
				task.wait(1)
				local made: { Model } = {}
				if now.parts > 0 then
					local build = LoadTestBuild(now.parts)
					for index = 1, COUNT do
						local column, row = (index - 1) % COLUMNS, (index - 1) // COLUMNS
						local spot = CFrame.new((column - (COLUMNS - 1) / 2) * GAP, 0, (row - 1.5) * GAP)
						local mech = MechAssembly.create(build, PAD * spot)
						mech.Name = `Extra{index}`
						if now.merged then
							merge(mech)
						end
						mech.Parent = folder
						assert(mech.PrimaryPart):SetNetworkOwner(nil)
						table.insert(made, mech)
						task.wait()
					end
				end
				if not now.still then
					walkers = made
				end
				task.wait(SETTLE)
				workspace:SetAttribute("CrowdMeasure", `{round} {now.name}`)
				task.wait(SAMPLE + 1)
				workspace:SetAttribute("CrowdMeasure", nil)
				walkers = {}
				for _, mech in made do
					mech:Destroy()
				end
				task.wait(2)
			end
		end
		workspace:SetAttribute("CrowdMeasure", "done")
	end)
end

return CrowdBench
