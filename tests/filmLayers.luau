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
				ease = function(x: number): number
					x = math.clamp(x, 0, 1)
					return x * x * (3 - 2 * x)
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

-- Where the film has as many pictures a second as the screen draws, each frame shows the next one, although frames come up to
-- three milliseconds early or late. In the fourth recording of 2026-12-25 the clouds went 13, 2, 11 and 2 pixels in turn.
for _, phase in { 0, 0.002, 0.008, 0.0165 } do
	local fast = { t = {}, step = 1 / 60 } :: any
	for i = 1, 120 do
		fast.t[i] = 5 + (i - 1) / 60
	end
	local last, at = -1, 0
	for frame = 0, 100 do
		local seconds = 5 + phase + frame / 60 + 0.003 * math.sin(frame * 2.4)
		local now = FilmLayers.next(fast, seconds, last, at)
		assert(frame < 2 or now == last + 1, `picture {now} comes after {last} at {seconds} s`)
		assert(
			math.abs(fast.t[now + 1] + 1 / 120 - seconds) < 1 / 60,
			`picture {now} is too early or late at {seconds} s`
		)
		last, at = now, seconds
	end
	-- After a stop of a tenth of a second, and at any other moment, it is the right one again.
	assert(math.abs(FilmLayers.next(fast, at + 0.1, last, at) - last - 6) <= 1, "the pictures come late after a stop")
	assert(FilmLayers.next(fast, 5.505, last, at) == 30, "a jump to another moment shows a wrong picture")
end
-- A screen that draws more often than there are pictures shows each one about as long as the others.
do
	local slow = { t = { 1, 1.1, 1.2, 1.3 }, step = 0.1 } :: any
	assert(
		FilmLayers.next(slow, 1.16, 0, 1.143) == 1 and FilmLayers.next(slow, 1.09, 0, 1.073) == 0,
		"a picture comes early"
	)
end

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

-- One run of pictures ends and the next one starts. For two frames both showed on 2026-12-25, and their light together was a flash.
local function run(first: number, count: number): any
	local made = { t = {}, step = 1 / 60 }
	for i = 1, count do
		made.t[i] = first + (i - 1) / 60
	end
	return made
end
local plates = { one = run(14.05, 20), two = run(14.05 + 20 / 60, 20), clouds = run(14.05, 40) }
plates.clouds.far = true
for i = 0, 159 do
	local seconds = 14.05 + i / 240 + 1e-3
	local shares = FilmLayers.shares({ "clouds", "one", "two" }, plates, seconds)
	local turn, waits = if i < 80 then "one" else "two", if i < 80 then "two" else "one"
	assert(shares.clouds == 1 and shares[turn] == 1 and not shares[waits], `{turn} isn't alone at {seconds} s`)
	assert(FilmLayers.next(plates[turn], seconds, -1, 0) >= 0, `nothing shows at {seconds} s`)
end
-- One that comes over the run before it covers it bit by bit, and until it does, that one stays.
plates.over = run(14.05 + 10 / 60, 40)
plates.over.comes = 0.4
local was = 0
for i = 0, 47 do
	local seconds = 14.05 + i / 60 + 1e-3
	local shares = FilmLayers.shares({ "one", "over" }, plates, seconds)
	local share = shares.over or 0
	assert(share >= was and share - was < 0.1, `the new pictures jump from {was} to {share} at {seconds} s`)
	assert(share == 1 or shares.one == 1 or i >= 20, `the old pictures are gone at {seconds} s`)
	assert(share < 1 or not shares.one, `two runs show at {seconds} s`)
	was = share
end

-- All sheets of the film together fill 1,742 MB, measured in Studio on 2026-12-26. That is more than a phone has. So each is only in
-- memory from a second before it shows, so that it is there in time, until it has shown.
local fast = run(20, 147)
fast.cols, fast.rows = 1, 2
for i = 0, 400 do
	local seconds = 18 + i / 60
	local first, last = FilmLayers.window(fast, seconds)
	assert(last - first < 60, `{last - first + 1} sheets are in memory at once at {seconds} s`)
	for _, soon in { 0, 0.5, 1 } do
		local shown = FilmLayers.next(fast, seconds + soon, -1, 0)
		local sheet = shown // 2 + 1
		assert(
			shown < 0 or sheet >= first and sheet <= last,
			`sheet {sheet} isn't there {soon} s before {seconds + soon} s`
		)
	end
	assert(seconds > 18.4 or first > last, `there are sheets at {seconds} s, long before the run`)
end
print("ok: the pictures of a crate's film flow into each other and always cover the screen")
