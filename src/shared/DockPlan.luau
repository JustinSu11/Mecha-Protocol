--!strict
-- The numbers of a mech dock that its solids (models/map/dock.luau) and its lift share. Everything is in the dock's own
-- axes: x along the bay, y up, -z towards the airlock, and 0 at the middle of the floor under the mech. The design is in
-- docs/maps/giant-bay.md.
local DockPlan = {}

-- A docked mech has this much room to each side of the middle, in studs. The biggest is 330 studs long.
DockPlan.CLEAR = 165
-- Everything this close to the middle, to each side, belongs to the dock. The shelves beside it start further out.
DockPlan.SIDE = 240

-- What the plinths along the walls of a hall are called (models/map/giant_bay.luau).
DockPlan.WALL_FOOT = "WallFoot"

-- The lift takes a pilot up to the head of their mech, as in MechWarrior 5, which Justin asked for on 2026-12-24. Its
-- platform goes up in a tower beside the way out and then slides towards the mech, so a pilot gets close to any of them.
-- The numbers are Claude's choice.
-- The middle of the tower.
DockPlan.LIFT_X, DockPlan.LIFT_Z = 215, -150
-- Half the width of the platform, and how high its floor is when it stands on the ground.
DockPlan.LIFT_HALF, DockPlan.LIFT_FLOOR = 9, 1.2
-- How far the platform slides out at most.
DockPlan.REACH = 190
-- The platform stops this far below the top of the mech, but never lower or higher than these.
local BELOW_TOP, LOWEST, HIGHEST = 15, 30, 320
-- How much room there is between the middle of the platform and the closest part of the mech.
local GAP = 26
-- What moves sideways: from just below the platform's floor to the top of its arm.
local UNDER, OVER = 2, 21
-- Studs per second, on average, and how hard it starts and stops at most, in studs per second squared.
local SPEED, PUSH = 70, 100

-- A part of the mech in the dock, in the dock's axes: its middle, and half its size.
export type Block = { at: Vector3, half: Vector3 }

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

-- Whether a mech at `at` that is this `long` is still in its dock, or so close that the lift would be in its way.
function DockPlan.isNear(at: Vector3, long: number): boolean
	local lift = math.abs(DockPlan.LIFT_Z) + 22
	return math.abs(at.X) < DockPlan.SIDE and math.abs(at.Z) < lift + long / 2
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

-- How far the lift goes up, and how far it slides out after that, for a mech made of these blocks.
function DockPlan.liftStop(blocks: { Block }): (number, number)
	local top = 0
	for _, block in blocks do
		top = math.max(top, block.at.Y + block.half.Y)
	end
	local floor = math.clamp(top - BELOW_TOP, LOWEST, HIGHEST)
	local x, z = DockPlan.LIFT_X, DockPlan.LIFT_Z
	local far = math.sqrt(x * x + z * z)
	local reach = DockPlan.REACH
	for _, block in blocks do
		local at, half = block.at, block.half
		-- The platform passes over everything that is lower.
		if at.Y + half.Y < floor - UNDER or at.Y - half.Y > floor + OVER then
			continue
		end
		for out = 0, reach do
			-- Where the middle of the platform is then, on its way to the middle of the dock.
			local left = 1 - out / far
			local besideX = math.max(math.abs(x * left - at.X) - half.X, 0)
			local besideZ = math.max(math.abs(z * left - at.Z) - half.Z, 0)
			if besideX * besideX + besideZ * besideZ < GAP * GAP then
				reach = math.max(out - 1, 0)
				break
			end
		end
	end
	return floor - DockPlan.LIFT_FLOOR, reach
end

local function moveTime(way: number): number
	return math.max(way / SPEED, math.sqrt(6 * way / PUSH))
end

-- How long the lift takes from the ground to such a stop, or back, in seconds.
function DockPlan.liftTime(height: number, reach: number): number
	return moveTime(height) + moveTime(reach)
end

-- How high the platform is and how far out, `elapsed` seconds after it left the ground for its stop, or left its stop
-- for the ground. It only slides at its full height, so it never meets a part of the mech that is lower.
function DockPlan.liftAt(height: number, reach: number, isUp: boolean, elapsed: number): (number, number)
	local passed = if isUp then elapsed else DockPlan.liftTime(height, reach) - elapsed
	local rises, slides = moveTime(height), moveTime(reach)
	return height * ease(passed / math.max(rises, 0.01)), reach * ease((passed - rises) / math.max(slides, 0.01))
end

return DockPlan
