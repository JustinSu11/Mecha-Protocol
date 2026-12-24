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

-- Everything this close to the middle, to each side, belongs to the dock. The shelves beside it start further out.
DockPlan.SIDE = 150

-- How far the marker of a rig is over what its pilot stands on, in studs. models/map/station.luau puts it there.
DockPlan.RIG = 3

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

-- Whether a mech goes through a solid piece of a dock: its walkways, bridge, posts, stairs, lift and rig, but not the
-- shelves beside it. A mech turns around its CPU, so one that reaches far to one side swings out of the middle, and any
-- post there can hook it. Pilots on foot still stand on everything. `frame` is where the middle of the piece is.
function DockPlan.isInTheWay(frame: CFrame, size: Vector3): boolean
	local half = (
		math.abs(frame.RightVector.X) * size.X
		+ math.abs(frame.UpVector.X) * size.Y
		+ math.abs(frame.LookVector.X) * size.Z
	) / 2
	return math.abs(frame.Position.X) - half < DockPlan.SIDE
end

-- How far over the marker of the rig the middle of a pilot's body goes, so that their feet stand on its base. Avatars differ
-- in height: `hips` is the pilot's HipHeight, and `root` the height of their HumanoidRootPart.
function DockPlan.pilotRise(hips: number, root: number): number
	return hips + root / 2 - DockPlan.RIG
end

-- Whether a mech at `at` could be on its way out of the dock, or back in.
function DockPlan.isNear(at: Vector3): boolean
	return math.abs(at.X) < DockPlan.SIDE and math.abs(at.Z) < 220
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
