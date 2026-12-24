--!strict
local DomeShape = require("../src/server/DomeShape")
local Flight = require("../src/shared/Flight")
local SpeedLimit = require("../src/server/SpeedLimit")

local GRAVITY, STEP = 196.2, 1 / 240

-- Flies with the thrusters on for `burn` seconds out of `seconds`. Returns where the mech ends up, how fast it rises
-- then, its highest point and its fastest fall, and checks every move the way the server does.
local function fly(start: number, speed: number, rise: number, burn: number, seconds: number)
	local y, highest, fastest, last = start, start, 0, start
	local allowance = SpeedLimit.new()
	for tick = 1, math.round(seconds / STEP) do
		local goal, pull = Flight.vertical(speed, if tick * STEP <= burn then rise else 0, GRAVITY, STEP)
		speed -= GRAVITY * STEP
		speed += math.clamp(goal - speed, -pull * STEP, pull * STEP)
		y += speed * STEP
		highest, fastest = math.max(highest, y), math.max(fastest, -speed)
		if tick % 60 == 0 then
			assert(SpeedLimit.allows(allowance, 0, y - last, 0.25, 60), "The server stopped a mech that flies fairly")
			last = y
		end
	end
	return y, speed, highest, fastest
end

-- Holding boost keeps a mech climbing, from a standing start, out of a jump and out of a fall.
for _, rise in { 5, 30, 60 } do
	for _, speed in { 0, 140, -150 } do
		local y, last = fly(500, speed, rise, 20, 20)
		assert(math.abs(last - rise) < 1, `A mech lifted at {rise} rises at {last}`)
		assert(y > 500 + rise * 15 - 100, "A flying mech should keep climbing")
	end
end
-- Letting go drops it, but never so fast that it could fall through the ground.
local _, _, highest, fastest = fly(1500, 0, 60, 2, 12)
assert(highest < 1700 and fastest > 190 and fastest < 205, `It fell at {fastest}`)
-- Physics runs in small steps between frames, so a slow device has to brake before the frame that would go too fast.
for _, frame in { 1 / 60, 1 / 30, 1 / 15 } do
	local speed, worst = 0, 0
	for _ = 1, math.round(4 / frame) do
		local goal, pull = Flight.vertical(speed, 0, GRAVITY, frame)
		for _ = 1, math.round(frame / STEP) do
			speed -= GRAVITY * STEP
			speed += math.clamp(goal - speed, -pull * STEP, pull * STEP)
			worst = math.max(worst, -speed)
		end
	end
	assert(worst > 195 and worst <= 200 + 1e-6, `It fell at {worst} with {1 / frame} frames a second`)
end
-- Without boost a jump is the same as before.
local _, _, jumped = fly(0, 140, 0, 0, 1)
assert(math.abs(jumped - 140 ^ 2 / (2 * GRAVITY)) < 2, `It jumped {jumped} studs`)

-- The dome has no gaps: each ring starts where the last one ends, and neighbors meet along their whole height.
-- The arena is 16,000 studs wide, since Justin picked "2.5 times wider" on 2026-12-24, and the dome starts 22 further out.
local RADIUS = 8022
local panels, corners = DomeShape.panels(RADIUS), DomeShape.corners(RADIUS)
assert(#corners == #panels + 1)
local reach = math.cos(math.pi / DomeShape.SIDES)
for ring, panel in panels do
	local lowOut, highOut = corners[ring].out * reach, corners[ring + 1].out * reach
	local halfOut, halfUp = math.sin(panel.tilt) * panel.length / 2, math.cos(panel.tilt) * panel.length / 2
	assert(math.abs(panel.out + halfOut - lowOut) < 1e-6 and math.abs(panel.y - halfUp - corners[ring].y) < 1e-6)
	assert(math.abs(panel.out - halfOut - highOut) < 1e-6 and math.abs(panel.y + halfUp - corners[ring + 1].y) < 1e-6)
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
-- The highest hill is about 1,600 studs high and can stand 6,000 studs out. The biggest mech, 330 studs tall, has to fit above it.
assert(heightAt(6000) > 1600 + 330 + 70, `The dome is only {heightAt(6000)} studs high over the hills`)

-- The server agrees with the panels about what is inside.
for out = 0, 8000, 100 do
	assert(DomeShape.holds(RADIUS, out, heightAt(out) - 1), `A mech under the dome at {out} counts as outside`)
	assert(not DomeShape.holds(RADIUS, out, heightAt(out) + 400), `A mech above the dome at {out} counts as inside`)
end
assert(DomeShape.holds(RADIUS, 8200, 0), "Mechs in the airlocks are below the dome")
-- DESIGN.md: the server puts a cheating player back. That includes one that sinks under the arena to hide. The lifts
-- of the new arena for 330-stud mechs start 352 studs down, so that far under the floor is still fine, anywhere.
assert(
	DomeShape.holds(RADIUS, 3400, -352) and DomeShape.holds(RADIUS, 0, -352),
	"An airlock's shaft is an honest place"
)
assert(not DomeShape.holds(RADIUS, 0, -1000), "A mech far under the arena counts as inside")
assert(not DomeShape.holds(RADIUS, 3000, -500), "A mech under the outer ground counts as inside")
assert(not DomeShape.holds(RADIUS, 0, 0 / 0), "A broken height has to fail")
print("ok: climbing, hovering out of a fall, the fastest fall, jumps, and a dome without gaps")
