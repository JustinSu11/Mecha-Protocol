-- The arrival and the end of a mech with the Overgrown look: both are over in time, and nothing of them stays behind.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3

local pieces = Instance.new("Model")
-- Each with its middle this far above where it is held, as models/looks/Overgrown.py makes them.
for name, up in { Cage = 45, Tree = 36, Crown = 63, Bloom = 1 } do
	local piece = Instance.new("MeshPart")
	piece.Name, piece.Size, piece.PivotOffset = name, Vector3.new(80, 2 * up, 80), CFrame.new(0, -up, 0)
	piece.Parent = pieces
end

local world = Instance.new("Folder")
local frames: { [any]: (number) -> () } = {}
local changed: (() -> ())? = nil
local mech
mech = {
	attributes = { Height = 40, RisesTo = Vector3.new(500, 142, 30) },
	IsA = function()
		return true
	end,
	GetAttribute = function(_, name: string)
		return mech.attributes[name]
	end,
	GetAttributeChangedSignal = function(_, name: string)
		assert(name == "RisesTo", name)
		return {
			Connect = function(_, run)
				changed = run
			end,
		}
	end,
	GetExtentsSize = function()
		return Vector3.new(110, 70, 90)
	end,
}
local modules = {
	Detail = require("../src/shared/Detail"),
	Drawing = require("../src/shared/Drawing"),
	BlueprintShow = {},
	Bursts = {
		floor = function()
			return CFrame.new(500, 100, 30)
		end,
	},
	EachChild = require("../src/client/EachChild"),
	MechLooks = {
		piecesOf = function()
			return pieces
		end,
	},
}
local waiter = {}
function waiter.WaitForChild(_, name: string)
	return if modules[name] then name else waiter
end
local services = {
	GuiService = { ReducedMotionEnabled = false },
	UserInputService = {},
	ReplicatedStorage = waiter,
	RunService = {
		PreRender = {
			Connect = function(_, run)
				local connection = {}
				frames[connection] = run
				function connection.Disconnect()
					frames[connection] = nil
				end
				return connection
			end,
		},
	},
}
-- Instances need a real parent, and the module asks for `workspace` by name.
local environment = {
	script = { Parent = waiter },
	game = {
		GetService = function(_, name: string)
			return services[name]
		end,
	},
	require = function(name: string)
		return modules[name]
	end,
	Random = {
		new = function()
			return {
				NextNumber = function(_, low: number, high: number)
					return low + (high - low) * math.random()
				end,
			}
		end,
	},
}
for _, name in { "CFrame", "Vector3", "Enum", "Instance" } do
	environment[name] = roblox[name]
end
local source = string.gsub(fs.readFile("src/client/LookShows.luau"), "part%.Parent = workspace", "part.Parent = world")
environment.world = world
environment.workspace = {
	CurrentCamera = { CFrame = CFrame.new(500, 150, 230) },
	WaitForChild = function()
		return {
			ChildAdded = { Connect = function() end },
			ChildRemoved = { Connect = function() end },
			GetChildren = function()
				return { mech }
			end,
		}
	end,
}
local LookShows = luau.load(source, {
	debugName = "LookShows",
	environment = setmetatable(environment, { __index = getfenv() }),
})()

local function pass(seconds: number)
	for _ = 1, math.round(seconds * 20) do
		for _, run in table.clone(frames) do
			run(1 / 20)
		end
	end
end
local function top(name: string): number
	local part = assert(world:FindFirstChild(name), `there is no {name}`)
	assert(part.Anchored and not part.CanCollide and not part.CanQuery, `{name} can be hit`)
	return part.CFrame.Y + part.Size.Y / 2
end

-- The mech will stand on ground 100 studs up. The cage starts below it, covers the mech, and is gone before the lift
-- arrives after 4.5 seconds, when the fight starts.
LookShows.start()
assert(changed, "nothing waits for the lift")()
assert(top("Cage") <= 100, "the cage doesn't grow out of the ground")
pass(2)
assert(top("Cage") > 100 + 70, "the cage is lower than the mech")
pass(2.45)
assert(#world:GetChildren() == 0, "the cage is still there when the fight starts")

-- No arrival for players who asked for less motion.
services.GuiService.ReducedMotionEnabled = true
assert(changed)()
assert(#world:GetChildren() == 0, "a cage for a player who asked for less motion")

-- Destroyed: flowers fly off, a tree grows from the ground, and all of it goes away again.
LookShows.wreck(mech, Vector3.new(500, 142, 30), 1)
pass(2)
assert(world:FindFirstChild("Bloom"), "no flowers fly off")
assert(top("Tree") > 150 and top("Crown") > top("Tree"), "no tree grew")
local tree = world:FindFirstChild("Tree")
assert(math.abs(tree.CFrame.Y - tree.Size.Y / 2 - 100) < 0.5, "the tree doesn't stand on the ground")
pass(4)
assert(#world:GetChildren() == 0 and next(frames) == nil, "something stays behind")
print("ok: the cage is gone before the fight, and the tree after it")
