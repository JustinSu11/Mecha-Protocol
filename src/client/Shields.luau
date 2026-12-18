--!strict
-- A plain bubble around every other mech in a fight while its shield holds, until the real effect is made.
-- The player's own shield is on their HUD, so the bubble never blocks their view.
local Players = game:GetService("Players")

local Shields = {}

local COLOR = Color3.fromRGB(120, 200, 255)

local function makeBubble(): Part
	local bubble = Instance.new("Part")
	bubble.Name = "ShieldBubble"
	bubble.Shape = Enum.PartType.Ball
	bubble.Material = Enum.Material.ForceField
	bubble.Color = COLOR
	bubble.CastShadow = false
	bubble.Massless = true
	bubble.CanCollide = false
	bubble.CanTouch = false
	bubble.CanQuery = false
	return bubble
end

local function watch(mech: Instance)
	if not mech:IsA("Model") or mech.Name == tostring(Players.LocalPlayer.UserId) then
		return
	end
	local bubble: Part? = nil
	local function refresh()
		local left, root = mech:GetAttribute("Shield"), mech.PrimaryPart
		-- Weapons are only armed in fights, so the hangar stays free of bubbles.
		local shown = mech.Parent ~= nil
			and mech:GetAttribute("Armed") == true
			and mech:GetAttribute("Cloaked") ~= true
			and typeof(left) == "number"
			and left > 0
		if bubble then
			bubble:Destroy()
			bubble = nil
		end
		if not shown or not root then
			return
		end
		local box, size = mech:GetBoundingBox()
		local made = makeBubble()
		made.Size = Vector3.one * math.max(size.X, size.Y, size.Z) * 1.2
		made.CFrame = box
		local joint = Instance.new("WeldConstraint")
		joint.Part0 = root
		joint.Part1 = made
		joint.Parent = made
		-- Outside the mech, so its outline keeps the mech's own shape.
		made.Parent = workspace
		bubble = made
	end
	for _, name in { "Shield", "Armed", "Cloaked" } do
		mech:GetAttributeChangedSignal(name):Connect(refresh)
	end
	mech:GetPropertyChangedSignal("PrimaryPart"):Connect(refresh)
	mech.AncestryChanged:Connect(refresh)
	refresh()
end

function Shields.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	mechs.ChildAdded:Connect(watch)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
end

return Shields
