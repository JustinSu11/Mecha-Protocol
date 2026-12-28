-- The camera stays below a low roof and in front of a wall. Tried in Studio on 2026-12-24 with a roof 70 studs above the
-- mech's middle: the camera went up into it. Runs the real src/client/MechCamera.luau with stand-ins for Roblox. The world
-- is one flat roof and one wall, and a sphere cast misses what the sphere touches where it starts, as Roblox's does.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local ROOF, WALL = 70, 200
local hasWall = false

local root: any = { Position = Vector3.zero, AssemblyLinearVelocity = Vector3.zero }
root.Parent = {
	IsA = function()
		return true
	end,
	GetBoundingBox = function()
		return CFrame.new(), Vector3.new(60, 100, 60)
	end,
}
function root.IsDescendantOf()
	return true
end
local camera: any = { CameraSubject = root, CFrame = CFrame.new() }

-- The first surface that a sphere meets, as a share of the way. Both face the mech.
local function meets(at: number, along: number, radius: number, surface: number): number?
	local room = surface - radius - at
	return if room > 0 and along > room then room / along else nil
end
local world: any = { CurrentCamera = camera }
function world.FindFirstChild()
	return nil
end
function world.Spherecast(_, from: any, radius: number, line: any)
	local roof = meets(from.Y, line.Y, radius, ROOF)
	local wall = if hasWall then meets(from.Z, line.Z, radius, WALL) else nil
	local first = math.min(roof or 1, wall or 1)
	return if first < 1 then { Distance = line.Magnitude * first } else nil
end

local frame: (step: number) -> () = function() end
local modules: { [string]: any } = {
	CameraBoom = require("../src/shared/CameraBoom"),
	CameraFrame = require("../src/shared/CameraFrame"),
	MouseAim = {},
	-- This roof isn't one of a dock, which would open for the camera.
	Overhead = { away = {}, update = function() end },
	PlayerSettings = {
		lookSpeed = function()
			return 1
		end,
	},
	-- The mech of this test is no bigger than the ones the distances were made for.
	MechSize = {
		beyond = function()
			return 0
		end,
	},
	LiftView = { ground = {} },
	MouseLock = {
		isHeld = function()
			return false
		end,
	},
}
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {},
		GetPlayers = function()
			return {}
		end,
	},
	RunService = {
		BindToRenderStep = function(_, _, _, run)
			frame = run
		end,
	},
}
local folder: any = {}
function folder.WaitForChild(_, name: string)
	return if name == "Shared" then folder else name
end
local clock = 0
local MechCamera = luau.load(fs.readFile("src/client/MechCamera.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name] or folder
			end,
			IsLoaded = function()
				return true
			end,
		},
		script = { Parent = folder },
		require = function(name: string)
			return modules[name]
		end,
		workspace = world,
		os = {
			clock = function()
				return clock
			end,
		},
		task = { spawn = function() end, delay = function() end },
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Enum = roblox.Enum,
		CFrame = CFrame,
		Vector3 = Vector3,
	},
})()
MechCamera.follow(root.Parent, root)

-- A minute of play at 60 frames a second, with the view down at the mech, level, and up from below it.
for _, try in { { 12, false }, { 40, false }, { 0, false }, { 12, true }, { 0, true }, { -10, true } } do
	local tilt, zooms = math.rad(try[1]), { 140, 230, 320 }
	hasWall = try[2]
	for _, zoom in zooms do
		for _ = 1, 600 do
			clock += 1 / 60
			-- Roblox's own camera, which turns around the mech's middle.
			camera.CFrame = CFrame.fromOrientation(-tilt, 0, 0) * CFrame.new(0, 0, zoom)
			frame(1 / 60)
			local at = camera.CFrame.Position
			local where = `at {at} ({try[1]} degrees down, {zoom} away)`
			assert(at.Y <= ROOF - 4, `The camera is in the roof, {where}`)
			assert(not hasWall or at.Z <= WALL - 4, `The camera is in the wall, {where}`)
		end
	end
end

-- The view never jumps when what held the zoom is gone. Danny's agent fed these distances on 2026-12-27: the player
-- zoomed in behind a wall, and once it was clear the camera moved 55.5 studs in one frame and dropped 30.6 in the next.
-- 10 studs a frame at 60 frames a second is the most that tests/cameraBoom.luau lets pass for scrap.
ROOF = 100000
local function look(zoom: number, tilt: number): any
	clock += 1 / 60
	camera.CFrame = CFrame.fromOrientation(-tilt, 0, 0) * CFrame.new(0, 0, zoom)
	frame(1 / 60)
	return camera.CFrame.Position
end
for _, degrees in { 0, 12 } do
	local tilt = math.rad(degrees)
	hasWall = false
	for _ = 1, 600 do
		look(320, tilt)
	end
	hasWall = true
	local at: any
	for _ = 1, 120 do
		at = look(140, tilt)
	end
	hasWall = false
	local start = at
	for count = 1, 180 do
		local now = look(140, tilt)
		local moved = (now - at).Magnitude
		assert(moved < 10, `The view jumped {moved} studs in frame {count} after the wall, {degrees} degrees down`)
		assert(now.Z <= start.Z + 1, `The view swung out to {now.Z} before it came in`)
		at = now
	end
	-- It ends where a player who zoomed in without a wall is.
	for _ = 1, 600 do
		look(140, tilt)
	end
	local there = look(140, tilt)
	assert((at - there).Magnitude < 2, `After 3 seconds the camera is still {(at - there).Magnitude} studs off`)
	assert(math.abs(there.Z - 140 * math.cos(tilt)) < 1, `The zoom ends at {there.Z} and not at 140`)
end
-- The ground over a lift closes while Roblox's camera is snapped in for a frame.
do
	for _ = 1, 600 do
		look(200, 0)
	end
	local ground = modules.LiftView.ground
	ground[root] = true
	local at = look(200, 0)
	for count, zoom in { 113.6, 1.1, 79, 1.1, 200, 200 } do
		if count == 4 then
			ground[root] = nil
		end
		local now = look(zoom, 0)
		assert((now - at).Magnitude < 10, `The view jumped {(now - at).Magnitude} studs at the end of the lift`)
		at = now
	end
end
-- Zooming in with nothing in the way is never delayed.
for _ = 1, 600 do
	look(320, 0)
end
assert(math.abs(look(200, 0).Z - 200) < 0.1, "Zooming in lags behind the player")
print("ok: the camera stays below a low roof, and doesn't jump when a wall clears")
