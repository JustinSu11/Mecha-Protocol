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

-- Two critics on 2026-12-26: the open sand showed at 0.72 to 0.75 of white where other games have 0.29 to 0.65, so it goes to 0.62 to
-- 0.65. A sand of 154, 124, 86 showed at 0.745 (measured in their pictures).
local function brightness(name: string): number
	local red, green, blue = tostring(seen[name]):match("fromRGB%((%d+), (%d+), (%d+)%)")
	assert(red and green and blue, `The first arena has no color for {name}`)
	return 0.2126 * assert(tonumber(red)) + 0.7152 * assert(tonumber(green)) + 0.0722 * assert(tonumber(blue))
end
local sand = brightness("Sand") / (0.2126 * 154 + 0.7152 * 124 + 0.0722 * 86) * 0.745
assert(sand >= 0.62 and sand <= 0.655, `The open sand shows at {sand} of white, not 0.62 to 0.65`)
-- Roblox draws a hard border between two materials, and with larger steps the ground looks like camouflage. Between the sand and the
-- red earth lies gravel, and each step is about 6%.
for _, step in { { "Sand", "Cobblestone" }, { "Cobblestone", "Sandstone" } } do
	local darker = 1 - brightness(step[2]) / brightness(step[1])
	assert(darker > 0 and darker <= 0.07, `{step[2]} is {math.round(darker * 100)}% darker than {step[1]}`)
end
print(`ok: {count} kinds of ground, all of materials that terrain can have`)
