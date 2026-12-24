--!strict
-- What the light does on a player's way from their dock to a match and back, in the hangar for mechs of 33 cubes. The
-- client's own code runs here on stand-ins for Roblox's objects.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Vector3 = roblox.Vector3

local environment = setmetatable({ Color3 = roblox.Color3, Vector3 = Vector3 }, { __index = getfenv() })
local function load(name: string): any
	return luau.load(fs.readFile(`src/shared/{name}.luau`), { environment = environment })()
end
local modules: { [string]: any } = { IndoorLight = load("IndoorLight"), Skies = load("Skies") }
local sky = modules.Skies.list.GoldenMorning

local Lighting: any = {
	Ambient = sky.ambient,
	OutdoorAmbient = sky.outdoors,
	Brightness = sky.sun,
	ClockTime = sky.clock,
	GeographicLatitude = 29,
	ShadowSoftness = 0.28,
	FindFirstChild = function()
		return nil
	end,
}
local camera = { CFrame = { Position = Vector3.zero }, Focus = { Position = Vector3.zero } }
-- docs/maps/giant-bay.md: the yard's middle is on the map as HangarMiddle, and the ring has no ArenaApothem.
local yard = {
	GetAttribute = function(_, name: string)
		return if name == "HangarMiddle" then Vector3.zero else nil
	end,
}
local frame: (number) -> ()
local shared = {
	WaitForChild = function(_, name: string)
		return name
	end,
}
local services: { [string]: any } = {
	Lighting = Lighting,
	ReplicatedStorage = {
		WaitForChild = function()
			return shared
		end,
	},
	RunService = {
		RenderStepped = {
			Connect = function(_, run)
				frame = run
			end,
		},
	},
}
luau.load(fs.readFile("src/client/HangarLight.luau"), {
	environment = setmetatable({
		Color3 = roblox.Color3,
		Vector3 = Vector3,
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		workspace = {
			CurrentCamera = camera,
			WaitForChild = function()
				return yard
			end,
			FindFirstChild = function()
				return nil
			end,
		},
		require = function(name: string)
			return modules[name]
		end,
	}, { __index = getfenv() }),
})().start()

-- Shows `seconds` of the game with the camera behind a mech at `at`, and returns the lowest sun on the way.
local function watch(at: Vector3, seconds: number): number
	local lowest = math.huge
	camera.Focus.Position, camera.CFrame.Position = at, at + Vector3.new(0, 60, 150)
	for _ = 1, math.max(1, seconds * 60) do
		frame(1 / 60)
		lowest = math.min(lowest, Lighting.Brightness)
	end
	return lowest
end

-- Everything starts at a dock, 4,170 studs from the middle of the yard.
watch(Vector3.new(0, 100, 4170), 2)
local clock, latitude = Lighting.ClockTime, Lighting.GeographicLatitude
local bay = Lighting.Brightness
assert(bay > 1 and bay < sky.sun, "The bay has a sun of its own, softer than the one outside")

-- Out through the open gate into the yard: only the brightness changes, and it never gets darker than in the bay.
assert(watch(Vector3.new(0, 100, 3300), 2) >= bay - 0.001, "The sun goes out on the way into the yard")
assert(Lighting.ClockTime == clock and Lighting.GeographicLatitude == latitude, "The sun jumps on the way out")
assert(Lighting.Brightness == sky.sun and Lighting.Ambient == sky.ambient, "The yard has the light of the sky")

-- When the match starts, the mech sinks into the basement. Nothing may change around it.
for _, deep in { -50, -250, -490 } do
	assert(watch(Vector3.new(0, deep, 2300), 1) == sky.sun, "The light changes while a mech sinks")
end
assert(Lighting.ClockTime == clock, "The sun jumps while a mech sinks")

-- In the arena, the match's own sky is there from the first frame, with its sun in its own place.
assert(watch(Vector3.new(0, 100, 16200), 0) == sky.sun, "The arena starts too dark")
assert(Lighting.ClockTime == sky.clock and Lighting.GeographicLatitude == 29, "The arena has the hangar's sun")

-- Back at a dock on another side, its own light is there from the first frame too.
watch(Vector3.new(4170, 100, 0), 0)
assert(math.abs(Lighting.Brightness - bay) < 0.001, "The light still fades after the way home")
assert(Lighting.ClockTime ~= sky.clock and Lighting.ClockTime ~= clock, "This bay has the sun of another place")

-- A look into a friend's dock across the yard moves the sun there, and it goes out for that.
assert(watch(Vector3.new(-4170, 100, 0), 2) < 0.2, "The sun moves in plain sight")
assert(math.abs(Lighting.Brightness - bay) < 0.001, "The friend's dock stays dark")
print("ok: the light on the way from a dock to a match and back")
