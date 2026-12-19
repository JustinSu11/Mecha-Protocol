--!strict
-- Lets a mech that leaves the hangar fade instead of vanishing. The real one is gone at once, so nobody can bump into
-- it. What stays for a moment is a copy that touches nothing, and `Cloaks` fades it on every player's device.
local Debris = game:GetService("Debris")
local Workspace = game:GetService("Workspace")

local Leaving = {}

-- Seconds until the copy is removed. Longer than the fade, for players with a slow connection.
local GONE_AFTER = 1

local folder = Instance.new("Folder")
folder.Name = "Leaving"
folder.Parent = Workspace

-- Takes the mech out of the world and leaves its copy there.
function Leaving.remove(mech: Model)
	local copy = mech:Clone()
	mech:Destroy()
	for _, item in copy:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored = true
			item.CanCollide = false
			item.CanTouch = false
			item.CanQuery = false
		end
	end
	copy.Parent = folder
	Debris:AddItem(copy, GONE_AFTER)
end

return Leaving
