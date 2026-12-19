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
local copies = world:FindFirstChild("Leaving"):GetChildren()
assert(#copies == 1 and copies[1].Name == "Stubborn Walrus", "Nothing is left to fade")
local parts = 0
for _, item in copies[1]:GetDescendants() do
	parts += 1
	assert(item.Anchored, "The copy falls")
	assert(not (item.CanCollide or item.CanTouch or item.CanQuery), "Something can touch the copy")
end
assert(parts == 2, "The copy misses parts")
assert(removed[copies[1]] == 1, "The copy stays forever")
print("ok: a mech that leaves is gone at once, and only a copy that touches nothing fades")
