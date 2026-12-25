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
-- The dock the pilot stands at, once it has loaded, with its desk beside them.
local docks: { any } = {}
local function part(position: any): any
	return {
		Position = position,
		IsA = function(_, class)
			return class == "BasePart"
		end,
	}
end
local function holds(children: { [string]: any }): any
	return {
		FindFirstChild = function(_, name)
			return children[name]
		end,
		GetChildren = function()
			return docks
		end,
	}
end
local function dockWithDesk(beside: any): any
	local controls = holds({ BuildHere = part(root.CFrame:PointToWorldSpace(beside)) })
	return holds({ Rig = part(root.Position), BuilderControls = controls })
end
-- Their mech stands far from the desk, and the prompt at the desk says whose dock it is.
local function dockWithMech(desk: any, mech: any, owner: number): any
	local prompt = {
		GetAttribute = function(_, name)
			return if name == "Owner" then owner else nil
		end,
	}
	local controls = holds({ BuildHere = part(desk) })
	return holds({
		Rig = part(desk + Vector3.new(19, 0, 0)),
		BuilderControls = controls,
		BuildPrompt = prompt,
		MechSpot = part(mech),
	})
end
local yard = holds({ HangarRing = holds({ Docks = holds({}) }) })
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			UserId = 7,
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
			FindFirstChild = function(_, name)
				return if name == "SoloYard" then yard else nil
			end,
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

-- In the first Studio try on 2026-12-24 the menu at the left edge covered the BUILD sign of the desk. So the view turns
-- 20 degrees to the desk, whichever side it stands on. The dock can load a moment after the pilot is there.
local function turnedToDesk(): number
	local at = root.CFrame:VectorToObjectSpace(camera.CFrame.LookVector)
	return math.deg(math.atan2(at.X, -at.Z))
end
for side, name in { [-19] = "left", [19] = "right" } do
	for _, late in { 0, 2 } do
		join()
		began = clock
		docks = {}
		local dock = dockWithDesk(Vector3.new(side, 0, 0))
		during = function()
			if clock >= began + late then
				docks = { dock }
			end
		end
		during()
		StartViewClient.clear()
		local degrees = turnedToDesk()
		assert(
			math.abs(degrees - 20 * math.sign(side)) < 1,
			`With the desk on the {name}, loaded after {late} s, the view turns {degrees} degrees to the right`
		)
	end
end
-- Away from the docks it stays straight behind the pilot.
join()
docks = { dockWithDesk(Vector3.new(19, 0, 0)) }
root.Position += Vector3.new(0, 0, 400)
StartViewClient.clear()
root.Position = home
assert(math.abs(turnedToDesk()) < 1, `Away from its dock the view turns {turnedToDesk()} degrees`)
-- Something stands where the turned view would look from.
join()
docks = { dockWithDesk(Vector3.new(-19, 0, 0)) }
local pole = root.CFrame:PointToWorldSpace(Vector3.new(4.8, 6, 13.2))
blocked = function(from: any, line: any): boolean
	return (from - pole).Magnitude < 2 or (from + line - pole).Magnitude < 2
end
StartViewClient.clear()
assert(math.abs(turnedToDesk()) < 1, `Something is in the way, and the view still turns {turnedToDesk()} degrees`)

-- On 2026-12-25 a new player built at the desk, pressed EXIT and looked down the hangar: the pilot faces the desk, and
-- the mech stands 111 degrees to the side. The design doc wants the pilot with the mech behind them.
local function awayFrom(target: any): number
	local to = (target - root.Position) * Vector3.new(1, 0, 1)
	local at = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
	return math.deg(math.acos(math.clamp(to.Unit:Dot(at.Unit), -1, 1)))
end
for _, degrees in { 111, -111, 180 } do
	join()
	local desk = root.CFrame:PointToWorldSpace(Vector3.new(0, 0, -4))
	local mech = root.Position + (root.CFrame * CFrame.Angles(0, math.rad(degrees), 0)).LookVector * 90
	docks = {
		dockWithMech(desk + Vector3.new(400, 0, 0), mech + Vector3.new(400, 0, 0), 8),
		dockWithMech(desk, mech, 7),
	}
	StartViewClient.clear(true)
	assert(awayFrom(mech) < 1, `At the desk, the view after EXIT is {awayFrom(mech)} degrees away from the mech`)
end
-- A post at the edge of that view doesn't turn it away.
join()
local mech = root.CFrame:PointToWorldSpace(Vector3.new(90, 0, 0))
docks = { dockWithMech(root.CFrame:PointToWorldSpace(Vector3.new(0, 0, -4)), mech, 7) }
local post = root.CFrame:PointToWorldSpace(Vector3.new(0, 2 - 4, 3))
blocked = function(from: any, line: any): boolean
	return (from + line - post).Magnitude < 1.5
end
StartViewClient.clear(true)
assert(awayFrom(mech) < 1, `Because of a post at its edge the view is {awayFrom(mech)} degrees away from the mech`)

print("hangarView: ok")
