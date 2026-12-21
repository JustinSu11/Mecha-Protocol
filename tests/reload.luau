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

-- A machine gun fires as often as it says. Rounded up to the next message, it would only get 300 shots.
local gun = Parts.list.JunkMachineGun.gun
assert(gun and gun.cooldown == 0.15)
assert(math.abs(shots(gun.cooldown) - 400) <= 2, `A machine gun fired {shots(gun.cooldown)} shots in a minute`)
assert(math.abs(shots(2.5) - 24) <= 1)
-- A pause doesn't save up shots.
assert(Reload.next(10, 20, 0.15) == 20.15)

-- Spin-up goes from 20% slower to 25% faster in 2 seconds.
assert(Reload.spin(0) == 0.8 and Reload.spin(2) == 1.25 and Reload.spin(60) == 1.25)
assert(Reload.spin(1) > 0.8 and Reload.spin(1) < 1.25)
local spun = Reload.time(gun.cooldown, nil, Reload.spin(2), false)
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

-- As in Robocraft, guns of one kind stop adding fire past 4: eight machine guns fire as often as four.
assert(Reload.crowd(1) == 1 and Reload.crowd(4) == 1, "Up to four, each gun keeps its own reload")
assert(Reload.crowd(8) == 2, "Eight guns each reload twice as long")
local four = 4 / Reload.time(0.15, nil, 1 / Reload.crowd(4), false)
local eight = 8 / Reload.time(0.15, nil, 1 / Reload.crowd(8), false)
assert(near(four, eight), "Eight machine guns fire as many shots a second as four")
-- With a charge, the whole cycle stretches: eight launchers with a 1.5 s lock and 4 s between shots fire every 8 s each.
assert(near(Reload.time(2.5, 1.5, 1 / Reload.crowd(8), false) + 1.5, 8), "The lock counts in the stretched cycle")
