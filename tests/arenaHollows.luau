-- Pictures from Roblox on 2026-12-26: stones hung in the air at cliff edges, and cliffs had black holes. No mech fits into a
-- hollow of under 50 studs, and a cell that is hardly filled and has air under it shows as a crumb.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local source = string.gsub(fs.readFile("models/map/arena_ground.luau"), "return Ground%s*$", "return settle")
local settle = luau.load(source, {
	injectGlobals = true,
	environment = {
		game = { GetService = function() end },
		script = { Parent = {} },
		require = function()
			return { side = 1 }
		end,
		Enum = require("@lune/roblox").Enum,
		Color3 = require("@lune/roblox").Color3,
	},
})()

-- One column of 40 cells of 4 studs: the ground, then rock over a hollow of 40 studs, far above it a ledge, and a crumb.
local fill, materials = {}, {}
for y = 1, 40 do
	local isRock = y <= 5 or (y >= 16 and y <= 18) or y >= 34 and y <= 36
	fill[y], materials[y] = { if isRock then 1 elseif y == 25 then 0.2 else 0 }, { "Rock" }
end
local ground, runs = settle(fill, materials, 1, 40)
for y = 6, 15 do
	assert(fill[y][1] == 1, `The hollow under the rock is still open at cell {y}`)
end
assert(ground == 18, `The rock over the hollow stands on the ground now, up to cell {ground}`)
assert(fill[25][1] == 0, "A crumb hangs in the air")
assert(#runs == 1 and runs[1][1] == 34 and runs[1][2] == 36, "A high overhang stays, and is checked for what holds it")

-- A column whose lowest cells are empty, with rock far above them: without a floor, the arena has a hole there.
for y = 1, 40 do
	fill[y][1], materials[y][1] = if y >= 25 and y <= 30 then 1 else 0, "Rock"
end
ground = settle(fill, materials, 1, 40)
assert(ground >= 1 and fill[1][1] == 1, "A column has no floor, and a mech falls out of the arena")
print("ok: cliffs have no low hollows and no crumbs, and every column has a floor")
