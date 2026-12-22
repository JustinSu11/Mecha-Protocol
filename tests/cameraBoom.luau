--!strict
local CameraBoom = require("../src/shared/CameraBoom")

local STEP = 1 / 60
local TIMES = { 0.15, 0.3, 0.45, 0.6 }

-- Drives past scrap that blocks everything past 140 studs from second 1 to second 2.
local function clearAt(time: number): number
	return if time >= 1 and time < 2 then 140 else 320
end
local length, biggest = 320, 0
for frame = 0, 60 * 5 do
	local now = frame * STEP
	local ahead: { CameraBoom.Ahead } = {}
	for _, time in TIMES do
		table.insert(ahead, { time = time, clear = clearAt(now + time) })
	end
	local new = CameraBoom.next(length, 320, clearAt(now), ahead, STEP)
	assert(new <= clearAt(now), "The camera went behind the scrap")
	biggest = math.max(biggest, math.abs(new - length))
	length = new
end
assert(biggest < 10, `The camera jumped {biggest} studs in one frame`)
assert(length > 319, "The camera didn't come back")

-- A wall that nothing warned about still wins, and zooming in is never delayed.
assert(CameraBoom.next(320, 320, 50, {}, STEP) == 50)
assert(CameraBoom.next(320, 200, 320, {}, STEP) == 200)

-- At the end of a lift ride, Roblox's camera snapped from 113.6 to 1.1 studs while the shaft was clear for 145.
local zoom = 200
length = 75.4
for _, distance in { 113.6, 1.1, 79, 1.1, 200 } do
	zoom = CameraBoom.zoom(zoom, distance, 140, true)
	local new = CameraBoom.next(length, zoom, 145, {}, STEP)
	assert(zoom == 200 and new >= length, "The camera jumped into the mech on the lift")
	length = new
end
assert(CameraBoom.zoom(200, 1.1, 140, false) == 140, "Closer than the closest zoom is never the player's choice")
assert(CameraBoom.zoom(300, 200, 140, false) == 200 and CameraBoom.zoom(200, 300, 140, true) == 300)
-- A car on hills tilts, so every quarter of a second the camera learns that it reaches a few studs higher or lower. In
-- Studio, on 2026-12-22, the view jumped 3 studs in one frame. It moves smoothly now, and still gets there.
do
	local top, most = 20, 0
	for frame = 1, 120 do
		local now = CameraBoom.settle(top, if frame // 15 % 2 == 0 then 23 else 20, 1 / 60)
		most = math.max(most, math.abs(now - top))
		top = now
	end
	assert(most < 0.2, `The view jumped {most} studs in one frame`)
	for _ = 1, 120 do
		top = CameraBoom.settle(top, 30, 1 / 60)
	end
	assert(math.abs(top - 30) < 0.1, `After two seconds the camera is still {30 - top} studs off`)
end
print("ok: the camera glides past scrap and never goes behind it")
