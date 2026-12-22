--!strict
-- Draws what holds a wheel or track that went down to the ground: a rod in a sleeve, from the top of its block, where the
-- mech is, to its middle. Without it the wheel would hang loose under the body.
local Suspension = {}

-- How thick they are and how far the sleeve reaches down, as a share of how high the wheel or track is.
local ROD, SLEEVE, SLEEVE_LONG = 0.14, 0.24, 0.3
-- With a smaller gap than this between the body and the wheel, in studs, there is nothing to hold.
local GAP = 0.5

local function piece(block: BasePart, name: string, color: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Shape = Enum.PartType.Cylinder
	part.Material = Enum.Material.Metal
	part.Color = color
	part.Massless = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	local hold = Instance.new("Weld")
	hold.Name = "Hold"
	hold.Part0, hold.Part1 = block, part
	hold.Parent = part
	part.Parent = block
	return part
end

-- Puts a piece between two spots, seen from the block. A cylinder is long along its X.
local function span(part: Instance?, from: Vector3, to: Vector3, thick: number)
	local hold = part and part:FindFirstChild("Hold")
	if part and part:IsA("BasePart") and hold and hold:IsA("Weld") then
		local way = to - from
		part.Size = Vector3.new(way.Magnitude, thick, thick)
		hold.C0 = CFrame.lookAlong((from + to) / 2, way) * CFrame.Angles(0, math.pi / 2, 0)
	end
end

-- `up` is the way from the block to its top and `middle` where the middle of the wheel or track is now, both seen from
-- the block. `gap` is how far it went away from the body, and `tall` how high it is.
function Suspension.hold(block: BasePart, up: Vector3, middle: Vector3, gap: number, tall: number)
	local rod, sleeve = block:FindFirstChild("SuspensionRod"), block:FindFirstChild("SuspensionSleeve")
	if gap < GAP then
		for _, part in { rod, sleeve } do
			part:Destroy()
		end
		return
	end
	local top = up * tall / 2
	span(rod or piece(block, "SuspensionRod", Color3.fromRGB(150, 150, 155)), top, middle, tall * ROD)
	local down = (middle - top).Unit * tall * SLEEVE_LONG
	span(sleeve or piece(block, "SuspensionSleeve", Color3.fromRGB(45, 45, 50)), top, top + down, tall * SLEEVE)
end

return Suspension
