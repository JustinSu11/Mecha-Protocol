-- A new player gets into their mech while the game still loads. On a phone and on a controller the mech turns with the
-- camera, and Roblox's camera starts out looking anywhere. On a touch screen it also keeps going back to where it looked
-- itself a frame ago, whatever a script does, unless it is a `Track` camera (ClassicCamera in Roblox's PlayerModule). In two
-- tries in Studio on 2027-01-01, 2 of 23 players on a phone started with their back to the target. Here the real camera
-- code follows a mech, with stand-ins for the game around it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local AHEAD, ASIDE = Vector3.new(0, 0, -1), Vector3.new(1, 0, 0)

-- How far the view points to where the mech faced at first, from 1 (that way) to -1 (backward), once the game has
-- loaded. `turns` is whether the mech turns with the camera, as on a phone, and `goesBack` whether Roblox's camera goes
-- back to its own way, as on a touch screen.
local function start(turns: boolean, goesBack: boolean, loadsIn: number): number
	local clock, isLoaded = 0, false
	local waiting: { thread } = {}
	local camera: any = { CameraType = "Custom", CFrame = CFrame.lookAlong(Vector3.zero, ASIDE) }
	local root: any = { Position = Vector3.zero, CFrame = CFrame.lookAlong(Vector3.zero, AHEAD) }
	root.AssemblyLinearVelocity = Vector3.zero
	root.IsDescendantOf = function()
		return true
	end
	local mech = {
		Parent = {},
		IsA = function()
			return true
		end,
		GetAttribute = function() end,
		GetBoundingBox = function()
			return CFrame.new(), Vector3.new(60, 100, 60)
		end,
	}
	root.Parent = mech
	local draw: (number) -> ()
	local services: { [string]: any } = {
		Players = {
			LocalPlayer = {},
			GetPlayers = function()
				return {}
			end,
		},
		RunService = {
			BindToRenderStep = function(_, _, _, step)
				draw = step
			end,
		},
	}
	local modules: { [string]: any } = {
		CameraBoom = require("../src/shared/CameraBoom"),
		CameraFrame = require("../src/shared/CameraFrame"),
		MechSize = require("../src/shared/MechSize"),
		MouseAim = require("../src/shared/MouseAim"),
		LiftView = { ground = {} },
		Overhead = { away = {}, update = function() end, clear = function() end },
		MouseLock = {
			isHeld = function()
				return false
			end,
		},
		PlayerSettings = {
			lookSpeed = function()
				return 1
			end,
		},
	}
	local folder: any = {
		WaitForChild = function(self, name)
			return if name == "Shared" then self else name
		end,
	}
	services.ReplicatedStorage = folder
	local MechCamera: any = luau.load(luau.compile(fs.readFile("src/client/MechCamera.luau")), {
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
				IsLoaded = function()
					return isLoaded
				end,
				Loaded = {
					Wait = function()
						table.insert(waiting, coroutine.running())
						coroutine.yield()
					end,
				},
			},
			workspace = {
				CurrentCamera = camera,
				Spherecast = function() end,
				FindFirstChild = function() end,
			},
			script = { Parent = folder },
			require = function(name)
				return modules[name]
			end,
			Enum = {
				CameraType = { Custom = "Custom", Track = "Track", Scriptable = "Scriptable" },
				RenderPriority = { Camera = { Value = 200 } },
				RaycastFilterType = { Exclude = "Exclude" },
			},
			RaycastParams = {
				new = function()
					return {}
				end,
			},
			CFrame = CFrame,
			Vector3 = Vector3,
			os = {
				clock = function()
					return clock
				end,
			},
			task = {
				spawn = function(action, ...)
					coroutine.wrap(action)(...)
				end,
				delay = function() end,
			},
		},
	})()

	local own: any = ASIDE
	MechCamera.follow(mech, root)
	for _ = 1, math.ceil((loadsIn + 2) * 60) do
		clock += 1 / 60
		if clock >= loadsIn and not isLoaded then
			isLoaded = true
			for _, thread in waiting do
				coroutine.resume(thread)
			end
		end
		if turns then
			local look = camera.CFrame.LookVector
			root.CFrame = CFrame.lookAlong(Vector3.zero, Vector3.new(look.X, 0, look.Z).Unit)
		end
		-- Until it has started up, Roblox's camera looks where it likes. Afterwards it stays where it was turned.
		local isOwn = not isLoaded or (goesBack and camera.CameraType == "Custom")
		own = if isOwn then own else camera.CFrame.LookVector
		camera.CFrame = CFrame.lookAlong(own * -200, own)
		draw(1 / 60)
	end
	assert(camera.CameraType == "Custom", "Roblox's camera stays changed")
	local look = camera.CFrame.LookVector
	return Vector3.new(look.X, 0, look.Z).Unit:Dot(AHEAD)
end

for _, loadsIn in { 0, 0.1, 3 } do
	for name, kind in { phone = { true, true }, controller = { true, false }, keyboard = { false, false } } do
		local ahead = start(kind[1], kind[2], loadsIn)
		assert(ahead > 0.99, `On a {name}, loaded after {loadsIn} s, the view isn't straight ahead: {ahead}`)
	end
end
print("ok: a new player looks where their mech faced, however long the game loads")
