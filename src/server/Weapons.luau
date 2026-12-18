--!strict
-- Fires a mech's ranged weapons. The server picks what is hit; a player only says where they aim.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Parts = require(ReplicatedStorage.Shared.Parts)
local MechHealth = require(script.Parent.MechHealth)

local Weapons = {}

-- A weapon can aim this far away from straight ahead, as the cosine of 45 degrees.
local AIM_CONE = math.cos(math.rad(45))

local function readyAt(block: BasePart): number
	local at = block:GetAttribute("ReadyAt")
	return if typeof(at) == "number" then at else 0
end

-- Fires every loaded weapon that can reach toward `target`. Returns each shot's start and end.
-- A mech can only fire while the server has set its Armed attribute.
function Weapons.fire(mech: Model, target: Vector3): { { Vector3 } }
	local shots: { { Vector3 } } = {}
	if mech:GetAttribute("Armed") ~= true then
		return shots
	end
	local now = os.clock()
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		local gun = part and part.gun
		if not gun or not block:IsA("BasePart") or now < readyAt(block) then
			continue
		end
		local muzzle = block.CFrame * Vector3.new(0, 0, -block.Size.Z / 2)
		local path = target - muzzle
		if path.Magnitude < 1 or path.Unit:Dot(block.CFrame.LookVector) < AIM_CONE then
			continue
		end
		block:SetAttribute("ReadyAt", now + gun.cooldown)
		local ray = path.Unit * gun.range
		local result = workspace:Raycast(muzzle, ray, params)
		table.insert(shots, { muzzle, if result then result.Position else muzzle + ray })
		if result then
			MechHealth.hit(result.Instance, gun.damage, mech)
		end
	end
	return shots
end

return Weapons
