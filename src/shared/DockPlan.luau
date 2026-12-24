--!strict
-- The numbers of a mech dock that its solids (models/map/dock.luau) and its lift share. Everything is in the dock's own
-- axes: x along the bay, y up, -z towards the airlock, and 0 at the middle of the floor under the mech. The design is in
-- docs/maps/giant-bay.md.
local DockPlan = {}

-- A docked mech has this much room to each side of the middle, in studs. The biggest is 330 studs long.
DockPlan.CLEAR = 165
-- Everything this close to the middle, to each side, belongs to the dock. The shelves beside it start further out.
DockPlan.SIDE = 240

-- The lift takes a pilot up to the head of their mech, as in MechWarrior 5, which Justin asked for on 2026-12-24. Its
-- platform goes up in a tower beside the way out and then slides towards the mech, so a pilot gets close to a small one too.
-- The numbers are Claude's choice.
-- The middle of the tower.
DockPlan.LIFT_X, DockPlan.LIFT_Z = 215, -150
-- Half the width of the platform, and how high its floor is when it stands on the ground.
DockPlan.LIFT_HALF, DockPlan.LIFT_FLOOR = 9, 1.2
-- How far the platform slides out at most.
DockPlan.REACH = 190
-- The platform stops this far below the top of the mech, but never lower or higher than these.
local BELOW_TOP, LOWEST, HIGHEST = 15, 30, 320
-- How much room there is between the middle of the platform and the mech.
local GAP = 26
-- It starts to slide after this share of the way, when it is clear of the ground.
local SLIDE_FROM = 0.35
-- Studs per second, on average, and the shortest ride in seconds.
local SPEED, SHORTEST = 50, 1.5

local function ease(t: number): number
	local x = math.clamp(t, 0, 1)
	return x * x * (3 - 2 * x)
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

-- Whether a mech at `at` is still in its dock, or so close that the lift would be in its way.
function DockPlan.isNear(at: Vector3): boolean
	return math.abs(at.X) < DockPlan.SIDE and math.abs(at.Z) < 2 * DockPlan.CLEAR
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

-- How far the lift goes up, and how far it slides out, for a mech this wide and deep whose top is this high.
function DockPlan.liftStop(width: number, top: number, depth: number): (number, number)
	local height = math.clamp(top - BELOW_TOP, LOWEST, HIGHEST) - DockPlan.LIFT_FLOOR
	local x, z = DockPlan.LIFT_X, DockPlan.LIFT_Z
	local far = math.sqrt(x * x + z * z)
	local reach = 0
	while reach < DockPlan.REACH do
		-- Where the middle of the platform would be a stud further on its way to the middle of the dock.
		local left = 1 - (reach + 1) / far
		local besideX = math.max(math.abs(x * left) - width / 2, 0)
		local besideZ = math.max(math.abs(z * left) - depth / 2, 0)
		if math.sqrt(besideX * besideX + besideZ * besideZ) < GAP then
			break
		end
		reach += 1
	end
	return height, reach
end

-- How long the lift takes from the ground to such a stop, or back, in seconds.
function DockPlan.liftTime(height: number, reach: number): number
	return math.max(math.max(height, reach / (1 - SLIDE_FROM)) / SPEED, SHORTEST)
end

-- How high the platform is and how far out, `elapsed` seconds after it left the ground for its stop, or left its stop
-- for the ground.
function DockPlan.liftAt(height: number, reach: number, isUp: boolean, elapsed: number): (number, number)
	local way = math.clamp(elapsed / DockPlan.liftTime(height, reach), 0, 1)
	if not isUp then
		way = 1 - way
	end
	return height * ease(way), reach * ease((way - SLIDE_FROM) / (1 - SLIDE_FROM))
end

return DockPlan
