--!strict
-- What a spectator sees when the mech they watch is destroyed, or when they switch to one that hasn't loaded yet. On
-- 2026-12-24 the view jumped to their own pilot in the hangar for a moment, and then to the next mech.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- Stands in for everything on the screen, which doesn't matter here.
local function anything(): any
	return setmetatable({}, {
		__index = function(self, key)
			local made = anything()
			rawset(self, key, made)
			return made
		end,
		__call = function()
			return anything()
		end,
	})
end

local world = {}
local function mech(at: any): any
	local made: any = {}
	made.PrimaryPart = {
		Position = at,
		CFrame = CFrame.new(at),
		AssemblyLinearVelocity = Vector3.zero,
		Parent = made,
		IsDescendantOf = function(_, of)
			return of == world and made.isHere
		end,
	}
	made.isHere = true
	made.IsA = function()
		return true
	end
	made.GetAttribute = function()
		return "Dana"
	end
	made.GetBoundingBox = function()
		return CFrame.new(at), Vector3.new(60, 100, 60)
	end
	return made
end

local PILOT = Vector3.new(0, 0, 3000)
local humanoid = {
	GetState = function()
		return "Running"
	end,
}
local character = {
	FindFirstChildOfClass = function()
		return humanoid
	end,
}
local watching: string? = nil
local player: any = {
	Character = character,
	GetAttribute = function()
		return watching
	end,
	WaitForChild = anything,
}
local camera: any = { CameraType = "Custom", CameraSubject = humanoid, CFrame = CFrame.new(PILOT) }
local loaded: { [string]: any } = {}
world = {
	CurrentCamera = camera,
	Spherecast = function() end,
	FindFirstChild = function() end,
	WaitForChild = function()
		return {
			FindFirstChild = function(_, name)
				return loaded[name]
			end,
		}
	end,
} :: any
local screen = { X = 1920, Y = 1022 }
local gui, back = anything(), anything()
local touch = { TouchControlsEnabled = true }
local steps: { [string]: (number) -> () } = {}
local clock = 0
local services: { [string]: any } = {
	ContextActionService = anything(),
	GuiService = touch,
	Players = {
		LocalPlayer = player,
		GetPlayers = function()
			return {}
		end,
	},
	ReplicatedStorage = {
		WaitForChild = function(_, name)
			return if name == "Shared"
				then {
					WaitForChild = function(_, module)
						return module
					end,
				}
				else {
					IsA = function()
						return true
					end,
				}
		end,
	},
	RunService = {
		BindToRenderStep = function(_, name, _, step)
			steps[name] = step
		end,
		UnbindFromRenderStep = function(_, name)
			steps[name] = nil
		end,
	},
	StarterPlayer = { CameraMinZoomDistance = 0.5, CameraMaxZoomDistance = 128 },
	UserInputService = anything(),
}
local cleared = 0
local modules: { [string]: any } = {
	CameraBoom = require("../src/shared/CameraBoom"),
	CameraFrame = require("../src/shared/CameraFrame"),
	MechSize = require("../src/shared/MechSize"),
	Overhead = { away = {}, update = function() end, clear = function() end },
	MouseAim = require("../src/shared/MouseAim"),
	LiftView = { ground = {} },
	PlayerSettings = {
		lookSpeed = function()
			return 1
		end,
	},
	MouseLock = {
		isHeld = function()
			return false
		end,
	},
	TvScale = {
		fit = function(item)
			gui = item
		end,
		size = function()
			return screen
		end,
	},
	ShopUi = setmetatable({
		button = function(_, text)
			local made = anything()
			if text == "BACK TO HANGAR" then
				back = made
			end
			return made
		end,
	}, { __index = anything }),
	StartView = {
		back = function()
			assert(camera.CameraSubject == humanoid, "It clears the view before the camera is back at the pilot")
			cleared += 1
		end,
	},
}
local function run(file: string): any
	return luau.load(luau.compile(fs.readFile(file)), {
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
				IsLoaded = function()
					return true
				end,
			},
			workspace = world,
			script = {
				Parent = {
					WaitForChild = function(_, name)
						return name
					end,
				},
			},
			require = function(name)
				return modules[name] or anything()
			end,
			Instance = { new = anything },
			Enum = {
				CameraType = { Custom = "Custom", Scriptable = "Scriptable" },
				RenderPriority = { Camera = { Value = 200 }, Last = { Value = 2000 } },
				RaycastFilterType = { Exclude = "Exclude" },
				HumanoidStateType = { Seated = "Seated" },
				KeyCode = {},
				FillDirection = {},
				SortOrder = {},
				AutomaticSize = {},
				TextXAlignment = {},
				TextTruncate = {},
				Font = {},
			},
			RaycastParams = {
				new = function()
					return {}
				end,
			},
			CFrame = CFrame,
			Vector3 = Vector3,
			Vector2 = roblox.Vector2,
			UDim = roblox.UDim,
			UDim2 = roblox.UDim2,
			os = {
				clock = function()
					return clock
				end,
			},
			task = {
				wait = function()
					coroutine.yield()
				end,
				spawn = function(action, ...)
					action(...)
				end,
				delay = function() end,
			},
		},
	})()
end
modules.MechCamera = run("src/client/MechCamera.luau")
local loop = coroutine.create(run("src/client/Spectator.luau").start)

-- A tenth of a second: the game looks once, and draws six frames. Roblox's camera stands 14 studs behind a pilot and
-- 200 behind a mech, and goes into a wreck. Returns how far the view is from a place.
local function draw()
	assert(coroutine.resume(loop))
	for _ = 1, 6 do
		clock += 1 / 60
		local subject = camera.CameraSubject
		if subject == humanoid then
			camera.CFrame = CFrame.new(PILOT + Vector3.new(0, 4, 14))
		else
			local far = if subject:IsDescendantOf(world) then 200 else 0
			camera.CFrame = CFrame.new(subject.Position + Vector3.new(0, 0, far))
		end
		for _, step in steps do
			step(1 / 60)
		end
	end
end
local function away(from: any): number
	return (camera.CFrame.Position - from).Magnitude
end

local A, B = Vector3.new(-1500, 60, 0), Vector3.new(1500, 60, 0)
loaded.A = mech(A)
watching = "A"
for _ = 1, 20 do
	draw()
end
assert(away(A) > 140 and away(A) < 320, `It isn't on the mech it watches, but {away(A)} studs away`)

-- The mech is destroyed. The server picks the next one a moment later, and that one takes a moment to load.
local at = camera.CFrame.Position
loaded.A.isHere = false
loaded.A = nil
draw()
assert(away(at) < 1, `The view jumps {away(at)} studs when the mech is destroyed`)
watching = "B"
for _ = 1, 10 do
	draw()
	assert(away(at) < 1, `The view jumps {away(at)} studs before the next mech is here`)
end
loaded.B = mech(B)
for _ = 1, 20 do
	draw()
end
assert(away(B) > 140 and away(B) < 320, `It isn't on the next mech, but {away(B)} studs away`)

-- The player switches to a mech that is still there, but not loaded yet.
watching = "A"
for _ = 1, 10 do
	draw()
	assert(away(B) < 320, `The view leaves the mech before the other one is here, {away(B)} studs`)
end
loaded.A = mech(A)
draw()
assert(away(A) < 320, `It doesn't switch once the mech is here, but is {away(A)} studs away`)
assert(cleared == 0, "It turned the view as if the player was back in the hangar")

-- Back to the hangar, also from a mech that is gone.
loaded.A.isHere = false
loaded.A = nil
draw()
watching = nil
draw()
assert(away(PILOT) < 20, `Back in the hangar, the view is {away(PILOT)} studs from the pilot`)
assert(cleared == 1, "Back in the hangar, nothing keeps the rig out of the view")

-- Someone who walked to a seat stays there between fights, and sees their own pilot.
loaded.B.isHere, watching = true, "B"
draw()
assert(away(B) < 320, "It doesn't watch the second time")
watching = ""
draw()
assert(away(PILOT) < 20, `Without a fight, the view is {away(PILOT)} studs from the pilot`)

-- Getting up again before the first mech has loaded, or while nobody fights. The server brings them home all the same.
for _, name in { "Someone far away", "" } do
	watching = nil
	draw()
	local before = cleared
	watching = name
	draw()
	watching = nil
	draw()
	assert(cleared == before + 1, `Getting up from "{name}", nothing keeps the rig out of the view`)
end

-- On an upright phone, the thumbstick and the jump button lay over the buttons that switch mechs, and the way back over
-- the time of the match. The time is in the top 90 pixels, 190 wide in the middle. The row is the bottom 62.
watching = "B"
for _, size in { { X = 389, Y = 704 }, { X = 360, Y = 582 }, { X = 560, Y = 800 }, { X = 844, Y = 332 } } do
	screen = size
	draw()
	assert(not touch.TouchControlsEnabled, "The thumbstick and the jump button lie over the buttons")
	local at, anchor, wide = back.Position, back.AnchorPoint, back.Size.X.Offset
	local left = at.X.Scale * size.X + at.X.Offset - anchor.X * wide
	local top = at.Y.Scale * size.Y + at.Y.Offset - anchor.Y * back.Size.Y.Offset
	assert(left >= 0 and left + wide <= size.X, `The way back goes from {left} to {left + wide} on {size.X}`)
	assert(top > 90 or left > size.X / 2 + 95, `The way back covers the time on a screen of {size.X} by {size.Y}`)
	assert(top + back.Size.Y.Offset <= size.Y - 62 or left > size.X / 2 + 174, "The way back covers the row")
end
watching = nil
draw()
assert(touch.TouchControlsEnabled and not gui.Enabled, "Back in the hangar, nobody can walk")

print("watchView: ok")
