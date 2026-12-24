--!strict
-- The hatch that opens under a mech in the hangar's yard when the match starts. The floor isn't cut open: a black disc covers it
-- and the mech sinks through, so nobody else can fall in.
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")

local Hatch = {}
export type Hatch = { model: Model, discs: { BasePart } }

-- How long it takes to open or close, in seconds.
local MOVE = TweenInfo.new(1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
-- How much wider than the hole its glowing rim is, in studs. The orange is the one on the stage in the yard.
local RIM = 16
local GLOW = Color3.fromHex("#E8761E")

-- `high` is how far it lies above the floor. Any closer and the floor would flicker through it.
local function addDisc(model: Model, name: string, floor: Vector3, high: number, wide: number, color: Color3): BasePart
	local disc = Instance.new("Part")
	disc.Name = name
	disc.Shape = Enum.PartType.Cylinder
	disc.Size = Vector3.new(high, 1, 1)
	disc.CFrame = CFrame.new(floor + Vector3.yAxis * (high / 2)) * CFrame.Angles(0, 0, math.pi / 2)
	disc.Color = color
	disc.Material = if name == "Rim" then Enum.Material.Neon else Enum.Material.SmoothPlastic
	disc.Anchored = true
	disc.CanCollide, disc.CanQuery, disc.CanTouch = false, false, false
	disc.CastShadow = false
	disc.Parent = model
	TweenService:Create(disc, MOVE, { Size = Vector3.new(high, wide, wide) }):Play()
	return disc
end

-- `floor` is the point on the floor under the middle of the mech, and `wide` how wide the hole gets.
function Hatch.open(floor: Vector3, wide: number): Hatch
	local model = Instance.new("Model")
	model.Name = "Hatch"
	local discs = {
		addDisc(model, "Rim", floor, 1, wide + RIM, GLOW),
		addDisc(model, "Hole", floor, 2, wide, Color3.new()),
	}
	model.Parent = workspace
	return { model = model, discs = discs }
end

function Hatch.close(hatch: Hatch)
	for _, disc in hatch.discs do
		TweenService:Create(disc, MOVE, { Size = Vector3.new(disc.Size.X, 1, 1) }):Play()
	end
	Debris:AddItem(hatch.model, MOVE.Time)
end

return Hatch
