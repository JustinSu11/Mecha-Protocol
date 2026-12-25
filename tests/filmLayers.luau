--!strict
-- The pictures behind the gun of a crate's film come only 15 times a second, and Justin asked on 2026-12-25 for a film
-- without visible steps. So each one flows into the next, evenly, and none of them ever jumps.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local function anything(): any
	return setmetatable({}, {
		__index = function()
			return anything
		end,
	})
end
local FilmLayers = luau.load(fs.readFile("src/client/FilmLayers.luau"), {
	environment = setmetatable({
		game = anything(),
		script = { Parent = anything() },
		UDim2 = { fromScale = function() end },
		require = function(): any
			return {
				clamp = function(x: number): number
					return math.clamp(x, 0, 1)
				end,
				SHAPE = 678 / 308,
				-- A track with two moments: when a picture was made, and now.
				at = function(track: any, x: number, column: number): number
					return if x == 0 then 0 else track[column + 1]
				end,
			}
		end,
	}, { __index = getfenv() }),
})()

local STEP, FIRST, COUNT = 1 / 15, 17.45, 36
local plate = { t = {}, step = STEP } :: any
for i = 1, COUNT do
	plate.t[i] = FIRST + (i - 1) * STEP
end
-- How much of each picture shows. The next one lies over the one of this moment.
local function shares(seconds: number): { [number]: number }
	local cell, share = FilmLayers.blend(plate, seconds)
	return { [cell] = 1 - share, [cell + 1] = if share > 0 then share else nil }
end
local before = shares(FIRST)
for i = 1, math.floor((COUNT * STEP) * 60) do
	local seconds = FIRST + i / 60
	local now, sum = shares(seconds), 0
	for cell, share in now do
		sum += share
		assert(cell >= 0 and cell < COUNT, `there is no picture {cell} at {seconds} s`)
		-- A sixtieth of a second is a quarter of a picture's time.
		local jump = math.abs(share - (before[cell] or 0))
		assert(jump < 0.26, `picture {cell} jumps by {jump} at {seconds} s`)
	end
	assert(math.abs(sum - 1) < 1e-6, `the pictures don't cover the sky at {seconds} s`)
	before = now
end
-- In the middle of its time a picture is alone.
local cell, share = FilmLayers.blend(plate, FIRST + 4.5 * STEP)
assert(cell == 4 and share < 1e-6 or cell == 3 and share > 1 - 1e-6, "a picture isn't clear in the middle of its time")

-- A picture is 1.12 times as wide and high as the screen, and moves, shrinks and turns with the camera until the next one
-- comes. In the third recording of 2026-12-25 one that turned by 1.5 degrees didn't reach two corners of the screen.
local SHAPE, LARGER = 678 / 308, 1.12
for _, turn in { -0.06, -0.026, 0, 0.026, 0.06 } do
	for _, grown in { -0.2, 0, 0.2 } do
		for _, moved in { { 0, 0 }, { 0.5, -0.5 }, { -0.03, 0.02 } } do
			local lie = FilmLayers.follow({ moved[1], moved[2], grown, turn } :: any, 0, 1)
			assert(lie.turn == turn, "a picture doesn't turn with the camera")
			for _, side in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
				-- The screen's corner in the picture's own axes.
				local x, y = side[1] * SHAPE / 2 - lie.x, side[2] / 2 - lie.y
				local along = x * math.cos(turn) + y * math.sin(turn)
				local across = y * math.cos(turn) - x * math.sin(turn)
				local isIn = math.abs(along) <= SHAPE * LARGER * lie.size / 2 + 1e-9
					and math.abs(across) <= LARGER * lie.size / 2 + 1e-9
				assert(
					isIn,
					`a corner of the screen is empty: turned {turn}, grown {grown}, moved {moved[1]}, {moved[2]}`
				)
			end
		end
	end
end
-- One that covers everything anyway lies just where the camera's move puts it.
local free = FilmLayers.follow({ 0.03, -0.02, 0.05, 0.01 } :: any, 0, 1)
local isExact = math.abs(free.x - 0.03) < 1e-9 and math.abs(free.y + 0.02) < 1e-9
assert(isExact and math.abs(free.size - math.exp(0.05)) < 1e-9, "a picture doesn't move with the camera")
print("ok: the pictures of a crate's film flow into each other and always cover the screen")
