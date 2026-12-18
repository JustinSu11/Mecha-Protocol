--!strict
-- Connects the damage rules to mechs in the world: parts fall off, the mech slows down, and it explodes.
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Damage = require(ReplicatedStorage.Shared.Damage)
local MechStats = require(ReplicatedStorage.Shared.MechStats)

local MechHealth = {}

type Entry = { state: Damage.State, blocks: { BasePart }, exploded: () -> () }

-- Seconds that broken parts stay on the ground.
local WRECK_TIME = 6

local entries: { [Model]: Entry } = {}

-- Call once for every assembled mech that can be damaged. `exploded` runs after it is gone.
function MechHealth.add(mech: Model, build: BuildRules.Build, exploded: () -> ())
	local blocks: { BasePart } = {}
	for _, block in mech:GetChildren() do
		local index = block:GetAttribute("Index")
		if block:IsA("BasePart") and typeof(index) == "number" then
			blocks[index] = block
		end
	end
	entries[mech] = { state = Damage.new(build), blocks = blocks, exploded = exploded }
	mech.Destroying:Once(function()
		entries[mech] = nil
	end)
end

local function breakOff(block: BasePart)
	local joint = block:FindFirstChildOfClass("WeldConstraint")
	if joint then
		joint:Destroy()
	end
	block.Massless = false
	block.CanQuery = false
	block.CollisionGroup = "Wrecks"
	block:SetAttribute("Index", nil)
	block.Parent = workspace
	Debris:AddItem(block, WRECK_TIME)
end

-- Damages whatever was hit. Anything that isn't a part of a living mech is ignored.
function MechHealth.hit(target: Instance, amount: number)
	local mech = target.Parent
	local index = target:GetAttribute("Index")
	if not mech or not mech:IsA("Model") or typeof(index) ~= "number" then
		return
	end
	local entry = entries[mech]
	if not entry then
		return
	end
	local state = entry.state
	local result = Damage.hit(state, index, amount)
	for _, lost in result.lost do
		breakOff(entry.blocks[lost])
	end
	if result.exploded then
		entries[mech] = nil
		local blast = Instance.new("Explosion")
		blast.Position = mech:GetPivot().Position
		blast.BlastRadius = 60
		-- For show only. Nearby mechs take no damage.
		blast.BlastPressure = 0
		blast.DestroyJointRadiusPercent = 0
		blast.Parent = workspace
		mech:Destroy()
		-- It may wait, and the shot that did this still has work to do.
		task.spawn(entry.exploded)
	elseif #result.lost > 0 then
		local stats = MechStats.of(state.build, state.attached)
		mech:SetAttribute("Speed", stats.speed)
		mech:SetAttribute("Height", stats.height)
		local face = mech.PrimaryPart and mech.PrimaryPart:FindFirstChild("Face")
		if face and face:IsA("AlignOrientation") then
			face.MaxAngularVelocity = math.max(stats.turnRate, 0.1)
		end
	end
end

return MechHealth
