--!strict
-- Runs an animation for every mech near the camera, less often for the ones further away.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Detail = require(Shared:WaitForChild("Detail"))
local MechSize = require(Shared:WaitForChild("MechSize"))

local Nearby = {}

-- `animate` gets the seconds since it last ran for that mech.
function Nearby.animate(animate: (mech: Model, root: BasePart, seconds: number) -> ())
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local waited: { [Instance]: number } = {}
	mechs.ChildRemoved:Connect(function(mech)
		waited[mech] = nil
	end)
	RunService.PreRender:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		for _, mech in mechs:GetChildren() do
			local root = mech:IsA("Model") and mech.PrimaryPart
			if not mech:IsA("Model") or not root then
				continue
			end
			-- A random start spreads the distant mechs over different frames.
			local since = (waited[mech] or math.random() / 10) + seconds
			local distance = (root.Position - camera.CFrame.Position).Magnitude
			local every = Detail.interval(MechSize.looksAway(mech, distance))
			if every and since >= every then
				waited[mech] = 0
				animate(mech, root, since)
			else
				waited[mech] = math.min(since, 1)
			end
		end
	end)
end

return Nearby
