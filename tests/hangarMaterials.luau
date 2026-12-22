-- Checks which picture a part of the hangar gets (models/map/materials.luau), with stand-in parts.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Vector3 = roblox.Vector3

local materials = luau.load(fs.readFile("models/map/materials.luau"), {
	debugName = "materials",
	environment = {
		game = {
			GetService = function()
				return {}
			end,
		},
		Enum = roblox.Enum,
	},
})()

local function part(size, surface: string?)
	return {
		Size = size,
		CFrame = roblox.CFrame.new(),
		Position = Vector3.new(0, size.Y / 2, 0),
		GetAttribute = function(_, name: string)
			return if name == "Surface" then surface else nil
		end,
	}
end

assert(materials.kindOf(part(Vector3.new(300, 200, 8))) == "wall", "A bay's back wall shows wall plates")
assert(materials.kindOf(part(Vector3.new(300, 1, 300))) == "deck", "A slab on the ground shows the floor")
assert(materials.kindOf(part(Vector3.new(12, 150, 12))) == "steel", "A column shows steel")
-- The dock's frame is one mesh of beams, as large as a wall.
assert(
	materials.kindOf(part(Vector3.new(200, 160, 180), "steel")) == "steel",
	"The dock's beams show steel, not wall plates"
)
assert(materials.kindOf(part(Vector3.new(180, 40, 160), "small")) == "small", "The dock's railings show fine steel")

print("Hangar materials: OK")
