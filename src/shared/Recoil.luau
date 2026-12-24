--!strict
-- How guns kick back when they fire and how a mech's body rocks when it fires or gets hit. Looks only: aim, damage and
-- movement never change. The numbers are Claude's picks, to tune in playtests.
local Parts = require("./Parts")

local Recoil = {}

-- A shot of this much damage counts as a heavy one, like a Junk-Grade Rebar Rifle.
local HEAVY = 300
-- How far a gun's model slides back along its barrel, as a share of its length: the least for any shot and the most.
local LEAST_KICK, MOST_KICK = 0.03, 0.15
-- How far its muzzle tips up for each share of its length it slid back, in radians.
local CLIMB = 0.6
-- How far a heavy shot tips its own mech's body back, and how far a heavy hit rocks the mech it hits, in radians. A
-- mech with more heft rocks less, and nothing rocks further than `MOST_ROCK`.
Recoil.FIRE_ROCK = math.rad(1.5)
Recoil.HIT_ROCK = math.rad(2.5)
Recoil.MOST_ROCK = math.rad(4)

-- How heavy a shot is next to a heavy one, 1 for a heavy one. It grows slower than damage, so a light gun still shows.
local function weight(damage: number): number
	return math.sqrt(math.max(damage, 0) / HEAVY)
end

-- The damage of one shot of this gun, all pellets together.
function Recoil.shotDamage(gun: Parts.Gun): number
	return gun.damage * (gun.pellets or 1)
end

-- How far a gun's model slides back when it fires, in studs, and how far its muzzle tips up, in radians. `length` is
-- how long its block is. Fists punch instead, and a repair beam doesn't kick.
function Recoil.kick(gun: Parts.Gun, length: number): (number, number)
	if gun.punch or gun.mend then
		return 0, 0
	end
	local share = math.clamp(LEAST_KICK + (MOST_KICK - LEAST_KICK) * weight(Recoil.shotDamage(gun)), 0, MOST_KICK)
	return share * length, share * CLIMB
end

-- The same as a move in the space of the gun's model, where -Z is along the barrel. `shown` is how the model is turned in the
-- world. Its muzzle tips up also when the model lies on its side, as on the roof, or hangs upside down.
function Recoil.move(shown: CFrame, back: number, climb: number): CFrame
	local sky = shown:VectorToObjectSpace(Vector3.yAxis)
	local across = -Vector3.zAxis:Cross(sky)
	-- Straight up and down have no higher side.
	local around = if across.Magnitude > 0.01 then across.Unit else Vector3.xAxis
	return CFrame.new(0, 0, back) * CFrame.fromAxisAngle(around, climb)
end

-- How far a body rocks, in radians, for a shot of `damage` with `peak` for a heavy one, on a mech with `heft`.
function Recoil.rock(damage: number, peak: number, heft: number): number
	return math.min(peak * weight(damage) / math.max(heft, 0.1), Recoil.MOST_ROCK)
end

-- When a mech explodes it blows apart into its parts, like a robot in Robocraft. Each part flies away from the middle
-- of the mech and up: how fast at most, in studs per second, and how fast it tumbles at most, in radians per second.
-- The slowest part flies `SLOWEST` as fast as the fastest one.
Recoil.SCATTER_OUT, Recoil.SCATTER_UP, Recoil.SCATTER_SPIN = 45, 55, 3
local SLOWEST = 0.5

-- How fast a part flies off when its mech explodes, in studs per second, along x, y and z. `x` and `z` are where it
-- sits, measured from the middle of the mech, and `roll` a random number from 0 to 1 that makes each part different.
function Recoil.scatter(x: number, z: number, roll: number): (number, number, number)
	local far = math.sqrt(x * x + z * z)
	local share = SLOWEST + (1 - SLOWEST) * math.clamp(roll, 0, 1)
	-- A part in the very middle goes straight up.
	local outX, outZ = if far > 1e-3 then x / far else 0, if far > 1e-3 then z / far else 0
	return outX * Recoil.SCATTER_OUT * share, Recoil.SCATTER_UP * share, outZ * Recoil.SCATTER_OUT * share
end

-- Which parts fly off when a mech explodes, by their place in the build. True for a part that was still attached and
-- has to break off first, false for one that the lethal hit broke off a moment before. `attached` is what is still on
-- the mech and `lost` what the lethal hit broke off. Parts lost earlier in the fight already lie still and stay there.
function Recoil.flying(attached: { boolean }, lost: { number }): { [number]: boolean }
	local flying: { [number]: boolean } = {}
	for index, isOn in attached do
		if isOn then
			flying[index] = true
		end
	end
	for _, index in lost do
		flying[index] = false
	end
	return flying
end

return Recoil
