--!strict
-- Where a gun's barrel ends when it aims at something. Shots and the models that turn both use this, so they agree.
local Aim = require("./Aim")
local Parts = require("./Parts")

local Barrel = {}

-- One shot as everyone sees it. `gun` is missing on devices that haven't loaded that mech.
-- `lands` is how many seconds a lobbed shot takes to come down on `to`.
export type Shot = { gun: BasePart?, from: Vector3, to: Vector3, lands: number? }

-- Whether a shot was a punch, which has no bullet to show.
function Barrel.isPunch(gun: BasePart?): boolean
	local part = gun and Parts.list[gun.Name]
	return part ~= nil and part.gun ~= nil and part.gun.punch == true
end

-- Returns nothing if the gun can't turn that far, or if a joint would turn its barrel into another part of the mech.
function Barrel.muzzle(mech: Model, gun: BasePart, target: Vector3): Vector3?
	local reach = gun:GetAttribute("Reach")
	local path = target - gun.Position
	if typeof(reach) ~= "number" or path.Magnitude < 1 then
		return nil
	end
	local straightness = path.Unit:Dot(gun.CFrame.LookVector)
	if not Aim.within(straightness, reach) then
		return nil
	end
	local muzzle = gun.Position + path.Unit * gun.Size.Z / 2
	-- The reach every gun has always works, even if the model clips a little.
	if Aim.within(straightness, Aim.FIXED) then
		return muzzle
	end
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and block ~= gun and block:IsA("BasePart") then
			local at = block.CFrame:PointToObjectSpace(muzzle)
			if Aim.inside(at.X, at.Y, at.Z, part.size) then
				return nil
			end
		end
	end
	return muzzle
end

return Barrel
