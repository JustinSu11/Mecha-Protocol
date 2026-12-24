--!strict
-- The struts that hold a wheel or track that Walk puts down on the ground, so it never looks loose under the body. They
-- are built like the shock struts of a landing gear: a sleeve that stays with the body, and a piston that goes with the
-- wheel. A stage between them slides out of the sleeve, so at rest the strut ends at the axle. They stand on the side
-- toward the middle of the mech, where the axle comes out.
-- https://www.aircraftsystemstech.com/p/there-are-many-different-designsof.html
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BodyParts = require(Shared:WaitForChild("BodyParts"))
local Fork = require(Shared:WaitForChild("Fork"))
local Parts = require(Shared:WaitForChild("Parts"))

local Suspension = {}

-- Half as thick as this share of the height of the wheel.
local THICK = 0.085
-- A track has two, this share of its length in front of its middle and behind it, or nearer if the body over it is shorter.
local APART = 0.27
-- How much lower an end of a tipped track gets, for each stud from its middle. Walk tips it up to 15 degrees.
local TIPS = math.sin(math.rad(15))
-- How far a strut stays from the front and the back of the body over it, in studs, because the body tips on a start and a stop.
local SWAY = 2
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

-- How far along the block the mech holds a strut: the spot nearest to `along` that has a body part right above it when the mech
-- is at rest. `seat` is how far the body is from there now, seen from the block.
local function held(block: BasePart, along: number, seat: CFrame): number
	local mech, size = block.Parent, block.Size
	local best, nearest = along, math.huge
	for _, other in if mech then mech:GetChildren() else {} do
		local part = Parts.list[other.Name]
		if not part or part.kind ~= "Structure" or not other:IsA("BasePart") then
			continue
		end
		-- All of the round yoke has to fit under it, also when the body sways, or it sticks out of the front of the body. A rod is
		-- too thin for that, so there it only has to be under the middle.
		local thin = math.min(other.Size.X, other.Size.Y, other.Size.Z)
		local spare = math.sign(along) * math.min(size.Y * THICK * 1.1 + SWAY, thin * 0.45)
		local rest = block.CFrame * (if BodyParts.bounces(other) then seat else CFrame.identity)
		for step = -10, 10 do
			local z = step / 20 * size.Z
			-- Over the wheel itself, because a narrow body doesn't reach further in. The yoke goes from there to the strut.
			local above = rest * Vector3.new(0, size.Y / 2 + 1, z + spare)
			local at, half = other.CFrame:PointToObjectSpace(above), other.Size / 2
			local isUnder = math.abs(at.X) < half.X and math.abs(at.Y) < half.Y and math.abs(at.Z) < half.Z
			if isUnder and math.abs(z - along) < nearest then
				best, nearest = z, math.abs(z - along)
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

-- Puts the struts between the underside of the body, where the mech holds the block, and the axle. `moved` is how far the
-- wheel went from its block and `most` how far it can go, in studs. `seat` is how far the body went from where it rests,
-- seen from the block: it comes down onto its wheels and sways. `isInward` says whether the right side of the block looks
-- to the middle of the mech.
function Suspension.hold(
	block: BasePart,
	moved: CFrame,
	most: number,
	seat: CFrame,
	isInward: boolean,
	isTrack: boolean
)
	local size = block.Size
	local half = size.Y * THICK
	local aside = (size.X / 2 + half) * (if isInward then 1 else -1)
	for index = 1, if isTrack then 2 else 1 do
		local along = if isTrack then size.Z * APART * (if index == 1 then -1 else 1) else 0
		local yoke = holdOf(block, `Yoke{index}`)
		local kept = yoke and yoke:GetAttribute("Spot")
		local spot = if typeof(kept) == "number" then kept else held(block, along, seat)
		-- A track is held right below the body, also when that is shorter than the track. A strut that leans to a spot further out
		-- comes out of the front of the body.
		local hub = Vector3.new(aside, 0, if isTrack then spot else along)
		-- From the middle of the block to the strut.
		local inside, wide = Vector3.new(aside / 2, 0, 0), math.abs(aside) + half
		if not yoke then
			-- The three stages still overlap a little when the wheel is as far down as it goes, and a track also tips.
			local far = size.Y / 2 + most + math.abs(hub.Z) * TIPS
			local long = (Vector3.new(0, far, hub.Z - spot).Magnitude + half * 2) / 3
			piece(block, `Sleeve{index}`, DARK, block, long, half * 2)
			piece(block, `Collar{index}`, DARK, block, half * 0.8, half * 2.6)
			piece(block, `Stage{index}`, DARK, block, long, half * 1.65)
			piece(block, `Piston{index}`, BRIGHT, block, long, half * 1.3)
			-- What joins them to the body above the wheel, and to the wheel.
			yoke = piece(block, `Yoke{index}`, DARK, block, wide, half * 2.2)
			yoke:SetAttribute("Spot", spot)
			piece(block, `Axle{index}`, DARK, Fork.carrier(block), wide, half * 2.2).C0 = CFrame.new(hub - inside)
		end
		local sleeve, collar = holdOf(block, `Sleeve{index}`), holdOf(block, `Collar{index}`)
		local stage, piston = holdOf(block, `Stage{index}`), holdOf(block, `Piston{index}`)
		local made = sleeve and sleeve.Part1
		if yoke and sleeve and collar and stage and piston and made then
			local low = moved * hub
			-- The struts start at the underside of the body. Higher up they would show in front of it when a wheel goes down at an
			-- angle to it. A wheel that goes up faster than the body pushes them into it.
			local top = seat * Vector3.new(aside, size.Y / 2, spot)
			top = Vector3.new(top.X, math.max(top.Y, low.Y + size.Y / 2), top.Z)
			yoke.C0 = CFrame.new(top - inside)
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
