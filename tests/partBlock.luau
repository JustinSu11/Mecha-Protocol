-- The solid blocks that a mech is made of, with a stand-in for the game's services and no models.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local storage = {
	FindFirstChild = function()
		return nil
	end,
}
local modules: { [string]: any } = {}
local function loaded(name: string)
	return luau.load(fs.readFile(`src/shared/{name}.luau`), {
		environment = {
			game = {
				GetService = function()
					return storage
				end,
			},
			-- Only `ArmSkin`, `Barrel` and `Upright` need the stand-ins too. The rest loads as it is.
			require = function(path: string)
				return modules[path] or (require)(string.gsub(path, "^%./", "../src/shared/"))
			end,
			Instance = roblox.Instance,
			Enum = roblox.Enum,
			CFrame = roblox.CFrame,
			Vector3 = roblox.Vector3,
			Color3 = roblox.Color3,
		},
	})()
end
modules["./ArmSkin"] = loaded("ArmSkin")
modules["./Barrel"] = loaded("Barrel")
modules["./Upright"] = loaded("Upright")
local PartBlock = loaded("PartBlock")

-- A wheel is round where it touches the ground, so its corners don't hold a leaning car upright. It rolls around its left
-- to right line, which is also the long way of Roblox's cylinder.
local Parts = require("../src/shared/Parts")
local wheels = 0
for id, job in Parts.jobs do
	if job == "Wheel" and Parts.list[id] then
		local block = PartBlock.create(id, 1, roblox.CFrame.new())
		assert(block.Shape == roblox.Enum.PartType.Cylinder, `{id} is a box`)
		assert(block.Size.Y == block.Size.Z, `{id} isn't as long as it is high`)
		wheels += 1
	end
end
assert(PartBlock.create("JunkTrack", 1, roblox.CFrame.new()).Shape == roblox.Enum.PartType.Block, "A track is a box")
assert(wheels > 0, "No wheel was checked")
print("ok: round wheel blocks")
