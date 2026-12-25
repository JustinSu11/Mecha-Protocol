--!strict
-- How a missile flies after the mech it locked. The server and every device run the same flight: the server's decides
-- what is hit, and the others only draw it.
local Homing = {}

-- How fast a missile turns, in degrees a second. Starting value.
local TURN = 120

-- `left` is how many studs it can still fly. `block` is the part it was fired at, if it chases anything, and `mech` is
-- the mech that part was on.
export type Flight = {
	at: Vector3,
	way: Vector3,
	left: number,
	speed: number,
	block: BasePart?,
	mech: Instance?,
	-- The spot on that part it goes for, seen from the part. Its middle, unless several cubes share the block.
	spot: Vector3?,
}

function Homing.launch(from: Vector3, to: Vector3, range: number, speed: number, block: BasePart?): Flight
	return {
		at = from,
		way = (to - from).Unit,
		left = range,
		speed = speed,
		block = block,
		mech = block and block.Parent,
		spot = if block and block:GetAttribute("Cubes") then block.CFrame:PointToObjectSpace(to) else nil,
	}
end

-- Where the missile wants to go. When the part it chases broke off, it goes for the middle of the mech. It loses a mech
-- that cloaks, for good, and flies on straight.
local function goal(flight: Flight): Vector3?
	local block, mech = flight.block, flight.mech
	if mech and mech:GetAttribute("Cloaked") == true then
		flight.block, flight.mech = nil, nil
		return nil
	end
	if block and mech and block.Parent == mech and mech.Parent then
		return if flight.spot then block.CFrame * flight.spot else block.Position
	end
	local root = if mech and mech.Parent and mech:IsA("Model") then mech.PrimaryPart else nil
	return if root then root.Position else nil
end

-- Turns the direction `way` toward `to`, by `degrees` at most.
function Homing.turn(way: Vector3, to: Vector3, degrees: number): Vector3
	if to.Magnitude < 1e-3 then
		return way
	end
	local angle = math.acos(math.clamp(way:Dot(to.Unit), -1, 1))
	local most = math.rad(degrees)
	if angle <= most then
		return to.Unit
	end
	local side = to.Unit - way * way:Dot(to.Unit)
	-- With the target straight behind it, every side is as good.
	if side.Magnitude < 1e-3 then
		side = way:Cross(if math.abs(way.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis)
	end
	return (way * math.cos(most) + side.Unit * math.sin(most)).Unit
end

-- How much of the way from its real flight to its launch tube a missile still shows, after this many studs. The flight
-- starts in the middle of the launcher, between its tubes.
function Homing.beside(flown: number): number
	return math.clamp((24 - flown) / 20, 0, 1)
end

-- Where a missile shows up after `flown` studs, and which way it points. It leaves `tube` along `out`, the way the
-- launcher points, and then bends into its real flight, which is at `at` and goes along `way`.
function Homing.shown(at: Vector3, way: Vector3, flown: number, tube: Vector3, out: Vector3): (Vector3, Vector3)
	local share = Homing.beside(flown)
	return at:Lerp(tube + out * flown, share), way:Lerp(out, share).Unit
end

-- Flies on for `seconds`. Returns whether the flight is over, and what it hit, if anything.
function Homing.step(flight: Flight, seconds: number, params: RaycastParams): (boolean, RaycastResult?)
	local to = goal(flight)
	if to then
		flight.way = Homing.turn(flight.way, to - flight.at, TURN * seconds)
	end
	local stride = flight.way * math.min(flight.speed * seconds, flight.left)
	local hit = workspace:Raycast(flight.at, stride, params)
	if hit then
		flight.at = hit.Position
		return true, hit
	end
	flight.at += stride
	flight.left -= stride.Magnitude
	return flight.left <= 1e-3, nil
end

return Homing
