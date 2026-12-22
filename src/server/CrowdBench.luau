--!strict
-- MEASUREMENT BRANCH ONLY, never merged. Walks 32 mechs close together through a list of setups, one after the other.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local BodyBench = require(ReplicatedStorage.Shared.BodyBench)
local Chassis = require(ReplicatedStorage.Shared.Chassis)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Collisions = require(script.Parent.Collisions)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)

local CrowdBench = {}

local COUNT, COLUMNS, GAP = 32, 8, 150
local PAD = CFrame.new(0, 3000, 0)
local SETTLE, SAMPLE = 14, 10

type Setup = { name: string, kind: string, parts: number, mixed: boolean?, textures: string?, models: string? }
local SETUPS: { Setup } = {
	{ name = "empty", kind = "cubes", parts = 0 },
	{ name = "armed A, plain", kind = "armed", parts = 400 },
	{ name = "armed A, blocks textured", kind = "armed", parts = 400, textures = "visible" },
	{
		name = "armed A, blocks and parts with textures",
		kind = "armed",
		parts = 400,
		textures = "visible",
		models = "texture",
	},
	{
		name = "armed A, blocks with textures, parts with materials",
		kind = "armed",
		parts = 400,
		textures = "visible",
		models = "material",
	},
	{ name = "mostly shapes B, plain", kind = "mostly shapes", parts = 400 },
	{
		name = "mostly shapes B, all with textures",
		kind = "mostly shapes",
		parts = 400,
		textures = "visible",
		models = "texture",
	},
}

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
			if not mech.Parent then
				continue
			end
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
		-- One mech from the new pieces, standing still, to look at.
		local show = MechAssembly.create(BodyBench.show(), PAD * CFrame.new(0, 0, 700))
		show.Name = "ShowMech"
		show.Parent = folder
		assert(show.PrimaryPart).Anchored = true
		for at, kind in Chassis.KINDS do
			local body = MechAssembly.create(BodyBench.kind(kind.name), PAD * CFrame.new((at - 2.5) * 180, 0, 900))
			body.Name = `Show{kind.name}`
			body.Parent = folder
			assert(body.PrimaryPart).Anchored = true
		end
		for round = 1, 2 do
			for at = 1, #SETUPS do
				-- The second round goes backward, so a slow drift doesn't favor one setup.
				local now = SETUPS[if round == 1 then at else #SETUPS + 1 - at]
				task.wait(1)
				local made: { Model } = {}
				workspace:SetAttribute("TextureTest", now.textures or "")
				workspace:SetAttribute("TextureName", "mixed")
				workspace:SetAttribute("TextureParts", now.models or "")
				if now.parts > 0 then
					local build = BodyBench.build(now.kind, now.parts)
					if now.mixed then
						build = BodyBench.mixed(build)
					end
					for index = 1, COUNT do
						local column, row = (index - 1) % COLUMNS, (index - 1) // COLUMNS
						local spot = CFrame.new((column - (COLUMNS - 1) / 2) * GAP, 0, (row - 1.5) * GAP)
						local mech = MechAssembly.create(build, PAD * spot)
						mech.Name = `Extra{index}`
						mech:SetAttribute("Armed", true)
						MechHealth.add(mech, build, function() end)
						Collisions.add(mech)
						mech.Parent = folder
						assert(mech.PrimaryPart):SetNetworkOwner(nil)
						table.insert(made, mech)
						task.wait()
					end
				end
				walkers = made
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
