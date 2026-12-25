-- Nothing of the yard may stand in a film's picture: Studio showed a dark box behind the giant letters on 2026-12-25. It was
-- the plain copy of a cover wall in the backdrop for weak phones, which is one piece for all of them and stands in the middle.
-- After the film everything is back.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Vector3, CFrame = roblox.Vector3, roblox.CFrame
local function part(name: string, at: any, size: any)
	return {
		Name = name,
		Transparency = 0,
		LocalTransparencyModifier = 0,
		ExtentsSize = size,
		ExtentsCFrame = CFrame.new(at),
		IsA = function(_, class: string)
			return class == "BasePart"
		end,
	}
end
local function folder(children: { any })
	return {
		FindFirstChild = function(_, name: string)
			for _, child in children do
				if child.Name == name then
					return child
				end
			end
			return nil
		end,
		GetDescendants = function()
			return children
		end,
	}
end

local wall = part("CoverWall", Vector3.new(0, 70, 50), Vector3.new(38, 140, 158))
local gate = part("Gate", Vector3.new(0, 70, 3000), Vector3.new(300, 140, 20))
local floor = part("Floor", Vector3.new(0, -1, 50), Vector3.new(500, 2, 500))
local copy = part("YardFarStage", Vector3.new(0, 0, -3000), Vector3.new(1, 1, 1))
local look = folder({ wall, copy }) :: any
look.Name = "YardLook"
look.IsA = function()
	return false
end
local ring = folder({ wall, gate, floor, copy, look }) :: any
ring.Name = "HangarRing"
local chimney = part("Stack", Vector3.new(700, 400, 5000), Vector3.new(60, 800, 60))
local foundry = folder({ chimney }) :: any
foundry.Name = "Distant foundry"
local yard = folder({ ring, foundry }) :: any
yard.Name = "SoloYard"

local stage = { undo = {} :: { () -> () } }
local environment = {
	script = {
		Parent = {
			WaitForChild = function() end,
		},
	},
	require = function()
		return {}
	end,
	workspace = folder({ yard }),
	table = table,
	Vector3 = Vector3,
	CFrame = CFrame,
}
local FilmClearing =
	luau.load(fs.readFile("src/client/FilmClearing.luau"), { debugName = "FilmClearing", environment = environment })()
FilmClearing.new(stage, {
	{ place = CFrame.new(), low = Vector3.new(-300, 0, -300), high = Vector3.new(300, 400, 300) },
})

assert(wall.LocalTransparencyModifier == 1, "a wall stands in the film's picture")
assert(copy.LocalTransparencyModifier == 1, "the wall's plain copy in the far backdrop stands in the film's picture")
assert(gate.LocalTransparencyModifier == 0, "the film hides a gate that stands far behind it")
assert(floor.LocalTransparencyModifier == 0, "the film hides the ground")
-- The hole draws the yard again, without the chimneys behind the gates. So they faded away in the fourth recording.
assert(chimney.LocalTransparencyModifier == 1, "a chimney stands behind the gates and fades away at the black hole")
for _, undo in stage.undo do
	undo()
end
assert(chimney.LocalTransparencyModifier == 0, "the film keeps the chimneys hidden")
assert(wall.LocalTransparencyModifier == 0 and copy.LocalTransparencyModifier == 0, "the film keeps the yard hidden")

print("ok: nothing of the yard stands in a crate's film")
