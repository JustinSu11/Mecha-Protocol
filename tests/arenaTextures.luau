-- The arena's metal and rock keep the color of the part or the ground on every player's screen. See-through places in a
-- picture only do that with the Overlay mode, a Studio beta that turned yellow cranes and rock ground nearly black.
local fs = require("@lune/fs")

local materials = fs.readFile("models/map/arena_materials.luau")
assert(
	not materials:find("AlphaMode.Overlay", 1, true),
	"arena_materials.luau uses Overlay, which players see as black"
)

local drawing = fs.readFile("models/map/arena_textures.py")
assert(not drawing:find("dstack", 1, true), "arena_textures.py draws a picture with an alpha channel")

print("ok: the arena textures have no see-through places")
