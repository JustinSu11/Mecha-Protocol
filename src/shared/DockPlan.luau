--!strict
-- The numbers of a mech dock that its models (models/map/dock.py), its solids (models/map/dock.luau) and its moving
-- pieces share. Everything is in the dock's own axes: x along the bay, y up, -z towards the airlock, and 0 at the
-- middle of the floor under the mech. The design is in docs/maps/dock-design.md.
local DockPlan = {}

-- A docked mech has this much room to each side of the middle, in studs, and its way out stays this wide.
DockPlan.CLEAR = 60
-- The floors of the two walkways, and their inner and outer edge.
DockPlan.LOW, DockPlan.HIGH = 44, 80
DockPlan.IN, DockPlan.OUT = 64, 82
-- Where the upper walkway ends in front and behind.
DockPlan.FRONT, DockPlan.BACK = -82, 82

-- Each half of the bridge turns on a post at the front end of the upper walkway: this far to its side, and this far
-- along. Closed, the halves meet in front of the mech's face. Open, they point to the airlock.
DockPlan.HINGE_X, DockPlan.HINGE_Z = 73, -73
DockPlan.BRIDGE = 64

-- What holds the walkways up stands at least this far to each side of the middle, and this far behind it. The biggest mech
-- can turn all the way around between them.
DockPlan.POSTS, DockPlan.SPINE = 85, 82
-- Pieces of a dock that start higher than this hang in the air. The rig, the desk and the feet of the posts are lower.
local HANGS = 20

-- How long the bridge takes to swing, in seconds.
DockPlan.SWING = 2.5

-- The middle of the lift, half the width of its car, and how high its car stands at the hangar floor and each walkway.
DockPlan.LIFT_X, DockPlan.LIFT_Z, DockPlan.LIFT_HALF = 114, 34, 9.5
DockPlan.STOPS = { 0, 42.6, 78.6 }
-- Studs per second.
local LIFT_SPEED = 24

local function ease(t: number): number
	local x = math.clamp(t, 0, 1)
	return x * x * (3 - 2 * x)
end

-- Whether someone at `at` is on the upper walkway, its landings or the bridge. Then the bridge is closed for them.
function DockPlan.isUp(at: Vector3): boolean
	return at.Y > DockPlan.HIGH - 1
		and at.Y < DockPlan.HIGH + 12
		and math.abs(at.X) < 127
		and at.Z > DockPlan.FRONT - DockPlan.BRIDGE
		and at.Z < DockPlan.BACK + 2
end

-- Whether a piece of a dock hangs where a mech turns around: a walkway with its railings and gates, or the bridge. `frame`
-- is where the middle of the piece is. Mechs go through these pieces, because one with its corners between two walkways
-- gets stuck. Pilots on foot stand on them.
function DockPlan.isInTheWay(frame: CFrame, size: Vector3): boolean
	local right, up, look = frame.RightVector, frame.UpVector, frame.LookVector
	local function half(x: number, y: number, z: number): number
		return (math.abs(x) * size.X + math.abs(y) * size.Y + math.abs(z) * size.Z) / 2
	end
	return frame.Position.Y - half(right.Y, up.Y, look.Y) > HANGS
		and math.abs(frame.Position.X) - half(right.X, up.X, look.X) < DockPlan.POSTS
		and frame.Position.Z - half(right.Z, up.Z, look.Z) < DockPlan.SPINE
end

-- Whether a mech at `at` could be on its way out of the dock, or back in.
function DockPlan.isNear(at: Vector3): boolean
	return math.abs(at.X) < 150 and math.abs(at.Z) < 220
end

-- How far a half of the bridge is turned, in radians, around its post. The model stands closed. `side` is 1 for the half
-- on the right and -1 for the one on the left, and `open` goes from 0 to 1.
function DockPlan.bridgeTurn(side: number, open: number): number
	return -side * math.pi / 2 * ease(open)
end

-- How long the lift takes between two of its stops, in seconds.
function DockPlan.liftTime(from: number, to: number): number
	return math.abs(DockPlan.STOPS[to] - DockPlan.STOPS[from]) / LIFT_SPEED
end

-- How high the car stands `elapsed` seconds after it left one stop for another.
function DockPlan.liftHeight(from: number, to: number, elapsed: number): number
	local low, high = DockPlan.STOPS[from], DockPlan.STOPS[to]
	if from == to then
		return high
	end
	return low + (high - low) * ease(elapsed / DockPlan.liftTime(from, to))
end

return DockPlan
