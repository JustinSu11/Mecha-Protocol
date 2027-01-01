--!strict
-- What an arm punches at. The server and every device use this, so the damage, the fist and the crosshair agree.
local Aim = require("./Aim")
local Barrel = require("./Barrel")
local FirstFight = require("./FirstFight")
local Parts = require("./Parts")

local PunchReach = {}

-- A place that a fist can go to, and how closely it lines up with the aim: 1 is right on it.
type Spot = { at: Vector3, straightness: number }

local FLAT = Vector3.new(1, 0, 1)
-- How far apart the points on the aim are that it looks for a spot from, in studs.
local STEP = 10

-- The spot in a box that is closest to `point`.
local function closest(block: BasePart, point: Vector3): Vector3
	local inside, half = block.CFrame:PointToObjectSpace(point), block.Size / 2
	return block.CFrame
		* Vector3.new(
			math.clamp(inside.X, -half.X, half.X),
			math.clamp(inside.Y, -half.Y, half.Y),
			math.clamp(inside.Z, -half.Z, half.Z)
		)
end

local function isPart(hit: RaycastResult?): boolean
	return hit ~= nil and hit.Instance:GetAttribute("Index") ~= nil
end

-- A mech that fights in the same place on another side. One that is cloaked isn't given away.
local function isEnemy(mech: Model, other: Instance?): boolean
	if not other or other == mech or other.Parent ~= mech.Parent or other:GetAttribute("Armed") ~= true then
		return false
	end
	local squad = other:GetAttribute("Squad")
	return (squad == nil or squad ~= mech:GetAttribute("Squad"))
		and other:GetAttribute("Practice") == mech:GetAttribute("Practice")
		and other:GetAttribute("Cloaked") ~= true
		and FirstFight.mayTrade(mech, other)
end

-- Where a punch of `arm` goes while its pilot aims at `target`, or nothing when no mech is in reach. It goes to the mech
-- under the crosshair, if that one is close enough. Up close the crosshair passes over most mechs, because the camera is
-- behind and above. Then it goes to the enemy part closest to the aim, inside the angle that an arm can turn.
function PunchReach.find(mech: Model, arm: BasePart, target: Vector3): Vector3?
	local part, reach = Parts.list[arm.Name], arm:GetAttribute("Reach")
	local range = if part and part.gun then part.gun.range else 0
	local from = Barrel.base(arm)
	local path = target - from
	if typeof(reach) ~= "number" or path.Magnitude < 1 then
		return nil
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	if Barrel.muzzle(mech, arm, target) then
		local hit = workspace:Raycast(from, path.Unit * range, params)
		-- A cloaked mech isn't given away here either: no punch, and the crosshair keeps its red cross.
		local struck = if hit and isPart(hit) then hit.Instance.Parent else nil
		if hit and struck and struck:GetAttribute("Cloaked") ~= true then
			return hit.Position
		end
	end
	-- A pilot who looks to the side or back doesn't mean the mech in front. Right at the own feet, the aim has no side.
	local flat = (target - mech:GetPivot().Position) * FLAT
	local x, z = Aim.toward(flat.X, flat.Z)
	local ahead = arm.CFrame.LookVector * FLAT
	if x and z and not Aim.within(ahead.Unit:Dot(Vector3.new(x, 0, z)), reach) then
		return nil
	end
	-- As close to the aim as the arm can turn.
	local way = arm.CFrame:VectorToWorldSpace(Barrel.shown(arm.CFrame:VectorToObjectSpace(path.Unit), reach))
	local near = OverlapParams.new()
	near.FilterType = Enum.RaycastFilterType.Exclude
	near.FilterDescendantsInstances = { mech }
	local spots: { Spot } = {}
	for _, block in workspace:GetPartBoundsInRadius(from, range, near) do
		if block:GetAttribute("Index") == nil or not isEnemy(mech, block.Parent) then
			continue
		end
		-- Not only the spot closest to the aim, which can be out of reach on a block that goes on behind it.
		local best: Spot? = nil
		for along = 0, range, STEP do
			local at = closest(block, from + way * along)
			local straightness = (at - from).Unit:Dot(way)
			local isBetter = not best or straightness > best.straightness
			if isBetter and (at - from).Magnitude <= range and Barrel.muzzle(mech, arm, at) then
				best = { at = at, straightness = straightness }
			end
		end
		if best then
			table.insert(spots, best)
		end
	end
	table.sort(spots, function(a: Spot, b: Spot): boolean
		return a.straightness > b.straightness
	end)
	for _, spot in spots do
		-- Something in the way, such as a wall, stops the fist.
		local hit = workspace:Raycast(from, (spot.at - from).Unit * range, params)
		if hit and isPart(hit) and isEnemy(mech, hit.Instance.Parent) then
			return hit.Position
		end
	end
	return nil
end

return PunchReach
