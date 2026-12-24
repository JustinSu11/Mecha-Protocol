--!strict
-- How a mech tips over, as robots do in Robocraft: hard hits rock it, and one that leans too far falls onto its side.
-- After a short wait its pilot can right it. A tall or narrow mech tips more easily, a low, wide one less.
-- Pure, so it runs the same on the pilot's device, on the server for bots and in tests.
local Pace = require("./Pace")

local Tipping = {}

-- How hard a mech pulls itself back upright, and how quickly that settles. It rocks back in about two seconds.
local SPRING = 9
local DAMPING = 3.6
-- The longest step it takes at once, in seconds.
local LONGEST = 1 / 240
-- Hits add up to a stagger, which runs out by this share of itself each second. At 1, the mech falls over.
local DRAIN = 1 / 1.5
-- How much a hit as strong as this mech's whole health staggers it, when its feet stand as far apart as the middle of its
-- weight is high, and how fast it starts to lean from it, in radians per second. The lean shows how close it is to falling.
local STAGGER, KICK = 2.9, 13.5
-- Light hits, from fast guns, stop pushing a mech that already leans this far, in radians, or this fast that way, in radians per second.
local LIGHT_LEAN, LIGHT_SPEED = math.rad(12), 0.6
-- A mech that leans further than this falls over.
Tipping.FALL = math.rad(45)
-- Where it ends up: on its side.
Tipping.LIE = math.rad(90)
-- How fast it falls the rest of the way, in radians per second.
local FALL_SPEED = 2.5
-- How long it has to lie before its pilot can right it, and how long righting takes, in seconds.
Tipping.WAIT = 3
Tipping.RIGHT_TIME = 1
-- After getting up, nothing knocks it over for this many seconds, so it can't be kept on the ground.
Tipping.SAFE_TIME = 10

-- `safe` is for how many more seconds nothing knocks it over.
-- `stagger` points the way the hits push, and is 1 long when it falls.
-- `lean` points the way the top of the mech tips, flat, and is as long as the angle in radians.
export type State = { lean: Vector3, speed: Vector3, stagger: Vector3, lying: number?, righting: boolean, safe: number }

local FLAT = Vector3.new(1, 0, 1)

function Tipping.new(): State
	return { lean = Vector3.zero, speed = Vector3.zero, stagger = Vector3.zero, lying = nil, righting = false, safe = 0 }
end

-- Falls the way it is pushed.
local function fall(state: State, way: Vector3)
	state.lying, state.speed, state.stagger = 0, Vector3.zero, Vector3.zero
	state.lean = way * math.max(state.lean:Dot(way), 0.01)
end

-- A hit pushes the mech `way`, flat. `share` is how strong it is next to the mech's whole health, and `stance` the
-- mech's Stance stat: how far apart its feet stand for each stud its weight is up. A `light` hit only rocks it. A mech
-- that already lies there doesn't move.
function Tipping.push(state: State, way: Vector3, share: number, stance: number, light: boolean)
	local flat = way * FLAT
	if state.lying or state.righting or flat.Magnitude < 1e-3 or share <= 0 then
		return
	end
	flat = flat.Unit
	if light and (state.lean:Dot(flat) > LIGHT_LEAN or state.speed:Dot(flat) > LIGHT_SPEED) then
		return
	end
	state.speed += flat * KICK * share / stance
	if not light and state.safe <= 0 then
		state.stagger += flat * STAGGER * share / stance
		if state.stagger.Magnitude > 1 then
			fall(state, state.stagger.Unit)
		end
	end
end

-- How hard turning leans a mech out of the turn, for each g of sideways pull. A steady car in its hardest turn at full
-- speed leans about 25 degrees, and the most top-heavy one rolls over.
Tipping.SWAY = 3.6 / Pace

-- While it turns, the pull toward the middle of the turn, `pull` in studs per second squared, leans it outward over
-- `seconds`, as Robocraft's fast wheels are prone to tipping over. `gravity` is in studs per second squared.
function Tipping.sway(state: State, pull: Vector3, seconds: number, gravity: number, balance: number)
	if Tipping.isDown(state) then
		return
	end
	state.speed -= pull * Vector3.new(1, 0, 1) * Tipping.SWAY / gravity * seconds / math.max(balance, 0.05) ^ 2
end

-- Whether it lies on its side or gets up, so it can't drive, turn or fire its thrusters.
function Tipping.isDown(state: State): boolean
	return state.lying ~= nil or state.righting
end

-- Whether its pilot can right it now.
function Tipping.canRight(state: State): boolean
	return state.lying ~= nil and state.lying >= Tipping.WAIT and not state.righting
end

-- Whether it stands upright and still, so the state can be dropped.
function Tipping.isSettled(state: State): boolean
	return not Tipping.isDown(state)
		and state.safe <= 0
		and state.lean.Magnitude < 1e-3
		and state.speed.Magnitude < 1e-3
		and state.stagger.Magnitude < 1e-2
end

-- Call once per physics step. `right` is whether its pilot asks to get up.
function Tipping.step(state: State, seconds: number, right: boolean)
	local angle = state.lean.Magnitude
	local way = if angle > 1e-6 then state.lean.Unit else Vector3.xAxis
	if state.righting then
		angle -= seconds * Tipping.LIE / Tipping.RIGHT_TIME
		if angle <= 0 then
			state.lean, state.speed, state.lying, state.righting = Vector3.zero, Vector3.zero, nil, false
			state.safe = Tipping.SAFE_TIME
		else
			state.lean = way * angle
		end
		return
	end
	local lying = state.lying
	if lying then
		-- Vector3 keeps single precision, so it never lands exactly on the angle.
		if angle < Tipping.LIE - 1e-3 then
			state.lean = way * math.min(Tipping.LIE, angle + FALL_SPEED * seconds)
		else
			lying += seconds
			state.lying = lying
			if right and lying >= Tipping.WAIT then
				state.righting = true
			end
		end
		return
	end
	state.safe = math.max(0, state.safe - seconds)
	state.stagger *= math.exp(-DRAIN * seconds)
	-- In small steps, so the same hit tips a mech over on a slow device and on a fast one.
	local steps = math.max(1, math.ceil(seconds / LONGEST))
	local small = seconds / steps
	for _ = 1, steps do
		state.speed += (-SPRING * state.lean - DAMPING * state.speed) * small
		state.lean += state.speed * small
		if state.lean.Magnitude > Tipping.FALL then
			if state.safe > 0 then
				-- It catches itself.
				state.lean, state.speed = state.lean.Unit * Tipping.FALL, Vector3.zero
				continue
			end
			fall(state, state.lean.Unit)
			return
		end
	end
end

-- How the lean turns the mech, to put in front of the way it faces.
function Tipping.rotation(lean: Vector3): CFrame
	local angle = lean.Magnitude
	if angle < 1e-4 then
		return CFrame.identity
	end
	-- Turning about up × lean moves the top toward `lean`.
	local way = lean.Unit
	return CFrame.fromAxisAngle(Vector3.new(way.Z, 0, -way.X), angle)
end

return Tipping
