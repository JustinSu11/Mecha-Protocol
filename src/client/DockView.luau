--!strict
-- Lets a pilot see their docked mech. The camera stands behind the mech, and the dock's back frame with its board and
-- cross beams stands right between the two: on 2026-12-24 a new player plugged in and saw only a grey wall. So that
-- frame turns invisible on this player's device while their camera is behind it. On foot it always shows.
local RunService = game:GetService("RunService")

local DockView = {}

-- The pieces of the back frame are named after its model in models/map/dock.py.
local SPINE = "^DockSpine"
-- Where the frame starts behind the middle of the dock, in studs, and how far to the side of it a camera still looks
-- through it at the mech.
local BEHIND, BESIDE = 40, 82
-- Where the camera can be behind a mech in its dock. The wall of the hangar is about 110 studs back.
local DEEP = 160

local function isBehind(dock: Instance, eye: Vector3): boolean
	local spot = dock:FindFirstChild("MechSpot")
	if not spot or not spot:IsA("BasePart") then
		return false
	end
	local at = spot.CFrame:PointToObjectSpace(eye)
	return at.Z > BEHIND and at.Z < DEEP and math.abs(at.X) < BESIDE
end

function DockView.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge))
	local ring = assert(yard:WaitForChild("HangarRing", math.huge))
	local docks = assert(ring:WaitForChild("Docks", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local hidden: { [BasePart]: boolean } = {}
	RunService.PreRender:Connect(function()
		local camera = workspace.CurrentCamera
		local subject = camera and camera.CameraSubject
		local through: Instance? = nil
		if camera and subject and subject:IsDescendantOf(mechs) then
			for _, dock in docks:GetChildren() do
				if isBehind(dock, camera.CFrame.Position) then
					through = dock
					break
				end
			end
		end
		for part in hidden do
			if not through or not part:IsDescendantOf(through) then
				part.LocalTransparencyModifier = 0
				hidden[part] = nil
			end
		end
		-- Every frame, because pieces of the dock can still be arriving on this device.
		local frame = through and through:FindFirstChild("Frame")
		for _, part in if frame then frame:GetChildren() else {} do
			if part:IsA("BasePart") and string.find(part.Name, SPINE) then
				part.LocalTransparencyModifier = 1
				hidden[part] = true
			end
		end
	end)
end

return DockView
