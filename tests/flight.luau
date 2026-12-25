--!strict
local DomeShape = require("../src/server/DomeShape")
local Flight = require("../src/shared/Flight")
local SpeedLimit = require("../src/server/SpeedLimit")

local GRAVITY, STEP = 196.2, 1 / 240

-- Moves at `rise` studs a second for `burn` seconds out of `seconds`, and falls after that. Returns where the mech ends
-- up, how fast it rises then, its highest point and its fastest fall, and checks every move the way the server does.
local function fly(start: number, speed: number, rise: number, burn: number, seconds: number)
	local y, highest, fastest, last = start, start, 0, start
	local allowance = SpeedLimit.new()
	for tick = 1, math.round(seconds / STEP) do
		local flies = tick * STEP <= burn
		local goal = if flies then rise else -Flight.MAX_FALL
		local pull = Flight.pull(speed, goal, GRAVITY, STEP, flies)
		speed -= GRAVITY * STEP
		speed += math.clamp(goal - speed, -pull * STEP, pull * STEP)
		y += speed * STEP
		highest, fastest = math.max(highest, y), math.max(fastest, -speed)
		if tick % 60 == 0 then
			assert(SpeedLimit.allows(allowance, 0, y - last, 0.25, 150), "The server stopped a mech that flies fairly")
			last = y
		end
	end
	return y, speed, highest, fastest
end

-- Thrusters keep a mech climbing, from a standing start, out of a jump and out of a fall.
for _, rise in { 12, 75, 150 } do
	for _, speed in { 0, 140, -150 } do
		local y, last = fly(500, speed, rise, 20, 20)
		assert(math.abs(last - rise) < 1, `A mech lifted at {rise} rises at {last}`)
		assert(y > 500 + rise * 15 - 100, "A flying mech should keep climbing")
	end
end
-- They hold it where it is, and take it down at an even speed.
for _, speed in { 0, 150, -150 } do
	local y, last = fly(500, speed, 0, 20, 20)
	assert(last == 0 and y > 400 and y < 525, `A mech that holds its height went from 500 to {y}`)
end
local _, down = fly(1500, 75, -150, 8, 8)
assert(math.abs(down + 150) < 1, `It sinks at {-down}`)
-- Without anything that carries it a mech falls, but never so fast that it could fall through the ground.
local _, _, highest, fastest = fly(1500, 0, 150, 2, 12)
assert(highest < 1950 and fastest > 190 and fastest < 205, `It fell at {fastest}`)
-- Physics runs in small steps between frames, so a slow device has to brake before the frame that would go too fast.
for _, frame in { 1 / 60, 1 / 30, 1 / 15 } do
	local speed, worst = 0, 0
	for _ = 1, math.round(4 / frame) do
		local goal, pull = -200, Flight.pull(speed, -200, GRAVITY, frame)
		for _ = 1, math.round(frame / STEP) do
			speed -= GRAVITY * STEP
			speed += math.clamp(goal - speed, -pull * STEP, pull * STEP)
			worst = math.max(worst, -speed)
		end
	end
	assert(worst > 195 and worst <= 200 + 1e-6, `It fell at {worst} with {1 / frame} frames a second`)
end
-- A jump goes as high as its speed takes it.
local _, _, jumped = fly(0, 140, 0, 0, 1)
assert(math.abs(jumped - 140 ^ 2 / (2 * GRAVITY)) < 2, `It jumped {jumped} studs`)

-- DESIGN.md: a mech flies if its thrust is at least 20 times its weight. The starter mech weighs 165, a Junk thruster 10
-- with a thrust of 5,000, so one is enough for it, and four carry about 1,000. The lift counts 2.5 times as much, like
-- every speed, so the least one is 50.
local function lift(thrust: number, weight: number): number
	return thrust / weight * 2.5
end
assert(Flight.canFly(lift(5000, 175)) and Flight.canFly(lift(20000, 1000)) and not Flight.canFly(lift(20000, 1100)))
local FAR = math.huge
assert(Flight.aim(75, true, false, FAR) == 75, "Jump lifts it as fast as its thrusters can")
assert(Flight.aim(75, false, false, FAR) == 0, "It holds its height with no key held")
assert(Flight.aim(75, false, true, FAR) == -150 and Flight.aim(75, true, true, FAR) == -150, "Sink wins over jump")
-- One that is too heavy goes down whatever its pilot does, the faster the heavier it is, and slower than it would fall.
local last = 0
for _, weak in { 49.9, 40, 25, 10, 1 } do
	local drop = -Flight.aim(weak, true, false, FAR)
	assert(drop >= 10 and drop < 200 and drop > last, `With a lift of {weak} it sinks at {drop}`)
	assert(Flight.aim(weak, false, false, FAR) == -drop and Flight.aim(weak, false, true, FAR) <= -drop)
	last = drop
end
-- Nothing climbs past the highest place to fly, 1,800 studs over the arena, and lift fades on the way there.
assert(Flight.CEILING == 1800)
local feet = 1500
for _ = 1, 120 * 60 do
	feet += Flight.aim(150, true, false, 1800 - feet) / 60
end
assert(feet > 1790 and feet <= 1800, `It climbed to {feet}`)
assert(Flight.aim(150, false, false, -5) < 0 and Flight.aim(150, true, false, -5) < 0, "Above it, it comes back down")

-- Both domes: the arena is 16,000 studs wide, since Justin picked "2.5 times wider" on 2026-12-24, and the hangar's yard has
-- walls 3,202 from its middle and a dome that closes 1,600 studs up (docs/maps/giant-bay.md). Each starts 22 further out.
-- `over` is the highest thing under each dome that the biggest mech, 330 studs tall, has to fly over with room to spare, and how
-- far out that can stand. In the arena that is a hill of about 1,600 studs, and in the yard another mech like it on its pad.
local domes = {
	Arena = { radius = 8022, height = DomeShape.ARENA, over = { out = 6000, high = 1600 } },
	Yard = { radius = 3224, height = 1600 - DomeShape.BASE, over = { out = 2300 + 180, high = 330 } },
}
for name, dome in domes do
	local radius, height = dome.radius, dome.height
	-- It has no gaps: each ring starts where the last one ends, and neighbors meet along their whole height.
	local panels, corners = DomeShape.panels(radius, height), DomeShape.corners(radius, height)
	assert(#corners == #panels + 1)
	local reach = math.cos(math.pi / DomeShape.SIDES)
	for ring, panel in panels do
		local lowOut, highOut = corners[ring].out * reach, corners[ring + 1].out * reach
		local halfOut, halfUp = math.sin(panel.tilt) * panel.length / 2, math.cos(panel.tilt) * panel.length / 2
		assert(math.abs(panel.out + halfOut - lowOut) < 1e-6 and math.abs(panel.y - halfUp - corners[ring].y) < 1e-6)
		assert(
			math.abs(panel.out - halfOut - highOut) < 1e-6 and math.abs(panel.y + halfUp - corners[ring + 1].y) < 1e-6
		)
		assert(panel.width / 2 >= lowOut * math.tan(math.pi / DomeShape.SIDES) - 1e-6, "Neighbors leave a gap")
		-- Roblox can't make a part longer than this.
		assert(panel.width <= 2048 and panel.length + 12 <= 2048, "A panel is too big for one part")
	end
	assert(corners[#corners].out * 2 <= 2048, "The top is too big for one part")
	local function heightAt(out: number): number
		for ring, panel in panels do
			local low, high = corners[ring].out * reach, corners[ring + 1].out * reach
			if out <= low and out >= high then
				return corners[ring].y + (low - out) / math.tan(panel.tilt)
			end
		end
		return corners[#corners].y
	end
	local over = dome.over
	assert(heightAt(over.out) > over.high + 330 + 70, `{name}: only {heightAt(over.out)} studs high at {over.out}`)

	-- The server agrees with the panels about what is inside.
	for out = 0, radius - 22, 100 do
		local high = heightAt(out)
		assert(
			DomeShape.holds(radius, height, out, high - 1),
			`{name}: a mech under the dome at {out} counts as outside`
		)
		assert(
			not DomeShape.holds(radius, height, out, high + 400),
			`{name}: a mech above it at {out} counts as inside`
		)
	end
	-- DESIGN.md: the server puts a cheating player back. That includes one that sinks under the arena to hide. The lifts
	-- and the launch pads for 330-stud mechs go 352 studs down, so that far under the floor is still fine, anywhere.
	assert(
		DomeShape.holds(radius, height, radius + 200, 0),
		`{name}: a mech in the hall behind the wall counts as outside`
	)
	assert(DomeShape.holds(radius, height, 3000, -450), "A mech at the bottom of the arena's pit counts as outside")
	assert(
		DomeShape.holds(radius, height, radius, -352) and DomeShape.holds(radius, height, 0, -352),
		"A shaft is fine"
	)
	assert(not DomeShape.holds(radius, height, 0, -1000), "A mech far under the floor counts as inside")
	assert(not DomeShape.holds(radius, height, 3000, -500), "A mech under the outer ground counts as inside")
	assert(not DomeShape.holds(radius, height, 0, 0 / 0), "A broken height has to fail")
end
-- Flames and sounds while something carries it (jump, sink, flying). A mech too heavy to fly, with a lift under 50,
-- shows none while it holds jump, also while that counts as flying.
assert(Flight.lifting(100, true, false, false) and Flight.lifting(50, false, false, true))
assert(not Flight.lifting(100, false, false, false) and not Flight.lifting(100, true, true, false))
assert(not Flight.lifting(49, true, false, false) and not Flight.lifting(49, true, false, true))
assert(not Flight.lifting(0, true, false, false))

print(
	"ok: climbing, holding a height, sinking, too much weight, the highest place to fly, falls, jumps, and domes without gaps"
)
