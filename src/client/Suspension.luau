--!strict
-- The struts that hold a wheel or track that Walk puts down on the ground, so it never looks loose under the body. They
-- are built like the shock struts of a landing gear: a sleeve that stays with the body, and a piston that slides out of
-- it with the wheel. They stand on the side toward the middle of the mech, where the axle comes out.
-- https://www.aircraftsystemstech.com/p/there-are-many-different-designsof.html
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fork = require(Shared:WaitForChild("Fork"))

local Suspension = {}

-- How long they are, as a share of the height of the wheel. Together they reach as far as Walk lets a wheel go down.
Suspension.SLEEVE, Suspension.PISTON = 0.6, 0.5
-- Half as thick as this share of the width of the wheel.
local THICK = 0.2
-- A track has two, this share of its length in front of its middle and behind it.
local APART = 0.27
-- Dark, as every joint in the approved look. The piston is a little brighter, so its movement shows.
local DARK, BRIGHT = Color3.fromRGB(28, 29, 32), Color3.fromRGB(95, 97, 102)

-- A cylinder is long along its X.
local function piece(block: BasePart, name: string, color: Color3, holder: BasePart, long: number, wide: number): Weld
	local part = Instance.new("Part")
	part.Name = name
	part.Shape = Enum.PartType.Cylinder
	part.Material = Enum.Material.Metal
	part.Color = color
	part.Size = Vector3.new(long, wide, wide)
	part.Massless = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	local hold = Instance.new("Weld")
	hold.Name = "Hold"
	hold.Part0, hold.Part1 = holder, part
	hold.Parent = part
	part.Parent = block
	return hold
end

local function put(block: BasePart, name: string, at: CFrame)
	local part = block:FindFirstChild(name)
	local hold = part and part:FindFirstChild("Hold")
	if hold and hold:IsA("Weld") then
		hold.C0 = at
	end
end

-- Puts the struts between the top of the block, where the mech holds it, and the axle. `moved` is how far the wheel went
-- from its block, and `isInward` whether the right side of the block looks to the middle of the mech.
function Suspension.hold(block: BasePart, moved: CFrame, isInward: boolean, isTrack: boolean)
	local size = block.Size
	local half = size.X * THICK
	local aside = (size.X / 2 + half) * (if isInward then 1 else -1)
	local sleeve, piston = size.Y * Suspension.SLEEVE, size.Y * Suspension.PISTON
	for index = 1, if isTrack then 2 else 1 do
		local along = if isTrack then size.Z * APART * (if index == 1 then -1 else 1) else 0
		local top, hub = Vector3.new(aside, size.Y / 2, along), Vector3.new(aside, 0, along)
		if not block:FindFirstChild(`Sleeve{index}`) then
			local axle = Fork.carrier(block)
			piece(block, `Sleeve{index}`, DARK, block, sleeve, half * 2)
			piece(block, `Collar{index}`, DARK, block, half * 0.8, half * 2.6)
			piece(block, `Piston{index}`, BRIGHT, block, piston, half * 1.3)
			-- What joins them to the body above the wheel, and to the wheel.
			local inside = Vector3.new(aside / 2, 0, 0)
			piece(block, `Yoke{index}`, DARK, block, math.abs(aside) + half, half * 2.2).C0 = CFrame.new(top - inside)
			piece(block, `Axle{index}`, DARK, axle, math.abs(aside) + half, half * 2.2).C0 = CFrame.new(hub - inside)
		end
		local low = moved * hub
		local way = (low - top).Unit
		local turn = CFrame.lookAlong(Vector3.zero, way, Vector3.xAxis) * CFrame.Angles(0, math.pi / 2, 0)
		put(block, `Sleeve{index}`, CFrame.new(top + way * sleeve / 2) * turn)
		put(block, `Collar{index}`, CFrame.new(top + way * sleeve) * turn)
		put(block, `Piston{index}`, CFrame.new(low - way * piston / 2) * turn)
	end
end

return Suspension
