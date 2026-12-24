--!strict
-- A see-through forcefield over the arena. Mechs can fly under it, and neither they nor their shots get out.
local Arenas = require(game:GetService("ReplicatedStorage").Shared.Arenas)
local DomeShape = require(script.Parent.DomeShape)

local Dome = {}

-- How much farther out than the arena's wall the dome starts, so it begins inside the wall.
local INTO_WALL = 22
local THICK = 12
local RIB = 5
-- The color of the airlock windows, which are the same forcefield.
local COLOR = Color3.fromRGB(128, 204, 217)
-- Faint, so the sky stays clear. The ribs between the panels show where the dome is.
local PANEL_CLEAR, RIB_CLEAR = 0.95, 0.7

local middle: CFrame? = nil
local radius = 0
local built: Model? = nil

local function add(dome: Model, name: string, size: Vector3, frame: CFrame): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = frame
	part.Color = COLOR
	part.Material = Enum.Material.SmoothPlastic
	part.Transparency = PANEL_CLEAR
	part.Anchored = true
	part.CastShadow = false
	part.CanTouch = false
	part.Parent = dome
	return part
end

local function addRib(dome: Model, from: Vector3, to: Vector3)
	local size = Vector3.new(RIB, RIB, (to - from).Magnitude)
	local rib = add(dome, "Rib", size, CFrame.lookAt((from + to) / 2, to))
	rib.Material = Enum.Material.Neon
	rib.Transparency = RIB_CLEAR
	rib.CanCollide = false
	rib.CanQuery = false
end

-- Call once, when the map is complete.
function Dome.build(yard: Model)
	local apothem = yard:GetAttribute("ArenaApothem")
	assert(typeof(apothem) == "number", "Missing SoloYard.ArenaApothem")
	local center = Arenas.frame(yard)
	-- The hangar's middle. Devices can't work it out themselves, because they don't load all of the yard.
	yard:SetAttribute("Middle", yard:GetPivot().Position)
	middle, radius = center, apothem + INTO_WALL
	local dome = Instance.new("Model")
	dome.Name = "Dome"
	-- Every device keeps all of it, or a far side that isn't loaded would let its pilot through.
	dome.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local panels, corners = DomeShape.panels(radius), DomeShape.corners(radius)
	local step = 2 * math.pi / DomeShape.SIDES
	for side = 1, DomeShape.SIDES do
		local facing = center * CFrame.Angles(0, side * step, 0)
		for _, panel in panels do
			local frame = facing * CFrame.new(0, panel.y, -panel.out) * CFrame.Angles(panel.tilt, 0, 0)
			add(dome, "Panel", Vector3.new(panel.width, panel.length + THICK, THICK), frame)
		end
		local corner = center * CFrame.Angles(0, (side + 0.5) * step, 0)
		local nextCorner = center * CFrame.Angles(0, (side + 1.5) * step, 0)
		for ring, at in corners do
			local here = corner * Vector3.new(0, at.y, -at.out)
			addRib(dome, here, nextCorner * Vector3.new(0, at.y, -at.out))
			local above = corners[ring + 1]
			if above then
				addRib(dome, here, corner * Vector3.new(0, above.y, -above.out))
			end
		end
	end
	local top = corners[#corners]
	add(dome, "Panel", Vector3.new(top.out * 2, THICK, top.out * 2), center * CFrame.new(0, top.y, 0))
	dome.Parent = yard
	built = dome
end

-- Takes the dome to the arena at `frame`, and what counts as under it.
function Dome.move(frame: CFrame)
	local dome, from = built, middle
	if not dome or not from then
		return
	end
	for _, part in dome:GetChildren() do
		if part:IsA("BasePart") then
			part.CFrame = frame * from:ToObjectSpace(part.CFrame)
		end
	end
	middle = frame
end

-- Whether a place is under the dome.
function Dome.holds(position: Vector3): boolean
	if not middle then
		return true
	end
	local offset = middle:PointToObjectSpace(position)
	return DomeShape.holds(radius, Vector3.new(offset.X, 0, offset.Z).Magnitude, offset.Y)
end

-- Whether a place is so far under the arena that a mech there sank or fell through its ground.
function Dome.isUnder(position: Vector3): boolean
	return middle ~= nil and middle:PointToObjectSpace(position).Y < -DomeShape.DEEPEST
end

return Dome
