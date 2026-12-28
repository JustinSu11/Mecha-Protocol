--!strict
-- Makes the parts of the player's own mech see-through while they are in front of the crosshair.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local MechSize = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MechSize"))
local Cloaks = require(script.Parent:WaitForChild("Cloaks"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))

local ClearAim = {}

-- Several layers of pieces are often in the way, so each one has to be nearly invisible.
local FADED = 0.98
-- How wide the clear view is around the crosshair, and how far it looks, in studs. It looks farther past a bigger mech,
-- whose camera is farther away, but Roblox throws an error for a cast of more than 1,024 studs.
local RADIUS = 3
local REACH, FARTHER, LONGEST = 500, 6, 1000
-- A part stays faded for this many seconds, so it doesn't flicker while the mech walks.
local HOLD = 0.3
-- Cubes that share a block fade together, so a whole wall can go at once. Its edges stay as faint lines, so the pilot
-- still sees how much room the mech needs. How thick they are, in studs, and how clear.
local EDGE, EDGE_CLEAR = 0.4, 0.6
local EDGE_COLOR = Color3.fromRGB(200, 215, 225)

-- When each faded part was last in the way.
local faded: { [BasePart]: number } = {}

-- Turns the edges of a block of joined cubes on or off. Every other part fades without them.
local function showEdges(block: BasePart, on: boolean)
	local edges = block:FindFirstChild("ClearEdges")
	local cubes = block:GetAttribute("Cubes")
	if not on then
		if edges then
			edges:Destroy()
		end
	elseif not edges and typeof(cubes) == "number" and cubes > 1 then
		local box = Instance.new("SelectionBox")
		box.Name = "ClearEdges"
		box.LineThickness = EDGE
		box.Transparency = EDGE_CLEAR
		box.SurfaceTransparency = 1
		box.Color3 = EDGE_COLOR
		box.Adornee = block
		box.Parent = block
	end
end

local function fadeInTheWay(mech: Model)
	local camera, spot = workspace.CurrentCamera, Trigger.aimSpot()
	if not camera or not spot then
		return
	end
	local ray = camera:ViewportPointToRay(spot.X, spot.Y)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	local reach = math.min(REACH + FARTHER * MechSize.beyond(mech), LONGEST)
	local left: { Instance } = mech:GetChildren()
	while #left > 0 do
		params.FilterDescendantsInstances = left
		local hit = workspace:Spherecast(ray.Origin, RADIUS, ray.Direction * reach, params)
		local index = hit and table.find(left, hit.Instance)
		if not hit or not index or not hit.Instance:IsA("BasePart") then
			return
		end
		table.remove(left, index)
		if not faded[hit.Instance] then
			Cloaks.fade(hit.Instance, FADED)
			showEdges(hit.Instance, true)
		end
		faded[hit.Instance] = os.clock()
	end
end

function ClearAim.start()
	local own = tostring(Players.LocalPlayer.UserId)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	RunService.PreRender:Connect(function()
		local mech = mechs:FindFirstChild(own)
		-- Also while a cloak is still fading out, which sets every part until it is done.
		local isCloaked = mech ~= nil and (mech:GetAttribute("Cloaked") == true or Cloaks.isFading(mech))
		if mech and mech:IsA("Model") and not isCloaked and mech:GetAttribute("Armed") == true then
			fadeInTheWay(mech)
		end
		for block, at in table.clone(faded) do
			if isCloaked then
				-- The cloak decides how every part looks now.
				faded[block] = nil
				showEdges(block, false)
			elseif block.Parent ~= mech or os.clock() - at > HOLD then
				faded[block] = nil
				Cloaks.fade(block, 0)
				showEdges(block, false)
			end
		end
	end)
end

return ClearAim
