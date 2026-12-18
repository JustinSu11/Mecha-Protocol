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
print("ok: the camera glides past scrap and never goes behind it")
