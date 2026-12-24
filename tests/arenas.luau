--!strict
-- Everything finds the arena that is being played, also when it isn't in the yard's middle.
local roblox = require("@lune/roblox")
local fs = require("@lune/fs")
local luau = require("@lune/luau")

-- Lune has no pivots, so a model's is where the test puts it.
roblox.implementMethod("Model", "GetPivot", function()
	return roblox.CFrame.new(10, 20, 30) * roblox.CFrame.Angles(0, math.pi / 2, 0)
end)
local Arenas = luau.load(fs.readFile("src/shared/Arenas.luau"), { debugName = "Arenas" })()

local function model(name: string, parent: any): any
	local made = roblox.Instance.new("Model")
	made.Name = name
	made.Parent = parent
	return made
end

local yard = model("Yard", nil)
-- Today's place has no arena attributes.
assert(Arenas.middle(yard) == roblox.Vector3.new(10, 20, 30))
assert(Arenas.map(yard) == nil)
local first = model("Arena", yard)
assert(Arenas.middle(yard) == roblox.Vector3.new(10, 20, 30))
assert(Arenas.map(yard) == nil)

-- Without an arena of its own, everything is measured from the yard's pivot.
local turned = yard:GetPivot()
assert(Arenas.frame(yard) == turned)

first:SetAttribute("Middle", roblox.Vector3.new(16200, 0, -3))
first:SetAttribute("Map", "DryDock")
assert(Arenas.middle(yard) == roblox.Vector3.new(16200, 0, -3))
assert(Arenas.map(yard) == "DryDock")
local frame = Arenas.frame(yard)
assert(frame.Position == roblox.Vector3.new(16200, 0, -3))
assert(frame.Rotation == turned.Rotation, "The arena lost the yard's rotation")

print("ok: the played arena's middle, frame and map, and the yard's pivot without them")
