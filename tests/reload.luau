--!strict
local Parts = require("../src/shared/Parts")
local Reload = require("../src/shared/Reload")

-- Holds the trigger for a minute, with a message every 0.1 seconds, and counts the shots.
local function shots(length: number): number
	local count, readyAt = 0, 0
	for step = 1, 600 do
		local now = 100 + step / 10
		if now >= readyAt then
			readyAt = Reload.next(readyAt, now, length)
			count += 1
		end
	end
	return count
end

-- A gun fires as often as it says. Rounded up to the next message, one with a reload of 0.15 seconds would only get 300
-- shots.
assert(math.abs(shots(0.15) - 400) <= 2, `A gun fired {shots(0.15)} shots in a minute`)
assert(math.abs(shots(2.5) - 24) <= 1)
-- A pause doesn't save up shots.
assert(Reload.next(10, 20, 0.15) == 20.15)

-- Spin-up goes from 20% slower to 25% faster in 2 seconds.
assert(Reload.spin(0) == 0.8 and Reload.spin(2) == 1.25 and Reload.spin(60) == 1.25)
assert(Reload.spin(1) > 0.8 and Reload.spin(1) < 1.25)
local spun = Reload.time(0.15, nil, Reload.spin(2), false)
assert(math.abs(shots(spun) - 500) <= 3, "A spun up gun doesn't fire 25% faster")

-- The barrels reach their full speed when the gun does, and stop again.
local turning = 0
for _ = 1, 120 do
	turning = Reload.wind(turning, true, 1 / 60)
end
assert(turning > 0.99 and turning <= 1, `The barrels turn at {turning} of their speed after 2 seconds`)
assert(Reload.wind(turning, false, 1) < 0.51 and Reload.wind(turning, false, 5) == 0)

-- A gun that was silent and out of view for 5 seconds starts from a stop, and one that keeps firing doesn't slow down.
assert(Reload.turning(1, 5.012, 5.012, 0.4) == 0)
assert(math.abs(Reload.turning(0.5, 0.1, 0.19, 0.4) - 0.55) < 1e-6)
assert(math.abs(Reload.turning(0.5, 0.1, 3, 0.4) - 0.45) < 1e-6)
-- Three shots, and then out of view for 0.8 seconds: it was still speeding up when it left.
local partly = Reload.turning(0.3, 0.795, 0.998, 0.4) * 22
assert(math.abs(partly - 2.19) < 0.01, `The barrels came back at {partly} radians a second`)

-- Overclock takes 5% off the whole time between two shots, charge included.
assert(math.abs(Reload.time(2.5, nil, 1, true) - 2.375) < 1e-9)
assert(math.abs(Reload.time(1, 1.5, 1, true) + 1.5 - 2.375) < 1e-9)
assert(Reload.time(2.5, nil, 1, false) == 2.5)
print("ok: reloads while the trigger is held, Spin-up and Overclock")

-- Guns of one kind take turns. Three cannons with a 2.5 second reload fire at 0, 0.83 and 1.67 seconds.
local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end
assert(Reload.turn(1, 3, 2.5) == 0, "The first gun fires at once")
assert(near(Reload.turn(2, 3, 2.5), 2.5 / 3), "The second a third of a reload later")
assert(near(Reload.turn(3, 3, 2.5), 2.5 * 2 / 3), "The third two thirds later")
assert(Reload.turn(1, 1, 6) == 0, "A gun alone fires at once")

-- DESIGN, "Balance from Robocraft": with one machine gun a mech has 34% of the fire of four, with two 56%, with three
-- 78%, and eight fire as often as four.
local gun = assert(Parts.list.JunkMachineGun.gun)
local function fire(count: number): number
	return count / Reload.time(gun.cooldown, nil, 1 / Reload.crowd(count, gun), false)
end
assert(near(fire(1), 1 / 0.294), "A gun alone keeps its own reload")
for count, share in { 0.34, 0.56, 0.78, 1, 1, 1, 1, 1 } do
	assert(near(fire(count) / fire(4), share), `{count} machine guns have {fire(count) / fire(4)} of the fire of four`)
end
-- Two railguns already fire as often as railguns ever do.
local rail = assert(Parts.list.JunkRailgun.gun)
assert(near(2 / Reload.crowd(2, rail), 4 / Reload.crowd(4, rail)) and near(2 / Reload.crowd(2, rail), 1 / 0.7))

-- With a charge, the whole cycle stretches: a cannon with a 0.9 s charge that is three times as slow in a crowd fires
-- every 4.5 s instead of 1.5.
assert(near(Reload.time(0.6, 0.9, 1 / 3, false) + 0.9, 4.5), "The charge counts in the stretched cycle")
-- A missile launcher locks once, when the trigger goes down, so its lock isn't part of the time between two shots.
local missile, charger = assert(Parts.list.JunkMissile.gun), assert(Parts.list.StreetCannon.gun)
assert(missile.charge == 2.5 and Reload.charge(missile) == 0 and Reload.charge(charger) == 0.9)
