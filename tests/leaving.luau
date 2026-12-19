-- Takes a mech out of the hangar with the real code, and looks at what stays behind.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Instance = roblox.Instance
local world = Instance.new("Folder")
local removed: { [any]: number } = {}
local services: { [string]: any } = {
	Workspace = world,
	Debris = {
		AddItem = function(_, item, seconds)
			removed[item] = seconds
		end,
	},
}
local Leaving = luau.load(fs.readFile("src/server/Leaving.luau"), {
	environment = {
		Instance = Instance,
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
	},
})()

local mechs = Instance.new("Folder")
mechs.Parent = world
local mech = Instance.new("Model")
mech.Name = "Stubborn Walrus"
local block = Instance.new("Part")
block.CanCollide, block.CanTouch, block.CanQuery, block.Anchored = true, true, true, false
block.Parent = mech
local skin = Instance.new("Part")
skin.Parent = block
mech.Parent = mechs

Leaving.remove(mech)
assert(#mechs:GetChildren() == 0, "The real mech has to be gone at once")
local shells = world:FindFirstChild("Leaving"):GetChildren()
assert(#shells == 1 and shells[1].Name == "Stubborn Walrus", "Nothing is left to fade")
assert(block.Parent == shells[1], "Copies take a few frames to arrive, so the mech would blink out first")
local parts = 0
for _, item in shells[1]:GetDescendants() do
	parts += 1
	assert(item.Anchored, "The mech falls")
	assert(not (item.CanCollide or item.CanTouch or item.CanQuery), "Something can touch the mech")
end
assert(parts == 2, "Parts are missing")
assert(removed[shells[1]] == 1, "The mech stays forever")
print("ok: a mech that leaves is gone at once, and its blocks fade without touching anything")
