--!strict
-- The dance car in a window of the shop, behind the player's own mech or alone. It is the car that drives in the hangar,
-- so nobody buys something that looks different.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local DanceCarBody = require(Shared:WaitForChild("DanceCarBody"))
local Getaway = require(Shared:WaitForChild("Getaway"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))

local TrainPicture = {}

-- Where the pictures look from, in radians around the train: from the front, a little to its side.
local TURN = math.pi + math.rad(48)

function TrainPicture.window(parent: Frame): ViewportFrame
	local view = Instance.new("ViewportFrame")
	view.Size = UDim2.fromScale(1, 1)
	view.BackgroundTransparency = 1
	view.Ambient = Color3.fromHex("#c8d2dc")
	view.LightColor = Color3.new(1, 1, 1)
	view.Parent = parent
	return view
end

-- Without a build it shows only the car.
function TrainPicture.show(view: ViewportFrame, build: BuildRules.Build?)
	PartPreview.clear(view)
	local root = Instance.new("Part")
	root.Transparency = 1
	local car = DanceCarBody.build(root)
	if build then
		PartPreview.build(view, "Train", build)
		local mech = view:FindFirstChildOfClass("Model")
		if mech then
			local frame, size = mech:GetBoundingBox()
			local back = frame.Position.Z + size.Z / 2 + Getaway.HITCH + Getaway.LONG / 2
			car:PivotTo(CFrame.new(frame.Position.X, frame.Position.Y - size.Y / 2, back))
			car.Parent = mech
		end
	else
		local camera = Instance.new("Camera")
		camera.FieldOfView = 30
		camera.Parent = view
		view.CurrentCamera = camera
		car.Parent = view
		view:SetAttribute("IsMech", true)
	end
	for _, part in car:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = true
		end
	end
	PartPreview.aim(view, TURN)
end

return TrainPicture
