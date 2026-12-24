--!strict
-- See-through forcefields over the arena and the hangar's yard. Mechs can fly under them, and neither they nor their
-- shots get out.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Arenas = require(ReplicatedStorage.Shared.Arenas)
local Flight = require(ReplicatedStorage.Shared.Flight)
local DomeShape = require(script.Parent.DomeShape)

local Dome = {}

-- How much farther out than the wall around it a dome starts, so it begins inside the wall.
local INTO_WALL = 22
local THICK = 12
local RIB = 5
-- The color of the airlock windows, which are the same forcefield.
local COLOR = Color3.fromRGB(128, 204, 217)
-- Faint, so the sky stays clear. The ribs between the panels show where the dome is.
local PANEL_CLEAR, RIB_CLEAR = 0.95, 0.7

<<<<<<< HEAD
type Field = { middle: CFrame, radius: number, height: number }

local arena: Field? = nil
-- Nothing on a map without a yard.
local hangar: Field? = nil
=======
local middle: CFrame? = nil
local radius = 0
local built: Model? = nil
>>>>>>> feat/flying-bots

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

local function raise(yard: Model, field: Field)
	local center, radius, height = field.middle, field.radius, field.height
	local dome = Instance.new("Model")
	dome.Name = "Dome"
	-- Every device keeps all of it, or a far side that isn't loaded would let its pilot through.
	dome.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local panels, corners = DomeShape.panels(radius, height), DomeShape.corners(radius, height)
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

-- The forcefield, once it is built. Bots leave it out when they look for the ground.
function Dome.model(): Model?
	return built
end

-- How high the feet of a mech can get over the arena, in the world.
function Dome.ceiling(): number?
	return if arena then arena.middle.Y + Flight.CEILING else nil
end

-- Call once, when the map is complete.
function Dome.build(yard: Model)
	local apothem = yard:GetAttribute("ArenaApothem")
	assert(typeof(apothem) == "number", "Missing SoloYard.ArenaApothem")
	local center = Arenas.frame(yard)
	-- Devices can't work this out themselves, because they don't load all of the yard.
	yard:SetAttribute("Middle", center.Position)
	local field = { middle = center, radius = apothem + INTO_WALL, height = DomeShape.ARENA }
	arena = field
	raise(yard, field)
end

-- Covers the hangar's yard, if the map has one. It closes where the weapons stop working (Practice.luau).
function Dome.coverYard(yard: Model)
	local ring = yard:FindFirstChild("HangarRing")
	local wide = ring and ring:GetAttribute("YardRadius")
	local top = ring and ring:GetAttribute("YardHeight")
	local center = yard:GetAttribute("HangarMiddle")
	if typeof(wide) ~= "number" or typeof(top) ~= "number" or typeof(center) ~= "Vector3" then
		return
	end
	local field = { middle = CFrame.new(center), radius = wide + INTO_WALL, height = top - DomeShape.BASE }
	hangar = field
	raise(yard, field)
end

-- Whether a mech at this place is under the dome it belongs to: the arena's in a match, and the yard's otherwise.
function Dome.holds(position: Vector3, inMatch: boolean): boolean
	local field = if inMatch then arena else hangar
	if not field then
		return true
	end
	local offset = field.middle:PointToObjectSpace(position)
	return DomeShape.holds(field.radius, field.height, Vector3.new(offset.X, 0, offset.Z).Magnitude, offset.Y)
end

-- Whether a place is so far under the floor that a mech there sank or fell through it.
function Dome.isUnder(position: Vector3, inMatch: boolean): boolean
	local field = if inMatch then arena else hangar
	return field ~= nil and field.middle:PointToObjectSpace(position).Y < -DomeShape.DEEPEST
end

return Dome
