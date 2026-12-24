--!strict
-- When a mech is wrecked, its pilot dies in the rig and wakes up as a new clone a few seconds later. On 2026-12-24 the
-- camera sat inside that dead body behind the match results. The arena has to stay in view behind them until the clone is
-- awake. A pilot who gets out alive has the camera back at once.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local clock, frames = 0, 0
local beat: (() -> ())? = nil
local added: thread? = nil
local player: any = {
	CharacterAdded = {
		Wait = function()
			added = coroutine.running()
			return coroutine.yield()
		end,
	},
}
local camera: any = {}
-- With `late`, its Humanoid arrives a few frames after the body, as on a slow connection.
local function newBody(health: number, late: boolean?): any
	local humanoid = { Health = health }
	local arrived = not late
	return {
		humanoid = humanoid,
		FindFirstChildOfClass = function()
			return if arrived then humanoid else nil
		end,
		WaitForChild = function(_, name: string)
			assert(name == "Humanoid", `Waits for {name}`)
			arrived = true
			return humanoid
		end,
	}
end
local services: { [string]: any } = {
	Players = { LocalPlayer = player },
	ReplicatedStorage = {
		WaitForChild = function()
			return { WaitForChild = function() end }
		end,
	},
	RunService = {
		Heartbeat = {
			Wait = function()
				frames += 1
				clock += 1 / 60
				if beat then
					beat()
				end
			end,
		},
	},
	StarterPlayer = { CameraMinZoomDistance = 0.5, CameraMaxZoomDistance = 128 },
	UserInputService = {},
}
local MechCamera = luau.load(luau.compile(fs.readFile("src/client/MechCamera.luau")), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		workspace = { CurrentCamera = camera },
		script = { Parent = { WaitForChild = function() end } },
		require = function()
			return {}
		end,
		Enum = { CameraType = { Custom = "Custom", Scriptable = "Scriptable" } },
		Vector3 = { zAxis = {} },
		os = {
			clock = function()
				return clock
			end,
		},
		task = { delay = function() end },
	},
})()

local mech = { Name = "Root of the mech" }
local function start(health: number)
	player.Character = newBody(health)
	player.CameraMaxZoomDistance = 320
	camera.CameraType, camera.CameraSubject = "Custom", mech
	added, beat, frames = nil, nil, 0
end

-- The death arrives a frame after the mech is gone, because the server destroys the mech first.
start(100)
local dead = player.Character
beat = function()
	dead.humanoid.Health = 0
end
local isBack: boolean? = nil
local waiting = coroutine.create(function()
	isBack = MechCamera.leave()
end)
assert(coroutine.resume(waiting))
assert(added, "It doesn't wait for the new clone")
assert(
	camera.CameraType == "Scriptable" and camera.CameraSubject == mech,
	"The view left the wreck before the clone woke up"
)
player.Character = newBody(100, true)
assert(coroutine.resume(added :: thread, player.Character))
assert(isBack == false, "It says the view is at the pilot already, though the clone still has to get to the rig")
assert(camera.CameraType == "Custom", "The view stayed at the wreck after the clone woke up")
assert(camera.CameraSubject == player.Character.humanoid, "The camera isn't on the new clone")
assert(player.CameraMaxZoomDistance <= 14, "The camera stays as far out as it was for the mech")

-- Getting out alive, for example at the end of a won match.
start(100)
assert(MechCamera.leave() == true, "The view isn't back at a pilot who got out alive")
assert(added == nil and camera.CameraType == "Custom", "It waits for a new clone though the pilot is alive")
assert(camera.CameraSubject == player.Character.humanoid, "The camera isn't on the pilot who got out")
assert(frames <= 12, `A pilot who got out waits {frames} frames for the camera`)

print("wreckView: ok")
