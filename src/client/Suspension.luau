--!strict
-- The struts that hold a wheel or track that Walk puts down on the ground, so it never looks loose under the body. They
-- are built like the shock struts of a landing gear: a sleeve that stays with the body, and a piston that goes with the
-- wheel. A stage between them slides out of the sleeve, so at rest the strut ends at the axle. They stand on the side
-- toward the middle of the mech, where the axle comes out.
-- https://www.aircraftsystemstech.com/p/there-are-many-different-designsof.html
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fork = require(Shared:WaitForChild("Fork"))
local Parts = require(Shared:WaitForChild("Parts"))

local Suspension = {}

-- Half as thick as this share of the height of the wheel.
local THICK = 0.085
-- A track has two, this share of its length in front of its middle and behind it.
local APART = 0.27
-- How much lower an end of a tipped track gets, for each stud from its middle. Walk tips it up to 15 degrees.
local TIPS = math.sin(math.rad(15))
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

-- Where the mech holds a strut: the spot on top of the block nearest to `along` that has a body part right above it.
local function held(block: BasePart, aside: number, along: number): Vector3
	local mech, size = block.Parent, block.Size
	local best, nearest = Vector3.new(aside, size.Y / 2, along), math.huge
	for _, other in if mech then mech:GetChildren() else {} do
		local part = Parts.list[other.Name]
		if not part or part.kind ~= "Structure" or not other:IsA("BasePart") then
			continue
		end
		for step = -10, 10 do
			local z = step / 20 * size.Z
			-- Over the wheel itself, because a narrow body doesn't reach further in. The yoke goes from there to the strut.
			-- All of the round yoke has to fit, not only its middle, or it sticks out of the front of the body.
			local above = block.CFrame * Vector3.new(0, size.Y / 2 + 1, z + math.sign(along) * size.Y * THICK * 1.1)
			local at, half = other.CFrame:PointToObjectSpace(above), other.Size / 2
			local isUnder = math.abs(at.X) < half.X and math.abs(at.Y) < half.Y and math.abs(at.Z) < half.Z
			if isUnder and math.abs(z - along) < nearest then
				best, nearest = Vector3.new(aside, size.Y / 2, z), math.abs(z - along)
			end
		end
	end
	return best
end

local function holdOf(block: BasePart, name: string): Weld?
	local part = block:FindFirstChild(name)
	local hold = part and part:FindFirstChild("Hold")
	return if hold and hold:IsA("Weld") then hold else nil
end

-- Puts the struts between the top of the block, where the mech holds it, and the axle. `moved` is how far the wheel went
-- from its block and `most` how far it can go, in studs. `isInward` says whether the right side of the block looks to
-- the middle of the mech.
function Suspension.hold(block: BasePart, moved: CFrame, most: number, isInward: boolean, isTrack: boolean)
	local size = block.Size
	local half = size.Y * THICK
	local aside = (size.X / 2 + half) * (if isInward then 1 else -1)
	for index = 1, if isTrack then 2 else 1 do
		local along = if isTrack then size.Z * APART * (if index == 1 then -1 else 1) else 0
		local hub = Vector3.new(aside, 0, along)
		local yoke = holdOf(block, `Yoke{index}`)
		if not yoke then
			local top = held(block, aside, along)
			-- The three stages still overlap a little when the wheel is as far down as it goes, and a track also tips.
			local far = size.Y / 2 + most + math.abs(along) * TIPS
			local long = (Vector3.new(0, far, along - top.Z).Magnitude + half * 2) / 3
			piece(block, `Sleeve{index}`, DARK, block, long, half * 2)
			piece(block, `Collar{index}`, DARK, block, half * 0.8, half * 2.6)
			piece(block, `Stage{index}`, DARK, block, long, half * 1.65)
			piece(block, `Piston{index}`, BRIGHT, block, long, half * 1.3)
			-- What joins them to the body above the wheel, and to the wheel.
			local inside, wide = Vector3.new(aside / 2, 0, 0), math.abs(aside) + half
			yoke = piece(block, `Yoke{index}`, DARK, block, wide, half * 2.2)
			yoke.C0 = CFrame.new(top - inside)
			piece(block, `Axle{index}`, DARK, Fork.carrier(block), wide, half * 2.2).C0 = CFrame.new(hub - inside)
		end
		local sleeve, collar = holdOf(block, `Sleeve{index}`), holdOf(block, `Collar{index}`)
		local stage, piston = holdOf(block, `Stage{index}`), holdOf(block, `Piston{index}`)
		local made = sleeve and sleeve.Part1
		if yoke and sleeve and collar and stage and piston and made then
			local top, low = yoke.C0.Position + Vector3.new(aside / 2, 0, 0), moved * hub
			local way, long = (low - top).Unit, made.Size.X
			local turn = CFrame.lookAlong(Vector3.zero, way, Vector3.xAxis) * CFrame.Angles(0, math.pi / 2, 0)
			sleeve.C0 = CFrame.new(top + way * long / 2) * turn
			collar.C0 = CFrame.new(top + way * long) * turn
			stage.C0 = CFrame.new((top + low) / 2) * turn
			piston.C0 = CFrame.new(low - way * long / 2) * turn
		end
	end
end

return Suspension
