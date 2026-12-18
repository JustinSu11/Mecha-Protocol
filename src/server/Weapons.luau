--!strict
-- Fires a mech's ranged weapons. The server picks what is hit; a player only says where they aim.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Parts = require(ReplicatedStorage.Shared.Parts)
local MechHealth = require(script.Parent.MechHealth)

local Weapons = {}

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
	-- Other players' devices turn this mech's guns toward it.
	mech:SetAttribute("AimAt", target)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		local gun = part and part.gun
		if not gun or not block:IsA("BasePart") or now < readyAt(block) then
			continue
		end
		local reach = block:GetAttribute("Reach")
		local path = target - block.Position
		if path.Magnitude < 1 or typeof(reach) ~= "number" then
			continue
		end
		if path.Unit:Dot(block.CFrame.LookVector) < math.cos(math.rad(reach)) then
			continue
		end
		-- The end of the barrel once the gun has turned toward the target.
		local muzzle = block.Position + path.Unit * block.Size.Z / 2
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
