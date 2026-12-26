-- Nine critics on 2026-12-26 saw the ground of all maps as patches of paint with hard edges. One kind of loose ground has to fade
-- into the next over at least 40 studs, while a road keeps a clean edge.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

-- A flat map of 80 x 80 cells of 10 studs: sand in the west, a second ground in the east, and a road across both.
local SIDE, STEP, SAND, ROAD, SECOND = 81, 10, 1, 3, 8
local raw = buffer.create(SIDE * SIDE * 3)
for row = 0, SIDE - 1 do
	for column = 0, SIDE - 1 do
		local kind = if row >= 60 and row < 66 then ROAD elseif column < 40 then SAND else SECOND
		buffer.writeu8(raw, SIDE * SIDE * 2 + (SIDE - 1 - row) * SIDE + column, kind - 1)
	end
end

local source = string.gsub(fs.readFile("models/map/arena_ground.luau"), "return Ground%s*$", "readMap()\nreturn survey")
local survey = luau.load(source, {
	injectGlobals = true,
	environment = {
		game = {
			GetService = function()
				return {
					Base64Decode = function() end,
					DecompressBuffer = function()
						return raw
					end,
				}
			end,
		},
		script = { Parent = { Map = "Map", Data1 = "Data" } },
		require = function(name)
			return if name == "Data" then "" else { side = SIDE, step = STEP, unit = 1, parts = 1 }
		end,
		Enum = roblox.Enum,
		Color3 = roblox.Color3,
	},
})()

-- How much of each column of cells is the second ground, away from the road.
local CELL = 4
local share, rows = {}, 0
survey(20, 179, 20, 119, function(x, z, _, kind)
	assert(kind == SAND or kind == SECOND, `Ground of the kind {kind} came from nowhere`)
	share[x] = (share[x] or 0) + if kind == SECOND then 1 else 0
	rows = math.max(rows, z - 19)
end)
local first, last
for x = 20, 179 do
	local part = share[x] / rows
	if part > 0.1 and part < 0.9 then
		first, last = first or x, x
	end
	local far = math.abs((x + 0.5) * CELL - 400)
	assert(far < 120 or part == if x < 100 then 0 else 1, `Ground from the other side lies {far} studs over the border`)
end
assert(first, "The border between two kinds of loose ground is one hard line")
local wide = (last - first + 1) * CELL
assert(wide >= 40, `One kind of ground fades into the next over only {wide} studs`)

-- The road: rows 60 to 65 of the map, 600 to 660 studs from the south edge of the picture.
survey(20, 179, 140, 175, function(x, z, _, kind)
	local along = (z + 0.5) * CELL
	assert((kind == ROAD) == (along > 600 and along < 660), `The road's edge is frayed at {x}, {along}: kind {kind}`)
end)

print(`ok: loose ground fades over {wide} studs, and roads keep their edge`)
