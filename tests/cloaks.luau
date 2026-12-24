-- What a part gets later is as see-through as the part is by then. A gun can be see-through in front of the crosshair or left out of
-- a crate film, and then its finer mesh arrives. If that mesh shows, the gun pops back into the picture.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Instance = roblox.Instance

-- Lune has no events and doesn't know how see-through something is on one device.
local function noEvent()
	return {
		Connect = function()
			return { Disconnect = function() end }
		end,
	}
end
local added: { (item: any) -> () } = {}
roblox.implementProperty("Model", "DescendantAdded", function()
	return {
		Connect = function(_: any, listener: (item: any) -> ())
			table.insert(added, listener)
			return { Disconnect = function() end }
		end,
	}
end)
roblox.implementProperty("Model", "ChildRemoved", noEvent)
roblox.implementMethod("Model", "GetAttributeChangedSignal", noEvent)
local hidden: { [any]: number } = {}
roblox.implementProperty("BasePart", "LocalTransparencyModifier", function(item: any): number
	return hidden[item] or 0
end, function(item: any, value: number)
	hidden[item] = value
end)

local function stage(isCloaked: boolean): (any, any)
	local mech, gun = Instance.new("Model"), Instance.new("Part")
	mech.Name = "2"
	mech:SetAttribute("Cloaked", isCloaked)
	gun.Parent = mech
	table.clear(added)
	local environment = {
		game = {
			GetService = function(_: any, name: string): any
				return if name == "Players" then { LocalPlayer = { UserId = 1 } } else {}
			end,
		},
		script = { Parent = {
			WaitForChild = function(_: any, module: string)
				return module
			end,
		} },
		require = function(): any
			return {
				watch = function(_: any, watch: (child: any) -> ())
					watch(mech)
				end,
			}
		end,
		workspace = {
			WaitForChild = function()
				return { ChildAdded = noEvent() }
			end,
		},
	}
	luau.load(fs.readFile("src/client/Cloaks.luau"), {
		debugName = "Cloaks",
		environment = setmetatable(environment, { __index = getfenv() }),
	})().start()
	return mech, gun
end

local function arrives(parent: any): any
	local piece = Instance.new("MeshPart")
	piece.Parent = parent
	for _, listener in added do
		listener(piece)
	end
	return piece
end

local mech, gun = stage(false)
assert(arrives(gun).LocalTransparencyModifier == 0, "A piece on a gun that shows is hidden")
gun.LocalTransparencyModifier = 1
assert(arrives(gun).LocalTransparencyModifier == 1, "A piece that arrives on a hidden gun shows")
assert(arrives(mech).LocalTransparencyModifier == 0, "A part that arrives on a mech without a cloak is hidden")

mech, gun = stage(true)
assert(arrives(mech).LocalTransparencyModifier == 1, "A part that arrives on a cloaked mech shows")
assert(arrives(gun).LocalTransparencyModifier == 1, "A piece that arrives on a cloaked mech's gun shows")
print("cloaks: ok")
