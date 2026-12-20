--!strict
-- A plain bubble around every other mech in a fight while its shield holds, until the real effect is made.
-- The player's own shield is on their HUD, so the bubble never blocks their view.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Bubble = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Bubble"))

local Shields = {}

local COLOR = Color3.fromRGB(120, 200, 255)

-- The bubbles that show right now, by their mech.
local bubbles: { [Instance]: Part } = {}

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
			bubbles[mech] = nil
		end
		if not shown or not root then
			return
		end
		local box, size = mech:GetBoundingBox()
		local made = makeBubble()
		made.Size = Vector3.one * Bubble.width(size)
		made.CFrame = box
		local joint = Instance.new("WeldConstraint")
		joint.Part0 = root
		joint.Part1 = made
		joint.Parent = made
		-- Outside the mech, so its outline keeps the mech's own shape.
		made.Parent = workspace
		bubble = made
		bubbles[mech] = made
	end
	for _, name in { "Shield", "Armed", "Cloaked" } do
		mech:GetAttributeChangedSignal(name):Connect(refresh)
	end
	mech:GetPropertyChangedSignal("PrimaryPart"):Connect(refresh)
	-- A mech can arrive here before its parts do, so it is measured again once they came. They come many at a time.
	local waiting = false
	local function measureAgain(block: Instance)
		if waiting or not block:IsA("BasePart") then
			return
		end
		waiting = true
		task.defer(function()
			waiting = false
			refresh()
		end)
	end
	mech.ChildAdded:Connect(measureAgain)
	mech.ChildRemoved:Connect(measureAgain)
	mech.AncestryChanged:Connect(refresh)
	refresh()
end

-- Where a shot that hit a part of `mech` went into its bubble, and which way the bubble faces there. Nothing if no
-- bubble shows around that mech.
function Shields.struck(mech: Instance?, from: Vector3, to: Vector3): (Vector3?, Vector3?)
	local bubble = mech and bubbles[mech]
	local at = if bubble then Bubble.entry(from, to, bubble.Position, bubble.Size.X) else nil
	if not bubble or not at then
		return nil, nil
	end
	return at, (at - bubble.Position).Unit
end

function Shields.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	mechs.ChildAdded:Connect(watch)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
end

return Shields
