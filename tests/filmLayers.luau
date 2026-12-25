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
print("ok: the pictures of a crate's film flow into each other")
