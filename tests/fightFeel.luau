--!strict
local FightFeel = require("../src/shared/FightFeel")

-- Getting hit flashes, harder for bigger hits, and never close to solid red.
assert(FightFeel.flash(0) == 0 and FightFeel.flash(-0.2) == 0, "Repairs must not flash")
assert(FightFeel.flash(0.001) >= 0.25, "A scratch has to show")
assert(FightFeel.flash(0.1) > FightFeel.flash(0.02))
assert(FightFeel.flash(1) == 0.7 and FightFeel.flash(0.5) == 0.7)

-- A flash is gone in well under a second.
local function after(strength: number, seconds: number): number
	for frame = 1, math.round(seconds * 60) do
		strength = FightFeel.fade(strength, 1 / 60, frame / 60)
	end
	return strength
end
assert(FightFeel.fade(0.7, 0, 0) == 0.7)
assert(after(0.7, 0.3) > 0 and after(0.7, 0.3) < 0.7)
assert(after(0.7, 0.8) < 1e-9 and after(0.25, 0.8) == 0)
-- Quick hits, five a second, make a steady glow. Blinking red more than three times a second can hurt some people.
assert(after(FightFeel.flash(0.001), 0.2) >= 0.25, "A machine gun's hits make the screen blink")
-- So do mechs that keep pushing each other, which trade a hit every half second. A hit can show a frame or two late.
assert(after(FightFeel.flash(0.001), 0.5 + 2 / 60) >= 0.25, "Two mechs that push each other make the screen blink")

-- The pulse only runs between the danger line and the explosion.
assert(FightFeel.pulse(1, 0) == 0 and FightFeel.pulse(0.41, 0.3) == 0)
assert(FightFeel.pulse(0.25, 0.3) == 0, "An exploded mech keeps no warning on screen")
for step = 0, 40 do
	local strength = FightFeel.pulse(0.3, step / 10)
	assert(strength >= 0.12 - 1e-9 and strength <= 0.24 + 1e-9, "The pulse left its range")
end
assert(FightFeel.pulse(0.4, 0) > 0, "The pulse starts at the danger line")
assert(FightFeel.pulse(0.3, 0) ~= FightFeel.pulse(0.3, 0.3), "The pulse has to move")
-- The heartbeat is heard once in each pulse, and only while it runs.
local beats, last = 0, nil
for step = 0, 99 do
	local beat = FightFeel.beat(0.3, step / 10)
	if beat ~= last then
		beats, last = beats + 1, beat
	end
end
assert(beats >= 7 and beats <= 9, `{beats} heartbeats in 10 seconds`)
assert(FightFeel.beat(1, 5) == nil and FightFeel.beat(0.2, 5) == nil)

-- The line under the crosshair stays on the screen at every cursor position, and only moves when it has to.
local width, height = 1274, 660
for x = 0, width, 7 do
	for y = 0, height, 3 do
		local middle, top = FightFeel.statusSpot(x, y, width, height, {})
		local fits = middle >= 90 and middle <= width - 90 and top >= 0 and top <= height - 20
		assert(fits, `It leaves the screen at {x}, {y}`)
		assert(top >= y + 34 or top + 20 <= y - 34, `It covers the crosshair at {x}, {y}`)
		if x >= 90 and x <= width - 90 and y + 54 <= height then
			assert(middle == x and top == y + 34, "It moved without a reason")
		end
	end
end
-- On an upright phone, Spot is where the line would be. A button beside it doesn't matter.
local spot = { left = 208, right = 256, top = 366, bottom = 414 }
local _, top = FightFeel.statusSpot(179.5, 327, 359, 718, { spot })
assert(top == 273, "The line has to go above the crosshair")
_, top = FightFeel.statusSpot(179.5, 327, 359, 718, { { left = 300, right = 348, top = 366, bottom = 414 } })
assert(top == 361, "A button beside the line moved it")
-- MACHINE GUN LOST stood under the weapon buttons of a short phone. It goes left of them, and else stays in the middle.
local kinds = { left = 340, right = 590, top = 60, bottom = 126 }
local middle = FightFeel.lostSpot(357, 124, 118, 20, kinds)
assert(middle + 118 / 2 < 340 and middle > 260, `It is still in the way at {middle}`)
assert(FightFeel.lostSpot(357, 200, 118, 20, kinds) == 357, "Weapon buttons above the line moved it")
assert(FightFeel.lostSpot(260, 124, 118, 20, kinds) == 260, "Weapon buttons beside the line moved it")
assert(FightFeel.lostSpot(357, 124, 118, 20, nil) == 357, "Nothing is in the way")
assert(
	FightFeel.lostSpot(100, 124, 180, 20, { left = 120, right = 300, top = 60, bottom = 126 }) == 90,
	"Off the screen"
)
-- On an upright phone of 360 by 800, BLINK covered the damage count and the energy beside the crosshair. They go to its
-- other side there. Sideways, the button is far enough away.
local blink = { left = 244, right = 298, top = 372, bottom = 426 }
assert(FightFeel.side(180, 52, 90, 370, 392, { spot, blink }) == -1, "BLINK covers the damage count")
assert(FightFeel.side(180, 55, 44, 415, 431, { blink }) == -1, "BLINK covers the energy")
assert(FightFeel.side(333, 52, 90, 157, 179, { { left = 490, right = 544, top = 160, bottom = 214 } }) == 1, "It moved")
assert(FightFeel.side(180, 52, 90, 370, 392, {}) == 1, "Nothing is in the way")
print("ok: the line under the crosshair stays on the screen, hit flashes fade and the low Power pulse stays in range")

-- A pilot whose gun broke off reads which kind, and without any gun left what they can still do.
local WeaponPick = require("../src/shared/WeaponPick")
local before = WeaponPick.guns({ "JunkCannon", "JunkMachineGun", "JunkMachineGun", "JunkRepairBeam" })
assert(#before == 3, "A repair beam harms nothing, so it isn't a gun")
local after = WeaponPick.guns({ "JunkMachineGun", "JunkRepairBeam" })
local gone = WeaponPick.lost(before, after)
assert(FightFeel.lostGuns(gone, #after, true, 1) == "2 GUNS LOST", "Many at once are one line")
assert(FightFeel.lostGuns({ "Cannon" }, 1, true, 1) == "CANNON LOST")
assert(FightFeel.lostGuns({}, 0, true, 1) == nil, "Nothing broke off")
local last = "CANNON LOST: NO GUNS LEFT\nRam them"
assert(FightFeel.lostGuns({ "Cannon" }, 0, true, 1) == last .. ", a kill repairs you")
assert(FightFeel.lostGuns({ "Cannon" }, 0, false, 1) == last .. ", or leave the arena to repair", "Practice arenas")
-- The first fight gives a new player's guns back within 0.2 seconds. The line only flashed (Studio, 2026-12-25).
assert(FightFeel.lostGuns({ "Cannon" }, 0, false, 0.2) == nil, "It waits for a repair")
-- A kill that repaired something says how much, for a moment.
assert(FightFeel.healed(2400.6, 0) == "Kill repair +2,400" and FightFeel.healed(2400, 10) == nil)
assert(FightFeel.healed(0, 0) == nil, "A whole mech has nothing to say")
-- A mech that never had a gun has lost none, so its crosshair stays away.
assert(WeaponPick.hasGun({ "Cannon" }) and not WeaponPick.hasGun({ "" }) and not WeaponPick.hasGun({ "RepairBeam" }))
