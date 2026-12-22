--!strict
-- In the Titles window the pilot stands beside the list, whole and with the title in view, as in the approved frame in
-- docs/screens/titles. A playtest found the title behind the heading and the body behind the list (HANDOFF D151).
local PilotFrame = require("../src/shared/PilotFrame")

-- Screens of the playtest, with Roblox's bar of 58 pixels at the top. The heading takes 52 below it.
type Case = { name: string, width: number, height: number, free: PilotFrame.Box }
local cases: { Case } = {
	{ name = "a PC", width = 1280, height = 720, free = { x = 0, y = 110, width = 848, height = 610 } },
	{ name = "a phone on its side", width = 800, height = 360, free = { x = 0, y = 110, width = 368, height = 250 } },
	{ name = "a small window", width = 684, height = 559, free = { x = 0, y = 110, width = 684, height = 212 } },
	{ name = "an upright phone", width = 360, height = 800, free = { x = 0, y = 110, width = 360, height = 333 } },
}
for _, case in cases do
	local free, width, height = case.free, case.width, case.height
	local scale = PilotFrame.scale(free, height)
	-- Where a point of the pilot is on the screen, `up` studs above the middle.
	local function at(up: number, pixels: number): (number, number)
		local right, lift = PilotFrame.shift(free, width, height, pixels)
		return width / 2 - right * pixels, height / 2 + (lift - up) * pixels
	end
	-- The words are 60 pixels tall. Their middle is 1.15 times that above a point 3 studs over the head, which is 1.5
	-- above the middle of the pilot. The feet are 3 below it.
	local x, feet = at(-3, scale)
	local _, hook = at(4.5, scale)
	assert(math.abs(x - free.x - free.width / 2) < 0.01, `{case.name}: the pilot isn't in the middle of the free part`)
	assert(hook - 99 >= free.y, `{case.name}: the heading covers the title`)
	assert(feet <= free.y + free.height, `{case.name}: the feet are cut off or behind the list`)
	assert(feet - hook >= 60, `{case.name}: the pilot is too small to see`)

	-- A wall close behind the camera makes everything bigger. The title still shows.
	_, hook = at(4.5, 4 * scale)
	assert(hook - 99 >= free.y, `{case.name}, by a wall: the heading covers the title`)
end

-- On an upright phone the clan window ends at half the height, and its card covered the pilot's face and tag. The camera
-- couldn't move up, because a dock's roof was in the way, so it turns instead (HANDOFF D143). Roblox's camera turns around
-- a point 1.5 studs above the middle of the pilot and sees 70 degrees.
local free: PilotFrame.Box = { x = 0, y = 401, width = 359, height = 397 }
local slope = math.tan(math.rad(35))
for degrees = -10, 50, 5 do
	local down = math.rad(degrees)
	-- Where a point of the pilot is on the screen, `up` studs above the middle, from a camera this far away.
	local function at(up: number, distance: number): number
		local turn = PilotFrame.tilt(free, 798, slope, distance, down, 1.5)
		local rise, ahead = (up - 1.5) * math.cos(down), distance - (up - 1.5) * math.sin(down)
		local above = rise * math.cos(turn) - ahead * math.sin(turn)
		return 399 - above / (rise * math.sin(turn) + ahead * math.cos(turn)) / slope * 399
	end
	local distance = PilotFrame.away(free, 798, slope, down, 1.5, 9, 24)
	assert(distance < 24, `{degrees} degrees down: the camera goes too far away`)
	assert(at(4.5, distance) - 99 >= 401, `{degrees} degrees down: the card covers the tag`)
	assert(at(-3, distance) <= 798, `{degrees} degrees down: the feet are cut off`)
	assert(at(-3, distance) - at(4.5, distance) >= 100, `{degrees} degrees down: the pilot is too small to see`)
	-- With a wall close behind the camera, the tag still shows.
	assert(at(4.5, 5) - 99 >= 401 - 0.01, `{degrees} degrees down, by a wall: the card covers the tag`)
end
print("ok: the pilot stands in the free part of the screen")
