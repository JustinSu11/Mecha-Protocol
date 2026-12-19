-- Draws repair beams with the real client code while both mechs move. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local now = 0
local picture: () -> ()
local lines: { [any]: true } = {}
local shared = {
	WaitForChild = function()
		return {}
	end,
}
local services: { [string]: any } = {
	ReplicatedStorage = {
		WaitForChild = function()
			return shared
		end,
	},
	RunService = {
		PreRender = {
			Connect = function(_, run)
				picture = run
			end,
		},
	},
}
local Menders = luau.load(fs.readFile("src/client/Menders.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		require = function(module)
			return module
		end,
		workspace = "Workspace",
		Enum = { Material = { Neon = 1 } },
		Color3 = roblox.Color3,
		CFrame = CFrame,
		Vector3 = Vector3,
		Instance = {
			new = function()
				local line: any = {}
				function line.Destroy()
					lines[line] = nil
				end
				lines[line] = true
				return line
			end,
		},
		os = {
			clock = function()
				return now
			end,
		},
	},
})()
Menders.start()

local function only(): any
	local line = next(lines)
	assert(line and next(lines, line) == nil, "A gun has one beam")
	return line
end
local function pass(seconds: number)
	now += seconds
	picture()
end
local function tip(line: any): any
	return line.CFrame * Vector3.new(0, 0, -line.Size.Z / 2)
end

local gun: any = { CFrame = CFrame.new(0, 80, 0), Parent = "healer" }
local plate: any = { CFrame = CFrame.new(0, 80, -300), Parent = "squadmate" }
local function shot(mends: any): any
	return { gun = gun, from = Vector3.new(0, 80, -10), to = Vector3.new(4, 82, -296), mends = mends }
end

-- It stays on through the pulses, and on the same spot of the squadmate while both walk.
for _ = 1, 10 do
	gun.CFrame = CFrame.new(0, 80, 0)
	plate.CFrame = CFrame.new(0, 80, -300)
	Menders.show(gun, shot(plate))
	for _ = 1, 4 do
		gun.CFrame *= CFrame.new(1, 0, 0)
		plate.CFrame *= CFrame.new(-2, 0, 0)
		pass(0.05)
		local line = only()
		assert(line.Transparency == 0, "The beam goes out between two pulses")
		assert((tip(line) - plate.CFrame * Vector3.new(4, 2, 4)).Magnitude < 0.01, "The beam leaves the squadmate")
	end
end
assert(Menders.target("healer") == "squadmate" and Menders.target("squadmate") == nil)
local thick = only().Size.X

-- The slowest beam goes dark between its pulses, but the healer can still read about it.
pass(0.5)
assert(only().Transparency == 1 and Menders.target("healer") == "squadmate")
pass(1)
assert(next(lines) == nil and Menders.target("healer") == nil, "A beam stays after the trigger is let go")

-- A beam that heals nobody looks different, and doesn't count as healing.
Menders.show(gun, shot(nil))
pass(0.05)
assert(only().Size.X < thick / 2 and only().Transparency > 0 and Menders.target("healer") == nil)
-- A gun that is gone takes its beam with it.
gun.Parent = nil
pass(0.01)
assert(next(lines) == nil, "A beam stays without its gun")
print("ok: a repair beam follows both mechs, stays on between pulses and shows whether it heals")
