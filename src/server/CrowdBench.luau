--!strict
-- MEASUREMENT BRANCH ONLY, never merged. Walks 32 mechs close together through a list of setups, one after the other.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local BotBuilds = require(script.Parent.BotBuilds)
local MechAssembly = require(script.Parent.MechAssembly)

local CrowdBench = {}

local COUNT, COLUMNS, GAP = 32, 8, 150
local PAD = CFrame.new(0, 3000, 0)
local SETTLE, SAMPLE = 14, 10

-- What the tanks show: "none" takes the moving belts off, "belts" drives with them, "still" stands with them.
type Setup = { name: string, kind: string }
local SETUPS: { Setup } = {
	{ name = "empty", kind = "" },
	{ name = "tanks without belts", kind = "none" },
	{ name = "tanks with belts", kind = "belts" },
	{ name = "tanks with belts, standing", kind = "still" },
}
local GRADES = {
	"Junk",
	"Salvage",
	"Street",
	"Riot",
	"Military",
	"Siege",
	"Warlord",
	"Colossus",
	"Cataclysm",
	"Extinction",
	"Forbidden",
	"God",
}

-- The bots' tank, with the tracks of one grade.
local function tank(grade: string): BuildRules.Build
	for _, build in BotBuilds.list do
		local copy, isTank = table.clone(build), false
		for index, placed in copy do
			if placed.id == "JunkTrack" then
				local own = table.clone(placed)
				own.id = `{grade}Track`
				copy[index] = own
				isTank = true
			end
		end
		if isTank then
			return copy :: any
		end
	end
	error("no tank")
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
				task.wait(1)
				local made: { Model } = {}
				if now.kind ~= "" then
					for index = 1, COUNT do
						local column, row = (index - 1) % COLUMNS, (index - 1) // COLUMNS
						local spot = CFrame.new((column - (COLUMNS - 1) / 2) * GAP, 0, (row - 1.5) * GAP)
						local mech = MechAssembly.create(tank(GRADES[(index - 1) % #GRADES + 1]), PAD * spot)
						mech.Name = `Extra{index}`
						for _, item in mech:GetDescendants() do
							if now.kind == "none" and item:GetAttribute("Belt") then
								item:Destroy()
							end
						end
						mech.Parent = folder
						assert(mech.PrimaryPart):SetNetworkOwner(nil)
						table.insert(made, mech)
						task.wait()
					end
				end
				if now.kind ~= "still" then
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
