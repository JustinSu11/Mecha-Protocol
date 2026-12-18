--!strict
-- Fires a mech's ranged weapons. The server picks what is hit; a player only says where they aim.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Barrel = require(ReplicatedStorage.Shared.Barrel)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Passives = require(ReplicatedStorage.Shared.Passives)
local MechHealth = require(script.Parent.MechHealth)
local Practice = require(script.Parent.Practice)

local Weapons = {}

-- When each mech last fired any weapon.
local firedAt: { [Model]: number } = {}
-- When each mech last had its trigger held. Its pilot lowers their arms a little later.
local triggeredAt: { [Model]: number } = {}
local ARMS_UP_FOR = 2

local function readyAt(block: BasePart): number
	local at = block:GetAttribute("ReadyAt")
	return if typeof(at) == "number" then at else 0
end

-- What a mech is aiming at, if it held the trigger in the last few seconds.
function Weapons.aimOf(mech: Model): Vector3?
	local at, target = triggeredAt[mech], mech:GetAttribute("AimAt")
	return if at and os.clock() - at < ARMS_UP_FOR and typeof(target) == "Vector3" then target else nil
end

-- Fires every loaded weapon that can aim at `target`, and throws punches at mechs in reach. Returns the shots.
-- A mech can only fire while the server has set its Armed attribute.
function Weapons.fire(mech: Model, target: Vector3): { Barrel.Shot }
	local shots: { Barrel.Shot } = {}
	if mech:GetAttribute("Armed") ~= true then
		return shots
	end
	local now = os.clock()
	-- Other players' devices turn this mech's guns toward it.
	mech:SetAttribute("AimAt", target)
	if not triggeredAt[mech] then
		mech.Destroying:Once(function()
			firedAt[mech], triggeredAt[mech] = nil, nil
		end)
	end
	triggeredAt[mech] = now
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local last = firedAt[mech]
	-- Only one shot gets it, however many cannons fire at once.
	local firstCannon = Passives.overpressure(last and now - last)
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		local gun = part and part.gun
		if not gun or not block:IsA("BasePart") or now < readyAt(block) then
			continue
		end
		local muzzle = Barrel.muzzle(mech, block, target)
		-- A punch starts from inside the fist, so it also lands on a mech that the fist already touches.
		local from = if gun.punch then block.Position else muzzle
		local ray = from and Practice.limit(mech, from, (target - block.Position).Unit * gun.range)
		if not muzzle or not from or not ray then
			continue
		end
		local result = workspace:Raycast(from, ray, params)
		if gun.punch and not (result and result.Instance:GetAttribute("Index")) then
			continue
		end
		block:SetAttribute("ReadyAt", now + gun.cooldown)
		if gun.punch then
			local punches = mech:GetAttribute("Punches")
			mech:SetAttribute("Punches", (if typeof(punches) == "number" then punches else 0) + 1)
		end
		local damage = gun.damage
		if Parts.jobs[block.Name] == "Cannon" then
			damage *= firstCannon
			firstCannon = 1
		end
		table.insert(shots, { gun = block, from = muzzle, to = if result then result.Position else muzzle + ray })
		if result then
			MechHealth.hit(result.Instance, damage, mech, if gun.punch then "Punch" else "Shot")
		end
	end
	if #shots > 0 then
		firedAt[mech] = now
	end
	return shots
end

return Weapons
