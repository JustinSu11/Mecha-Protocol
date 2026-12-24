--!strict
-- Puts a server-owned mech that players shoot at into a practice arena or the hangar's yard.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Collisions = require(script.Parent.Collisions)
local MechHealth = require(script.Parent.MechHealth)

local PracticeTarget = {}

-- Only `owner` can hurt it, and it can hurt only them. Without one it is everybody's. `destroyed` runs after it exploded.
function PracticeTarget.add(mech: Model, build: BuildRules.Build, place: string, owner: number?, destroyed: () -> ())
	mech:SetAttribute("Practice", place)
	mech:SetAttribute("Armed", true)
	if owner then
		mech:SetAttribute("TargetOf", owner)
	else
		mech:SetAttribute("Target", true)
	end
	MechHealth.add(mech, build, destroyed)
	Collisions.add(mech)
	mech.Parent = workspace:FindFirstChild("Mechs")
end

return PracticeTarget
