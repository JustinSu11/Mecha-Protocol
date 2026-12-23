-- Draws repair beams with the real client code while both mechs move. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local now = 0
local picture: () -> ()
local lines: { [any]: true } = {}
-- How often each effect played where a beam meets a plate.
local hums: { string } = {}
local sparks: { [string]: number } = {}
-- Only a gun with a model has a muzzle of its own.
local shared = {
	WaitForChild = function()
		return {
			live = function(gun: any)
				return gun.muzzle
			end,
		}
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
		script = {
			Parent = {
				WaitForChild = function()
					return {
						play = function(name: string)
							sparks[name] = (sparks[name] or 0) + 1
							return true
						end,
						keep = function(name: string, _, _, share: number)
							table.insert(hums, `{name} {share}`)
						end,
					}
				end,
			},
		},
		Enum = { Material = { Neon = 1, SmoothPlastic = 2 } },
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

-- The beam itself. Its core and its dark sheath are lines of their own that go where it goes.
local function only(): any
	local beam, count = nil, 0
	for line in lines do
		count += 1
		if line.Name == "RepairBeam" then
			assert(not beam, "A gun has one beam")
			beam = line
		end
	end
	assert(beam and count == 3, "A beam is a core, a body and a dark sheath")
	for line in lines do
		assert(line.CFrame == beam.CFrame and line.Size.Z == beam.Size.Z, "A layer of the beam left it")
	end
	return beam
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
		assert(line.Transparency < 0.5, "The beam goes out between two pulses")
		assert((tip(line) - plate.CFrame * Vector3.new(4, 2, 4)).Magnitude < 0.01, "The beam leaves the squadmate")
	end
end
assert(Menders.target("healer") == "squadmate" and Menders.target("squadmate") == nil)
local thick = only().Size.X
assert(#hums == 40 and hums[1] == "RepairBeam 1", "The beam hums as long as it is on")
assert(sparks.Mend == 10, "Every pulse that heals sparks where it meets the plate")

-- The slowest beam goes dark between its pulses, but the healer can still read about it.
pass(0.5)
assert(#hums == 40, "A beam that is off still hums")
assert(only().Transparency == 1 and Menders.target("healer") == "squadmate")
pass(1)
assert(next(lines) == nil and Menders.target("healer") == nil, "A beam stays after the trigger is let go")

-- A beam that heals nobody looks different, and doesn't count as healing.
Menders.show(gun, shot(nil))
pass(0.05)
assert(only().Size.X < thick / 2 and only().Transparency > 0.5 and Menders.target("healer") == nil)
assert(sparks.Mend == 10, "A beam that heals nobody sparks")
-- The model rides on the body of its mech, so the beam starts where the muzzle is now, not where the gun's block is.
for drop = 0, 3 do
	gun.muzzle = Vector3.new(0, 80 - drop, -10)
	pass(0.01)
	local line = only()
	local start = line.CFrame * Vector3.new(0, 0, line.Size.Z / 2)
	assert((start - gun.muzzle).Magnitude < 0.01, "The beam leaves the muzzle")
end
-- A gun that is gone takes its beam with it.
gun.Parent = nil
pass(0.01)
assert(next(lines) == nil, "A beam stays without its gun")
print("ok: a repair beam follows both mechs, stays on between pulses and shows whether it heals")
