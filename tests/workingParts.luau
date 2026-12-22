-- The list that legs, guns and flames go through in every frame leaves out the body blocks, which can be 400 a mech.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Parts = require("../src/shared/Parts")

local Instance = roblox.Instance
local listeners: { [() -> ()]: boolean } = {}
for _, name in { "ChildAdded", "ChildRemoved", "AncestryChanged" } do
	roblox.implementProperty("Model", name, function()
		return {
			Connect = function(_: any, listener: () -> ())
				listeners[listener] = true
				return {
					Disconnect = function()
						listeners[listener] = nil
					end,
				}
			end,
		}
	end)
end
local function changed()
	for listener in table.clone(listeners) do
		listener()
	end
end

local found = {
	WaitForChild = function()
		return {
			WaitForChild = function()
				return Parts
			end,
		}
	end,
}
local WorkingParts = luau.load(fs.readFile("src/client/WorkingParts.luau"), {
	debugName = "WorkingParts",
	environment = setmetatable({
		game = {
			GetService = function()
				return found
			end,
		},
		require = function(module: any)
			return module
		end,
	}, { __index = getfenv() }),
})()

local mech = Instance.new("Model")
local function add(id: string): any
	local block = Instance.new("Part")
	block.Name = id
	block.Parent = mech
	return block
end
local function names(): string
	local list: { string } = {}
	for _, block in WorkingParts.of(mech) do
		table.insert(list, block.Name)
	end
	return table.concat(list, " ")
end
for _, id in { "Root", "JunkCube", "HeavyJunkSlope", "JunkFrame", "JunkLeg", "JunkCannon" } do
	add(id)
end
assert(names() == "JunkLeg JunkCannon", `It lists {names()}`)
assert(WorkingParts.of(mech) == WorkingParts.of(mech), "It makes a new list every time")
local gun = add("GodCannon")
changed()
assert(names() == "JunkLeg JunkCannon GodCannon", "A part that was put back is missing")
gun.Parent = nil
changed()
assert(names() == "JunkLeg JunkCannon", "A part that broke off is still listed")
changed()
assert(next(listeners) == nil, "A mech that is gone is still watched")
print("ok: the parts of a mech that move, shoot or glow")
