--!strict
-- Flak is the answer to flying: its shells burst near a mech that is off the ground, and do little to one on it.
local Flak = {}

-- A mech counts as off the ground when its lowest point is more than this many studs above whatever is under it.
-- Higher than a hop on a Spring, lower than a jump on reverse-joint legs.
Flak.CLEARANCE = 25
-- A shell goes off this close to such a mech, as a share of how far its burst reaches: 5 of 8.5, as in Robocraft.
Flak.TRIGGER = 5 / 8.5

function Flak.isAirborne(gap: number): boolean
	return gap > Flak.CLEARANCE
end

-- Where along its path a shell bursts, or nothing if it flies past. `along` is how far down the path the mech is,
-- `off` how far to the side of it, and `length` how far the shell gets before it hits something.
function Flak.fuse(along: number, off: number, length: number, radius: number): number?
	if off > radius or along < -radius or along > length + radius then
		return nil
	end
	return math.clamp(along, 0, length)
end

-- Flak that keeps hitting hits harder, as Robocraft's did: each burst that damages a mech within STACK_WINDOW seconds
-- of the last one adds STACK_STEP to the next, up to STACK_MOST steps. A pause longer than that starts again from one.
-- The numbers are from Robocraft's last version, where a shell deals 12,500 and each step adds 6,276.
Flak.STACK_STEP = 0.5
Flak.STACK_MOST = 6
Flak.STACK_WINDOW = 1.5

export type Stack = { count: number, at: number }

-- How many steps a burst at `now` gets, after the bursts in `stack`.
function Flak.steps(stack: Stack?, now: number): number
	return if stack and now - stack.at <= Flak.STACK_WINDOW then stack.count else 0
end

-- What a burst at `now` that damaged a mech leaves for the next one.
function Flak.landed(stack: Stack?, now: number): Stack
	return { count = math.min(Flak.steps(stack, now) + 1, Flak.STACK_MOST), at = now }
end

-- Each target has its own stack, as in Robocraft: bursts on one mech don't make the next one on another hit harder.
-- Records a burst at `now` that damaged the mechs in `hurt`, and forgets stacks that ran out.
function Flak.record<T>(stacks: { [T]: Stack }, hurt: { [T]: boolean }, now: number)
	for target, stack in stacks do
		if now - stack.at > Flak.STACK_WINDOW then
			stacks[target] = nil
		end
	end
	for target in hurt do
		stacks[target] = Flak.landed(stacks[target], now)
	end
end

-- How many times its usual damage a burst with `steps` deals.
function Flak.boost(steps: number): number
	return 1 + Flak.STACK_STEP * steps
end

return Flak
