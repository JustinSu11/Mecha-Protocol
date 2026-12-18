--!strict
-- Makes the parts of the player's own mech see-through while they are in front of the crosshair.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Cloaks = require(script.Parent:WaitForChild("Cloaks"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))

local ClearAim = {}

-- Several layers of pieces are often in the way, so each one has to be nearly invisible.
local FADED = 0.98
-- How wide the clear view is around the crosshair, and how far it looks, in studs.
local RADIUS = 3
local REACH = 500
-- A part stays faded for this many seconds, so it doesn't flicker while the mech walks.
local HOLD = 0.3

-- When each faded part was last in the way.
local faded: { [BasePart]: number } = {}

local function fadeInTheWay(mech: Model)
	local camera, spot = workspace.CurrentCamera, Trigger.aimSpot()
	if not camera or not spot then
		return
	end
	local ray = camera:ViewportPointToRay(spot.X, spot.Y)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	local left: { Instance } = mech:GetChildren()
	while #left > 0 do
		params.FilterDescendantsInstances = left
		local hit = workspace:Spherecast(ray.Origin, RADIUS, ray.Direction * REACH, params)
		local index = hit and table.find(left, hit.Instance)
		if not hit or not index or not hit.Instance:IsA("BasePart") then
			return
		end
		table.remove(left, index)
		if not faded[hit.Instance] then
			Cloaks.fade(hit.Instance, FADED)
		end
		faded[hit.Instance] = os.clock()
	end
end

function ClearAim.start()
	local own = tostring(Players.LocalPlayer.UserId)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	RunService.PreRender:Connect(function()
		local mech = mechs:FindFirstChild(own)
		local isCloaked = mech ~= nil and mech:GetAttribute("Cloaked") == true
		if mech and mech:IsA("Model") and not isCloaked and mech:GetAttribute("Armed") == true then
			fadeInTheWay(mech)
		end
		for block, at in table.clone(faded) do
			if isCloaked then
				-- The cloak decides how every part looks now.
				faded[block] = nil
			elseif block.Parent ~= mech or os.clock() - at > HOLD then
				faded[block] = nil
				Cloaks.fade(block, 0)
			end
		end
	end)
end

return ClearAim
