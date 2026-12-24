--!strict
-- When a mech is wrecked, its pilot dies in the rig and wakes up as a new clone a few seconds later. On 2026-12-24 the
-- camera sat inside that dead body behind the match results. The arena has to stay in view behind them until the clone is
-- awake. A pilot who gets out alive has the camera back at once.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local clock, frames = 0, 0
local beat: (() -> ())? = nil
local added: thread? = nil
-- What runs every frame.
local drawing: (() -> ())? = nil
local player: any = {
	CharacterAdded = {
		Wait = function()
			added = coroutine.running()
			return coroutine.yield()
		end,
	},
}
local camera: any = {}
-- With `late`, what the camera needs of it arrives after the body itself. In Studio the camera went back too early, and
-- the inside of the wreck flashed up for two frames.
local function newBody(health: number, late: boolean?): any
	local humanoid = { Health = health }
	local arrived: { [string]: boolean } = if late then {} else { Humanoid = true }
	return {
		humanoid = humanoid,
		arrived = arrived,
		home = nil,
		GetAttribute = function(self, name: string)
			return if name == "Home" then self.home else nil
		end,
		FindFirstChildOfClass = function()
			return if arrived.Humanoid then humanoid else nil
		end,
		WaitForChild = function(_, name: string)
			assert(camera.CameraType == "Scriptable", `The view left the wreck before the clone's {name} was there`)
			arrived[name] = true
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
		BindToRenderStep = function(_, name, _, step)
			if name == "LastView" then
				drawing = step
				step()
			end
		end,
		UnbindFromRenderStep = function()
			drawing = nil
		end,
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
			return {
				beyond = function()
					return 0
				end,
				range = function()
					return 140, 320
				end,
				start = function()
					return 140
				end,
			}
		end,
		Enum = {
			CameraType = { Custom = "Custom", Scriptable = "Scriptable" },
			RenderPriority = { Camera = { Value = 200 }, Last = { Value = 2000 } },
		},
		Vector3 = { zAxis = {} },
		os = {
			clock = function()
				return clock
			end,
		},
		task = { delay = function() end, spawn = function() end },
	},
})()

local mech = { Name = "Root of the mech" }
local function start(health: number)
	player.Character = newBody(health)
	player.CameraMaxZoomDistance = 320
	camera.CameraType, camera.CameraSubject, camera.CFrame = "Custom", mech, "at the wreck"
	added, beat, frames = nil, nil, 0
end

-- The death arrives a frame after the mech is gone, because the server destroys the mech first.
start(100)
local dead = player.Character
beat = function()
	dead.humanoid.Health = 0
end
local isBack = false
local waiting = coroutine.create(function()
	MechCamera.leave()
	isBack = true
end)
assert(coroutine.resume(waiting))
assert(added, "It doesn't wait for the new clone")
assert(
	camera.CameraType == "Scriptable" and camera.CameraSubject == mech,
	"The view left the wreck before the clone woke up"
)
-- Roblox can take the camera back by itself when the clone spawns.
camera.CameraType, camera.CFrame = "Custom", "somewhere else"
assert(drawing, "Nothing holds the view at the wreck")
drawing()
assert(camera.CFrame == "at the wreck", "Roblox took the view away from the wreck")
-- The clone stands at a spawn point at first. The server needs up to 5 seconds until its rig has loaded.
local clone = newBody(100, true)
local wokeAt = clock
beat = function()
	assert(camera.CameraType == "Scriptable", "The spawn point shows before the clone is at its rig")
	clone.home = if clock > wokeAt + 4.9 then true else nil
end
player.Character = clone
assert(coroutine.resume(added :: thread, player.Character))
assert(isBack, "It never comes back from the wreck")
assert(clone.home, "The spawn point shows before the clone is at its rig")
assert(clock < wokeAt + 5.1, "The view stays at the wreck though the clone is at its rig")
for _, name in { "Humanoid", "HumanoidRootPart", "Head" } do
	assert(player.Character.arrived[name], `The camera goes to a clone without its {name}`)
end
assert(not drawing and camera.CameraType == "Custom", "The view stayed at the wreck after the clone woke up")
assert(camera.CameraSubject == player.Character.humanoid, "The camera isn't on the new clone")
assert(player.CameraMaxZoomDistance <= 14, "The camera stays as far out as it was for the mech")

-- Getting out alive, for example at the end of a won match.
-- Meanwhile Roblox's camera zoomed into the middle of the mech that is gone, for a tenth of a second in Studio.
start(100)
beat = function()
	camera.CFrame = "inside the mech"
	if drawing then
		drawing()
	end
	assert(camera.CFrame == "at the wreck", "The view jumps into the mech before it gets back to the pilot")
end
MechCamera.leave()
assert(added == nil and camera.CameraType == "Custom", "It waits for a new clone though the pilot is alive")
assert(not drawing, "The view is still held after the pilot got out")
assert(camera.CameraSubject == player.Character.humanoid, "The camera isn't on the pilot who got out")
assert(frames <= 12, `A pilot who got out waits {frames} frames for the camera`)

-- WATCH and PRACTICE on the card after a death can put the camera on another mech before this is done.
start(0)
waiting = coroutine.create(MechCamera.leave)
assert(coroutine.resume(waiting))
local watched = { Name = "Root of the mech they watch" }
MechCamera.follow({}, watched)
player.Character = newBody(100)
wokeAt = clock
assert(coroutine.resume(added :: thread, player.Character))
assert(clock < wokeAt + 0.1, "The mech they watch only shows once their clone is at its rig")
assert(coroutine.status(waiting) == "dead" and camera.CameraType == "Custom", "The view stayed at the wreck")
assert(camera.CameraSubject == watched, "The camera left the mech that the player watches")
assert(player.CameraMaxZoomDistance > 14, "The camera is as close to the watched mech as to a pilot on foot")

-- If the server never brings them to a rig, the player still gets the camera back.
start(0)
waiting = coroutine.create(MechCamera.leave)
assert(coroutine.resume(waiting))
player.Character = newBody(100)
wokeAt = clock
assert(coroutine.resume(added :: thread, player.Character))
assert(coroutine.status(waiting) == "dead" and clock < wokeAt + 10, "The view stays at the wreck forever")
assert(camera.CameraSubject == player.Character.humanoid, "The camera isn't on the clone without a rig")

-- That wait is only a way out. The server has to say so as soon as they are at their rig.
local docks = fs.readFile("src/server/Docks.luau")
local wakes = assert(string.find(docks, "local function wakeUp", 1, true))
local brings = assert(string.find(docks, "Docks.bringHome(player)", wakes, true))
assert(
	string.find(docks, 'character:SetAttribute("Home", true)', brings, true),
	"The server doesn't say that the clone is at its rig"
)

print("wreckView: ok")
