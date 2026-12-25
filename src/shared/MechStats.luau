--!strict
-- How a build moves. Speed comes from its movement parts against its weight, and turning from how far apart they sit.
local BodyParts = require("./BodyParts")
local BuildRules = require("./BuildRules")
local Flight = require("./Flight")
local LegSkin = require("./LegSkin")
local MechLayout = require("./MechLayout")
local Pace = require("./Pace")
local Parts = require("./Parts")
local Passives = require("./Passives")

local MechStats = {}

-- Speed is in studs per second and turnRate in radians per second.
-- Push is the extra speed from its thrusters on each side it can be steered to. Spin is how fast they turn it, in radians
-- per second, and negative is clockwise seen from above.
-- Jump is how fast its legs, a Spring or thrusters that push up throw the mech off the ground, in studs per second.
-- Skate is how it moves while it skates, or nothing if it can't.
-- Float is for how many seconds its legs let it hover after that, before it has to land again.
-- Fly is their lift, what thrusters that push up, rotors and wings lift divided by its weight: how fast they raise it
-- while jump is held, in studs per second. Under Flight.LEAST_LIFT it is too heavy to fly.
-- AirSpeed is how fast it goes while its rotors and wings fly it, and 0 without any. Speed is for the ground.
-- Glides says that wings do at least half of that lifting, so it flies where its pilot looks.
-- Climb is the share of its speed it keeps on a 45 degree slope.
-- Hold is how hard it holds its course. At 1 it speeds up, stops and resists a push at the normal rate.
-- Heft is how heavy it is for what carries it: 1 for the starter mech, more with more weight on each leg or wheel.
-- A mech with more heft starts and stops slower, and its body bounces slower and deeper.
-- Height is how far the middle of the grid sits above the ground.
-- Balance is 1 for a mech that stands steady, and less for one that is too tall for how far apart its feet are.
-- The feet are the box around everything that stands on the ground, from its lowest to its highest corner.
export type Steer = "car" | "tank" | "strafe"

-- The mech's own sides, so `ahead` is what the thrusters add while it is steered the way it faces.
export type Push = { ahead: number, back: number, left: number, right: number }

export type Stats = {
	speed: number,
	turnRate: number,
	weight: number,
	-- How much its movement parts carry at full speed.
	carry: number,
	push: Push,
	spin: number,
	jump: number,
	fly: number,
	airSpeed: number,
	glides: boolean,
	float: number,
	skate: Parts.Skate?,
	-- How the mech steers, as in Robocraft: "car" on nothing but wheels, "tank" on wheels and tracks with at least one
	-- track, and "strafe" on anything else, which walks any way and turns to the aim.
	steer: Steer,
	-- Whether it stands on nothing but legs, which crouch with the sink key, as Robocraft's mech legs do.
	crouch: boolean,
	climb: number,
	hold: number,
	heft: number,
	balance: number,
	-- How far apart its feet stand, front to back or side to side, whichever is less, for each stud that the middle of its
	-- weight is above the ground. A tall or narrow mech has less, and gets knocked over more easily.
	stance: number,
	-- The longest side of the box around it, in studs.
	size: number,
	height: number,
	-- How far a mech on nothing but rotors and wings floats above the ground, wherever they sit. 0 for
	-- anything else.
	hoverGap: number,
	feetLow: MechLayout.Vec,
	feetHigh: MechLayout.Vec,
	-- The box around everything that bounces with its steps, which is all but its movement parts.
	bodyLow: MechLayout.Vec,
	bodyHigh: MechLayout.Vec,
}

-- However far over, a mech keeps this share of its speed, so weight never stops it completely.
local SLOWEST_LOAD = 0.1
-- The starter mech's weight for each unit its legs can carry, and the least and most heft a mech can have.
local USUAL_LOAD = 165 / 240
local LEAST_HEFT, MOST_HEFT = 0.85, 1.5
local MAX_TURN_RATE = 2
-- The middle of a mech's weight can be this many times as high as its feet stand apart, front to back or side to side,
-- before it gets top-heavy. A higher one holds its course worse, down to the least balance.
local TALLEST, LEAST_BALANCE = 5, 0.6
-- The least and most a Stance stat can be.
local LEAST_STANCE, MOST_STANCE = 0.2, 2
-- Studs of air under a mech on rotors and wings.
MechStats.HOVER_GAP = 8
local MAX_PUSH = 80 * Pace
local JUMP_SCALE = 4
local MAX_JUMP = 140
-- Roblox's usual gravity, in studs per second squared.
local GRAVITY = 196.2
-- Turns thrust times distance, divided by weight, into radians per second.
local SPIN_SCALE = 0.00225
local MAX_SPIN = 8
-- The share of a spin that is left when anything but rotors and wings holds the ground.
local GRIP = 0.15
-- How well a mech on nothing but rotors and wings holds its course at least, with a hover stabilizer.
local STEADIED = 0.7
-- Slower spins than this are steered away, also by a mech that hardly turns.
local LEAST_SPIN = 0.3

-- Up to what carries it, weight costs nothing. Past it, speed falls with the square, as Robocraft's movement parts
-- take a big speed penalty when overloaded and are nearly stopped when far over.
local function loadShare(carry: number, weight: number): number
	return math.clamp((carry / weight) ^ 2, SLOWEST_LOAD, 1)
end

-- In a fight, `attached` says which parts are still on. Without it, every part counts. `known` is what MechLayout.place
-- gave for this build, for a caller that has it already.
function MechStats.of(build: BuildRules.Build, attached: { boolean }?, known: { MechLayout.Spot }?): Stats
	local spots = known or MechLayout.place(build)
	local keptParts: BuildRules.Build, keptSpots: { MechLayout.Spot } = {}, {}
	local feet: BuildRules.Build, feetSpots: { MechLayout.Spot } = {}, {}
	local body: BuildRules.Build, bodySpots: { MechLayout.Spot } = {}, {}
	local weight, carry, spread = 0, 0, 1
	local speed = math.huge
	local thrust: Push = { ahead = 0, back = 0, left = 0, right = 0 }
	local pushY, turn = 0, 0
	local moving, hovering, steady = 0, 0, 1
	local wheels, tracks, legs = 0, 0, 0
	-- What all rotors and wings hold together.
	local drift = 0
	-- How high all legs jump and how hard all movement parts hold their ground, added up.
	local leaps, firm = 0, 0
	local floats, floaters = 0, 0
	local climb = 1
	local canJump = true
	-- How many parts like spider legs it has, how many of them are left, and what the lost ones carried.
	local sharing, shared, lostCarry = 0, 0, 0
	-- All weights times how high they sit.
	local raised = 0
	-- The same for skating. Wheels and tracks just do what they always do, but a leg without skates can't
	-- join in.
	local walkers = 0
	local skaters, skateSpeed, skateHold, skateClimb = 0, math.huge, 0, 1
	-- What all rotors and wings lift, the wings' share of it, and the speed of the slowest one.
	local lifted, winged, airSpeed = 0, 0, math.huge
	-- Whether legs, wheels or tracks are left. Then rotors and wings only lift, and it stands on the ground as it would
	-- without them.
	local walks = false
	for index, placed in build do
		local part = Parts.list[placed.id]
		if not attached or attached[index] then
			walks = walks or (part.kind == "Movement" and not part.lifts)
		end
	end
	for index, placed in build do
		local part = Parts.list[placed.id]
		sharing += if part.shares then 1 else 0
		if attached and not attached[index] then
			lostCarry += if part.shares and part.carry then part.carry else 0
			continue
		end
		shared += if part.shares then 1 else 0
		table.insert(keptParts, placed)
		table.insert(keptSpots, spots[index])
		if BodyParts.has(placed.id) then
			table.insert(body, placed)
			table.insert(bodySpots, spots[index])
		end
		weight += part.weight
		raised += part.weight * spots[index].position.y
		if part.thrust then
			local back, position = spots[index].back, spots[index].position
			local x, z = -back.x * part.thrust, -back.z * part.thrust
			-- Each one only fires for its own side, so two that point opposite ways don't cancel out.
			thrust.right += math.max(0, x)
			thrust.left += math.max(0, -x)
			thrust.back += math.max(0, z)
			thrust.ahead += math.max(0, -z)
			-- Thrusters that push down do nothing, so they take no lift from the others either.
			pushY += math.max(0, -back.y * part.thrust)
			turn += position.z * x - position.x * z
		end
		steady = math.min(steady, part.steady or 1)
		if part.lifts and part.speed and part.carry then
			lifted += part.carry
			winged += if Parts.jobs[placed.id] == "Wing" then part.carry else 0
			airSpeed = math.min(airSpeed, part.speed)
		end
		if part.speed and part.carry and not (walks and part.lifts) then
			-- A mix of types moves at the speed of its slowest one.
			speed = math.min(speed, part.speed)
			carry += part.carry
			climb = math.min(climb, part.climb or 1)
			moving += 1
			local job = Parts.jobs[placed.id]
			wheels += if job == "Wheel" then 1 else 0
			tracks += if job == "Track" then 1 else 0
			legs += if LegSkin.JOBS[job] then 1 else 0
			canJump = canJump and not part.heavy
			hovering += if part.lifts then 1 else 0
			drift += part.hold or 0
			leaps += part.jump or 0
			firm += part.firm or 1
			local skate = part.skate
			skaters += if skate then 1 else 0
			walkers += if LegSkin.JOBS[Parts.jobs[placed.id]] and not skate then 1 else 0
			skateSpeed = math.min(skateSpeed, if skate then skate.speed else part.speed)
			skateHold += if skate then skate.hold else part.hold or 1
			skateClimb = math.min(skateClimb, if skate then skate.climb else part.climb or 1)
			if part.float then
				floats += part.float
				floaters += 1
			end
			table.insert(feet, placed)
			table.insert(feetSpots, spots[index])
			local spot = spots[index].position
			spread = math.max(spread, math.abs(spot.x), math.abs(spot.z))
		end
	end
	if shared > 0 and shared * 2 >= sharing then
		carry += lostCarry
	end
	local low, high = MechLayout.bounds(keptParts, keptSpots)
	local bodyLow, bodyHigh = low, high
	if #body > 0 then
		bodyLow, bodyHigh = MechLayout.bounds(body, bodySpots)
	end
	local function faster(thrust: number): number
		return math.min(thrust / weight * Pace, MAX_PUSH)
	end
	local spin = turn / weight * SPIN_SCALE * steady
	if moving == 0 or hovering < moving then
		spin *= GRIP
	end
	local hold = 1
	if moving > 0 and hovering == moving then
		hold = math.max(drift / hovering, if steady < 1 then STEADIED else 0)
	end
	local feetLow, feetHigh, balance, stance = low, high, 1, 1
	if moving > 0 then
		feetLow, feetHigh = MechLayout.bounds(feet, feetSpots)
		local apart = math.min(feetHigh.x - feetLow.x, feetHigh.z - feetLow.z)
		local steadiness = apart / (raised / weight - low.y)
		balance = math.clamp(steadiness * TALLEST, LEAST_BALANCE, 1)
		stance = math.clamp(steadiness, LEAST_STANCE, MOST_STANCE)
		hold *= firm / moving * balance
	end
	if Passives.count(build, "Anchor", attached) > 0 then
		hold *= Passives.ANCHOR_HOLD
	end
	local stats: Stats = {
		speed = 0,
		turnRate = 0,
		weight = weight,
		carry = carry,
		push = {
			ahead = faster(thrust.ahead),
			back = faster(thrust.back),
			left = faster(thrust.left),
			right = faster(thrust.right),
		},
		spin = math.clamp(spin, -MAX_SPIN, MAX_SPIN),
		-- A kick off the ground first, then a steady lift.
		jump = math.clamp(pushY / weight * JUMP_SCALE, 0, MAX_JUMP),
		-- A rotor or a wing lifts as much as it carries: a mech just that heavy gets the least lift that flies it.
		fly = math.clamp((math.max(pushY, 0) * Pace + Flight.LEAST_LIFT * lifted) / weight, 0, Flight.MAX_RISE),
		airSpeed = if lifted > 0 then airSpeed * loadShare(lifted, weight) else 0,
		glides = lifted > 0 and winged * 2 >= lifted,
		-- At least half of what carries the mech has to hover.
		float = if floaters > 0 and floaters * 2 >= moving then floats / floaters else 0,
		climb = if Passives.count(build, "Grip", attached) > 0 then 1 else climb,
		hold = hold,
		heft = 1,
		balance = balance,
		stance = stance,
		size = math.max(high.x - low.x, high.y - low.y, high.z - low.z),
		height = -low.y,
		-- One too heavy for what its rotors and wings carry sits on the ground, as Justin chose on 2026-12-21 for what floats.
		hoverGap = if moving > 0 and hovering == moving and weight <= carry then MechStats.HOVER_GAP else 0,
		feetLow = feetLow,
		feetHigh = feetHigh,
		bodyLow = bodyLow,
		bodyHigh = bodyHigh,
		crouch = moving > 0 and legs == moving,
		steer = if moving == 0 or wheels + tracks < moving then "strafe" elseif tracks > 0 then "tank" else "car",
	}
	if canJump and Passives.count(build, "Spring", attached) > 0 then
		stats.jump = math.max(stats.jump, Passives.SPRING_JUMP)
	end
	if carry > 0 then
		local load = loadShare(carry, weight)
		stats.speed = speed * load
		if skaters > 0 and walkers == 0 and skateSpeed > speed then
			stats.skate = {
				speed = skateSpeed * load,
				hold = hold * skateHold / moving,
				climb = if stats.climb == 1 then 1 else skateClimb,
			}
		end
		if canJump then
			-- Parts that can't jump weigh the others down, and so does too much weight.
			stats.jump = math.max(stats.jump, math.min(math.sqrt(2 * GRAVITY * leaps / moving * load), MAX_JUMP))
		end
		-- Faster feet don't turn a mech any faster.
		stats.turnRate = math.min(stats.speed / Pace / spread, MAX_TURN_RATE)
		if Passives.count(build, "Balance", attached) > 0 then
			stats.turnRate *= Passives.BALANCE_TURN
		end
		stats.heft = math.clamp(math.sqrt(weight / carry / USUAL_LOAD), LEAST_HEFT, MOST_HEFT)
	end
	-- Its movement parts steer against its thrusters. Only what they can't hold spins the mech, or one that loses the
	-- thrusters on one side couldn't aim anymore while it drives.
	if math.abs(stats.spin) < math.max(LEAST_SPIN, stats.turnRate) then
		stats.spin = 0
	end
	-- A mech on nothing but rotors and wings has no jump. The jump key takes it off at once.
	if lifted > 0 and not walks then
		stats.jump = 0
	end
	return stats
end

return MechStats
