--!strict
-- The camera has to end up where StartView puts it. On 2026-12-24 it stayed close behind the pilot on a phone after a
-- defeat, because Roblox's touch camera turns the view back to where it was a frame ago.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local StartView = require("../src/shared/StartView")

local DISTANCE = 14
local clock = 0
local during: (() -> ())? = nil
local root: any = {
	Position = Vector3.new(100, 3, 50),
	CFrame = CFrame.lookAt(Vector3.new(100, 3, 50), Vector3.new(100, 3, 60)),
	IsA = function()
		return true
	end,
}
local character: any = {
	FindFirstChild = function()
		return root
	end,
}
local camera: any = {
	CameraSubject = {
		IsDescendantOf = function(_, of)
			return of == character
		end,
	},
}
-- Which way Roblox's camera looked in the last frame.
local looked: any = nil

-- One frame of Roblox's camera on a touch screen, as its script ClassicCamera does it.
local function frame()
	clock += 1 / 60
	if camera.CameraType ~= "Scriptable" then
		looked = if camera.CameraType == "Custom" then looked else camera.CFrame.LookVector
		local head = root.Position + Vector3.new(0, 2, 0)
		camera.CFrame = CFrame.lookAt(head - looked * DISTANCE, head)
	end
	if during then
		during()
	end
end

local services: { [string]: any } = {
	Players = { LocalPlayer = { Character = character } },
	ReplicatedStorage = {
		WaitForChild = function()
			return { WaitForChild = function() end }
		end,
	},
	RunService = {
		RenderStepped = {
			Wait = frame,
		},
	},
}
local function params(): any
	return {}
end
local StartViewClient = luau.load(luau.compile(fs.readFile("src/client/StartView.luau")), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		workspace = {
			CurrentCamera = camera,
			Raycast = function() end,
			GetPartBoundsInRadius = function()
				return {}
			end,
		},
		require = function()
			return StartView
		end,
		Enum = {
			CameraType = { Custom = "Custom", Scriptable = "Scriptable", Track = "Track" },
			RaycastFilterType = { Exclude = "Exclude" },
		},
		CFrame = CFrame,
		Vector3 = Vector3,
		RaycastParams = { new = params },
		OverlapParams = { new = params },
		os = {
			clock = function()
				return clock
			end,
		},
		task = {
			wait = function(seconds: number)
				local ends = clock + seconds
				while clock < ends do
					frame()
				end
			end,
		},
	},
})()

local function start()
	-- The way the player looked in the arena: at the pilot's face from close by.
	looked = Vector3.new(0.6, -0.2, -0.77).Unit
	camera.CameraType, camera.CFrame = "Custom", CFrame.lookAt(Vector3.zero, looked)
	during = nil
end

start()
StartViewClient.clear()
for _ = 1, 60 do
	frame()
end
local behind = camera.CFrame.LookVector:Dot(root.CFrame.LookVector)
assert(behind > 0.9, `The touch camera turned the view back: {behind} of it looks where the pilot looks`)
assert(camera.CameraType == "Custom", `The camera stays {camera.CameraType} after the view has settled`)

-- A crate that opens meanwhile takes the camera, and keeps it.
start()
local began = clock
during = function()
	if clock > began + 1 then
		camera.CameraType = "Scriptable"
	end
end
StartViewClient.clear()
assert(camera.CameraType == "Scriptable", "It took the camera away from a crate that opened")

print("hangarView: ok")
