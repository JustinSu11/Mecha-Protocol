--!strict
-- The camera has to end up where StartView puts it. On 2026-12-24 it stayed close behind the pilot on a phone after a
-- defeat, because Roblox's touch camera turns the view back to where it was a frame ago.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local StartView = require("../src/shared/StartView")

local DISTANCE = 14
-- How far from the pilot the player has zoomed out.
local zoom = DISTANCE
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
	Parent = {},
	FindFirstChild = function()
		return root
	end,
	WaitForChild = function()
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
		camera.CFrame = CFrame.lookAt(head - looked * zoom, head)
	end
	if during then
		during()
	end
end

-- What stands around the pilot: whether a line from one point to another is blocked.
local blocked: ((from: any, line: any) -> boolean)? = nil
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			Character = character,
			CharacterAdded = { Connect = function() end },
		},
	},
	ReplicatedStorage = {
		WaitForChild = function()
			return { WaitForChild = function() end }
		end,
	},
	RunService = {
		RenderStepped = {
			Wait = frame,
		},
		Heartbeat = {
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
			Raycast = function(_, from, line)
				return if blocked and blocked(from, line) then {} else nil
			end,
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
			spawn = function(run, ...)
				run(...)
			end,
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
	during, blocked = nil, nil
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

-- On 2026-12-24 the first view after joining was solid yellow in 1 of 3 tries, because the pilot already stood at the
-- rig when the game started to look for the jump there. The back of a rig is closed.
local function closedBehind(from: any, line: any): boolean
	local ends = from + line
	return math.min(from.Z, ends.Z) < root.Position.Z - 4
end
-- Roblox starts with a view from behind.
local function join()
	start()
	looked = root.CFrame.LookVector
	camera.CFrame = CFrame.lookAt(Vector3.zero, looked)
end
join()
blocked = closedBehind
StartViewClient.start()
local look = camera.CFrame.LookVector:Dot(root.CFrame.LookVector)
assert(look < 0.1, `The first view looks through the back of the rig: {look}`)

-- Usually the server moves them there a moment later.
local home, spawnedAt = root.Position, Vector3.new(0, 3, 3411)
join()
began = clock
root.Position = spawnedAt
during = function()
	if clock > began + 0.5 then
		root.Position, blocked = home, closedBehind
	end
end
StartViewClient.start()
look = camera.CFrame.LookVector:Dot(root.CFrame.LookVector)
assert(look < 0.1, `The view stays as it was at the spawn point: {look}`)
assert(camera.CameraType == "Custom", `The camera stays {camera.CameraType} after the pilot got to the rig`)

-- A new player starts inside a mech, and its camera is not touched.
join()
local pilot = camera.CameraSubject
camera.CameraSubject = {
	IsDescendantOf = function()
		return false
	end,
}
local kept = true
during = function()
	kept = kept and camera.CameraType == "Custom"
end
StartViewClient.start()
assert(kept, "It took the camera away from the mech that a new player starts in")
camera.CameraSubject = pilot

-- On 2026-12-24 a player who had zoomed in couldn't turn the view slowly for the first 8 seconds. It snapped back.
join()
zoom = 6
began = clock
local turned = 0
during = function()
	if clock > began + 1.2 and turned < 90 then
		-- 30 degrees a second.
		turned += 0.5
		camera.CFrame *= CFrame.Angles(0, math.rad(0.5), 0)
		looked = camera.CFrame.LookVector
	end
end
StartViewClient.clear()
while turned < 90 do
	frame()
end
look = camera.CFrame.LookVector:Dot(root.CFrame.LookVector)
assert(math.abs(look) < 0.1, `Turned by 90 degrees, a view from close by still looks {look} where the pilot looks`)
zoom = DISTANCE

-- After watching a fight, the server brings the pilot from the seat to their rig. The view can be blocked there.
start()
began = clock
root.Position = spawnedAt
during = function()
	if clock > began + 0.3 then
		root.Position, blocked = home, closedBehind
	end
end
StartViewClient.back()
look = camera.CFrame.LookVector:Dot(root.CFrame.LookVector)
assert(look < 0.1, `After watching, the view looks through the back of the rig: {look}`)

print("hangarView: ok")
