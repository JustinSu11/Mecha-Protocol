-- A new player gets into their mech while the game still loads. On a phone and on a controller the mech turns with the
-- camera, and Roblox's camera starts out looking anywhere. On a touch screen it also keeps going back to where it looked
-- itself a frame ago, whatever a script does, unless it is a `Track` camera (ClassicCamera in Roblox's PlayerModule). In two
-- tries in Studio on 2027-01-01, 2 of 23 players on a phone started with their back to the target. Here the real camera
-- code follows a mech, with stand-ins for the game around it.
--
-- And whoever only holds FIRE has to destroy the target. In Studio on 2027-01-01 the crosshair started at the lower edge of
-- it on a phone with a notch, one part fell off, and every later shot went between its legs.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Damage = require("../src/shared/Damage")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")
local CFrame, Vector2, Vector3 = roblox.CFrame, roblox.Vector2, roblox.Vector3

local AHEAD, ASIDE = Vector3.new(0, 0, -1), Vector3.new(1, 0, 0)

-- The target, 320 studs ahead, and where the server tells the camera to look.
local TARGET = Vector3.new(0, 0, -320)
local LOOK_AT = TARGET + Vector3.new(0, 5, 0)

-- The camera once the game has loaded. `aim` is where the crosshair points, seen from the camera. `turns` is whether the mech turns with the camera, as on a phone, and `goesBack` whether Roblox's camera goes
-- back to its own way, as on a touch screen.
local function start(turns: boolean, goesBack: boolean, loadsIn: number, aim: any): any
	local clock, isLoaded = 0, false
	local waiting: { thread } = {}
	local camera: any = { CameraType = "Custom", CFrame = CFrame.lookAlong(Vector3.zero, ASIDE) }
	camera.ViewportSize = Vector2.new(640, 340)
	function camera.ViewportPointToRay()
		return { Direction = camera.CFrame:VectorToWorldSpace(aim) }
	end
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
		GetAttribute = function(_, name)
			return if name == "LookAt" then LOOK_AT else nil
		end,
		-- The starter mech's.
		GetBoundingBox = function()
			return CFrame.new(0, -14.5, 0), Vector3.new(62, 91, 60)
		end,
	}
	root.Parent = mech
	local draw: (number) -> ()
	local services: { [string]: any } = {
		Players = {
			LocalPlayer = {
				GetAttribute = function(_, name)
					return name == "InFirstFight"
				end,
			},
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
	return camera.CFrame
end

-- The first part of the target that a shot hits, and how far away that is.
local function hitBy(from: any, way: any, state: Damage.State): (number?, number)
	local first: number?, least = nil, math.huge
	for index, spot in MechLayout.place(StarterKit.build) do
		local size = Parts.list[StarterKit.build[index].id].size
		-- It faces the player, so its left is on their right.
		local at = { -spot.position.x + TARGET.X, spot.position.y + TARGET.Y, -spot.position.z + TARGET.Z }
		local near, far = 0, math.huge
		for axis, name in { "X", "Y", "Z" } do
			local one = (at[axis] - size[axis] / 2 - from[name]) / way[name]
			local other = (at[axis] + size[axis] / 2 - from[name]) / way[name]
			near, far = math.max(near, math.min(one, other)), math.min(far, math.max(one, other))
		end
		if state.attached[index] and near < far and near < least then
			first, least = index, near
		end
	end
	return first, least
end

-- How many shots someone who never moves the crosshair needs to destroy the target. Nothing if one misses.
local function shotsToWin(view: any, aim: any): number?
	local state, gun = Damage.new(StarterKit.build), Vector3.new(16, 25, 0)
	local way = view:VectorToWorldSpace(aim).Unit
	for shot = 1, 20 do
		-- A crosshair beside the target is on the ground, 60 studs below the middle of both mechs.
		local seen, distance = hitBy(view.Position, way, state)
		local spot = view.Position + way * (if seen then distance else (view.Position.Y + 60) / -way.Y)
		local hit = hitBy(gun, (spot - gun).Unit, state)
		if not hit then
			return nil
		end
		-- It explodes with a third of its Power left, as the design doc says.
		if Damage.carry(state, hit, 224, math.huge).exploded or Damage.powerLeft(state) <= 1 / 3 then
			return shot
		end
	end
	return nil
end

-- How far the crosshair is from the middle of what the camera draws, in shares of the distance. Half the height of the
-- screen is 0.7 at Roblox's usual field of view.
local AIMS = {
	["no notch"] = Vector3.new(0, 0, -1),
	["the phone in Studio, 340 of 360 pixels"] = Vector3.new(0, -10 / 180 * 0.7, -1),
	["an upright iPhone, 59 pixels at the top and 34 at the bottom of 852"] = Vector3.new(0, -12.5 / 426 * 0.7, -1),
	["a camera hole on the left, 40 pixels of a phone 360 high"] = Vector3.new(20 / 180 * 0.7, 0, -1),
}
for screen, aim in AIMS do
	for _, loadsIn in { 0, 0.1, 3 } do
		for name, kind in { phone = { true, true }, controller = { true, false }, keyboard = { false, false } } do
			local view = start(kind[1], kind[2], loadsIn, aim)
			local look = view:VectorToWorldSpace(aim)
			local ahead = Vector3.new(look.X, 0, look.Z).Unit:Dot(AHEAD)
			local case = `on a {name} with {screen}, loaded after {loadsIn} s`
			assert(ahead > 0.99, `The view isn't straight ahead {case}: {ahead}`)
			local shots = shotsToWin(view, aim)
			assert(shots and shots <= 5, `Holding FIRE doesn't destroy the target {case}`)
		end
	end
end
print(
	"ok: a new player starts with the crosshair on the target, however long the game loads, and only has to hold FIRE"
)
