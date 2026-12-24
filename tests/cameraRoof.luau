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
print("ok: the camera stays below a low roof")
