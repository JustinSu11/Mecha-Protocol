--!strict
-- The numbers of a mech dock that its models (models/map/dock.py), its solids (models/map/dock.luau) and its moving
-- pieces share. Everything is in the dock's own axes: x along the bay, y up, -z towards the airlock, and 0 at the
-- middle of the floor under the mech. The design is in docs/maps/dock-design.md.
local DockPlan = {}

-- A docked mech has this much room to each side of the middle, in studs. The biggest is 330 studs long.
DockPlan.CLEAR = 165
-- The floors of the walkways. The bridge belongs to the highest one.
DockPlan.LEVELS = { 80, 152, 224 }
DockPlan.LOW, DockPlan.HIGH = 80, 224
-- The inner and outer edge of the walkways.
DockPlan.IN, DockPlan.OUT = 169, 187
-- Where the walkways end in front and behind. The lowest one ends earlier in front, so the pilot at the rig sees the mech.
DockPlan.FRONT, DockPlan.BACK, DockPlan.LOW_FRONT = -187, 187, -149

-- Each half of the bridge turns on a post at the front end of the upper walkway: this far to its side, and this far
-- along. Closed, the halves meet in front of the mech's face. Open, they point to the airlock.
DockPlan.HINGE_X, DockPlan.HINGE_Z = 178, -178
DockPlan.BRIDGE = 169

-- The columns that hold the walkways up: how far to each side of the middle, where along the dock, and how high.
DockPlan.COLUMN, DockPlan.COLUMNS, DockPlan.TOP = 197, { -150, -58, 14, 98, 181 }, 344
-- Everything this close to the middle, to each side, belongs to the dock. The shelves beside it start further out.
DockPlan.SIDE = 240

-- How long the bridge takes to swing, in seconds.
DockPlan.SWING = 2.5

-- The middle of the lift, half the width of its car, and how high its car stands at the hangar floor and each walkway.
DockPlan.LIFT_X, DockPlan.LIFT_Z, DockPlan.LIFT_HALF = 219, 34, 9.5
DockPlan.STOPS = { 0, 78.6, 150.6, 222.6 }
-- Studs per second.
local LIFT_SPEED = 40

local function ease(t: number): number
	local x = math.clamp(t, 0, 1)
	return x * x * (3 - 2 * x)
end

-- Whether someone at `at` is on the upper walkway, its landings or the bridge. Then the bridge is closed for them.
function DockPlan.isUp(at: Vector3): boolean
	return at.Y > DockPlan.HIGH - 1
		and at.Y < DockPlan.HIGH + 12
		and math.abs(at.X) < DockPlan.OUT + 45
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

-- Whether a mech at `at` could be on its way out of the dock, or back in.
function DockPlan.isNear(at: Vector3): boolean
	return math.abs(at.X) < DockPlan.SIDE and math.abs(at.Z) < DockPlan.BRIDGE - DockPlan.FRONT + DockPlan.CLEAR
end

-- How far a half of the bridge is turned, in radians, around its post. The model stands closed. `side` is 1 for the half
-- on the right and -1 for the one on the left, and `open` goes from 0 to 1.
function DockPlan.bridgeTurn(side: number, open: number): number
	return -side * math.pi / 2 * ease(open)
end

-- How far each leaf of the hangar door overlaps the next one, in studs, so no light shines through.
DockPlan.OVERLAP = 1

-- How far a leaf of the hangar door has come down. `leaf` counts from 1 for the one that ends highest to `leaves` for the
-- one that reaches the floor, and `height` is that of one leaf. `shut` goes from 0 to 1. They come down together, and
-- each one stops where it belongs.
function DockPlan.leafDrop(leaf: number, leaves: number, height: number, shut: number): number
	local step = if leaves > 1 then height - DockPlan.OVERLAP else height
	return step * math.min(leaf, leaves * shut)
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
