--!strict
-- Puts a server-owned mech that players shoot at into a practice arena or the hangar's yard.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Collisions = require(script.Parent.Collisions)
local MechHealth = require(script.Parent.MechHealth)

local PracticeTarget = {}

-- `owner` is the user ID of the one player it belongs to, or true for everybody's. `destroyed` runs after it exploded.
function PracticeTarget.add(
	mech: Model,
	build: BuildRules.Build,
	place: string,
	owner: number | boolean,
	destroyed: () -> ()
)
	mech:SetAttribute("Practice", place)
	mech:SetAttribute("Armed", true)
	mech:SetAttribute("Target", owner)
	MechHealth.add(mech, build, destroyed)
	Collisions.add(mech)
	mech.Parent = workspace:FindFirstChild("Mechs")
end

return PracticeTarget
