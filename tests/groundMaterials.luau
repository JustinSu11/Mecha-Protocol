-- Every kind of ground on a map is a material that Roblox allows for terrain, and no two kinds share one, because terrain has
-- one color for each material. The list is Roblox's own (create.roblox.com/docs/reference/engine/enums/Material): with any
-- other material, building the map stops halfway. Brick, concrete, pavement and planks are missing here on purpose: Roblox
-- draws them as cubes, so a slope gets dark stairs (seen in Studio on 2026-12-26).
local fs = require("@lune/fs")

local ALLOWED = "Basalt Slate CrackedLava Limestone Cobblestone Rock Sandstone Grass "
	.. "LeafyGrass Sand Snow Mud Ground Asphalt Salt Ice Glacier"
local allowed = {}
for name in ALLOWED:gmatch("%a+") do
	allowed[name] = true
end

-- Two kinds of the first arena are the same sand on purpose.
local seen, count = {}, 0
for name, color in
	fs.readFile("models/map/arena_ground.luau"):gmatch("material = Enum%.Material%.(%a+), color = ([^\n]*)")
do
	assert(allowed[name], `{name} isn't a smooth terrain material`)
	assert(
		seen[name] == nil or seen[name] == color,
		`Two kinds of ground share {name}, so one gets the color of the other`
	)
	seen[name] = color
	count += 1
end
assert(count >= 13, `Only {count} kinds of ground were found`)
print(`ok: {count} kinds of ground, all of materials that terrain can have`)
