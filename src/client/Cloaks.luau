--!strict
-- Hides cloaked mechs on this player's device. Players can still faintly see their own. Mechs that leave fade out.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Cloaks = {}

local OWN = 0.7
-- How long a mech that leaves takes to fade, in seconds.
local LEAVE_TIME = 0.25

local function setHidden(item: Instance, hidden: number)
	if item:IsA("BasePart") or item:IsA("Decal") then
		item.LocalTransparencyModifier = hidden
	end
end

-- Sets how see-through a thing and everything in it is, from 0 for not at all to 1.
function Cloaks.fade(root: Instance, hidden: number)
	setHidden(root, hidden)
	for _, item in root:GetDescendants() do
		setHidden(item, hidden)
	end
end

function Cloaks.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local own = tostring(Players.LocalPlayer.UserId)
	local function watch(mech: Instance)
		local function hiddenNow(): number
			return if mech:GetAttribute("Cloaked") ~= true then 0 elseif mech.Name == own then OWN else 1
		end
		mech:GetAttributeChangedSignal("Cloaked"):Connect(function()
			Cloaks.fade(mech, hiddenNow())
		end)
		-- A mech can arrive already cloaked, and its parts can arrive later than the mech.
		mech.DescendantAdded:Connect(function(item)
			setHidden(item, hiddenNow())
		end)
		Cloaks.fade(mech, hiddenNow())
		-- A part that breaks off can be seen again.
		mech.ChildRemoved:Connect(function(part)
			Cloaks.fade(part, 0)
		end)
	end
	mechs.ChildAdded:Connect(watch)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
	local leaving = assert(workspace:WaitForChild("Leaving", math.huge))
	leaving.ChildAdded:Connect(function(shell)
		local gone = 0
		while gone < 1 and shell.Parent do
			gone = math.min(gone + RunService.PreRender:Wait() / LEAVE_TIME, 1)
			Cloaks.fade(shell, gone)
		end
	end)
end

return Cloaks
