--!strict
-- Lets a mech that leaves the hangar fade instead of vanishing. The mech is gone at once. Its blocks stay for a moment
-- and touch nothing, and `Cloaks` fades them on every player's device.
local Debris = game:GetService("Debris")
local Workspace = game:GetService("Workspace")

local Leaving = {}

-- Seconds until the blocks are removed. Longer than the fade, for players with a slow connection.
local GONE_AFTER = 1

local folder = Instance.new("Folder")
folder.Name = "Leaving"
folder.Parent = Workspace

-- Takes the mech out of the world and leaves its blocks there.
function Leaving.remove(mech: Model)
	for _, item in mech:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored = true
			item.CanCollide = false
			item.CanTouch = false
			item.CanQuery = false
		end
	end
	local shell = Instance.new("Model")
	shell.Name = mech.Name
	shell.Parent = folder
	-- The same blocks move over, and the shell is in the world before them. With copies, or the other way around, players
	-- see nothing for a few frames.
	for _, block in mech:GetChildren() do
		block.Parent = shell
	end
	mech:Destroy()
	Debris:AddItem(shell, GONE_AFTER)
end

return Leaving
