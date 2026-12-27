--!strict
-- Roblox's thumbstick and jump button have to go while a crate opens. On 2026-12-25 the jump button of an iPhone lay over
-- the open crate. Runs the real src/client/CrateScene.luau with stand-ins for Roblox and for what it draws.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Celebration = require("../src/shared/Celebration")
local Crates = require("../src/shared/Crates")
local Grades = require("../src/shared/Grades")
local Parts = require("../src/shared/Parts")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- Something that takes every call, gives one more, and has every field.
local function thing(fields: any?): any
	return setmetatable(if type(fields) == "table" then fields else {}, {
		__index = function(self, key)
			local made = thing()
			rawset(self, key, made)
			return made
		end,
		__call = function()
			return thing()
		end,
	})
end

local clock = 0
local during: () -> () = function() end
local gui: any = thing({ TouchControlsEnabled = true, ReducedMotionEnabled = false, TopbarInset = { Height = 58 } })
-- How far down the heading is, in pixels.
local heading: any = {}
local isSkipped = false
-- What plays instead of the crate, and whether it loaded.
local film: any, hasLoaded = nil, false

local crateSize = Vector3.new(16, 11, 12)
local crate: any = thing({
	GetDescendants = function()
		return {}
	end,
	GetExtentsSize = function()
		return crateSize
	end,
	GetPivot = function()
		return CFrame.new()
	end,
})
local mech: any = thing({
	Parent = {},
	IsA = function()
		return true
	end,
	GetAttribute = function() end,
	GetDescendants = function()
		return {}
	end,
	GetBoundingBox = function()
		return CFrame.new(0, 50, 0), Vector3.new(60, 100, 60)
	end,
})
local pilot: any = thing({
	FindFirstChildOfClass = function()
		return { Health = 100 }
	end,
	GetPivot = function()
		return CFrame.new(0, 3, 80)
	end,
})
local screen = roblox.Vector2.new(375, 667)
local camera: any = { ViewportSize = screen, FieldOfView = 70, CFrame = CFrame.new() }
local prizeFrom, prizeTo, prizeRoom = CFrame.new(), CFrame.new(), 0
local modules: { [string]: any } = {
	AlertLayout = { SMALL = 500 },
	Celebration = Celebration,
	Crates = Crates,
	Grades = Grades,
	Parts = Parts,
	CrateFilms = {
		find = function()
			return film
		end,
	},
	CrateFilm = {
		play = function()
			during()
			return hasLoaded
		end,
	},
	CrateModels = {
		create = function()
			return crate, crate
		end,
		motion = function()
			return CFrame.new()
		end,
		blown = function()
			return CFrame.new()
		end,
		seam = function()
			return 6
		end,
	},
	CrateAura = {
		build = function()
			return function() end
		end,
	},
	CrateLight = {
		build = function()
			return thing()
		end,
	},
	CratePrize = {
		build = function(_, from: CFrame, to: CFrame, room: number)
			prizeFrom, prizeTo, prizeRoom = from, to, room
			return thing()
		end,
	},
	PlayerSettings = {
		hasFewerFlashes = function()
			return false
		end,
	},
	CrateBurst = {
		PAD_HIGH = 1,
		build = function()
			return thing()
		end,
	},
	SkipCover = {
		plate = function()
			heading.Position = roblox.UDim2.new(0.5, 0, 0, 12)
			return heading
		end,
		add = function()
			return {
				button = {},
				isSkipped = function()
					return isSkipped
				end,
				listen = function() end,
				close = function() end,
			}
		end,
	},
	ShopUi = thing({
		pick = function(value: number)
			return value
		end,
		text = function(size: number)
			return size
		end,
		gradeColor = function()
			return roblox.Color3.new(1, 0.5, 0)
		end,
	}),
	TvScale = {
		fit = function() end,
		at = function()
			return screen
		end,
	},
}
local services: { [string]: any } = {
	GuiService = gui,
	ProximityPromptService = {},
	Players = { LocalPlayer = thing({ UserId = 7, Character = pilot }) },
	ReplicatedStorage = {
		WaitForChild = function()
			return {
				WaitForChild = function(_, name)
					return name
				end,
			}
		end,
	},
	TweenService = {
		Create = function()
			return thing()
		end,
	},
	RunService = {
		PreRender = {
			Wait = function()
				clock += 1 / 60
				during()
			end,
		},
	},
}
local CrateScene = luau.load(luau.compile(fs.readFile("src/client/CrateScene.luau")), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		workspace = {
			CurrentCamera = camera,
			FindFirstChild = function()
				return {
					FindFirstChild = function()
						return mech
					end,
					-- The middle of the hangar's yard, where a film plays.
					GetAttribute = function()
						return Vector3.new()
					end,
				}
			end,
			Raycast = function() end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name: string)
			return modules[name] or thing()
		end,
		os = {
			clock = function()
				return clock
			end,
		},
		Enum = thing(),
		Instance = { new = thing },
		RaycastParams = { new = thing },
		TweenInfo = { new = thing },
		CFrame = CFrame,
		Vector3 = Vector3,
		Color3 = roblox.Color3,
		Vector2 = roblox.Vector2,
		UDim2 = roblox.UDim2,
	},
})()

-- Opens a crate and says for how many frames it ran, and for how many of them the controls were there.
local function open(had: boolean, change: ((frame: number) -> ())?): (number, number)
	gui.TouchControlsEnabled, isSkipped = had, false
	local frames, shown = 0, 0
	during = function()
		frames += 1
		shown += if gui.TouchControlsEnabled then 1 else 0
		if change then
			change(frames)
		end
	end
	CrateScene.play("Rustbox", "JunkCannon")
	return frames, shown
end

local frames, shown = open(true)
-- Even the shortest opening, for a common part, runs for more than a second.
assert(frames > 60, `The crate only opened for {frames} frames, so this shows nothing`)
assert(shown == 0, `The thumbstick and the jump button lie over the crate for {shown} of {frames} frames`)
assert(gui.TouchControlsEnabled, "After the crate the player can't walk any more")

frames, shown = open(true, function(frame)
	isSkipped = frame >= 30
end)
assert(frames <= 30 and shown == 0, `Skipped after {frames} frames, with the controls in {shown} of them`)
assert(gui.TouchControlsEnabled, "After a skipped crate the player can't walk any more")

-- Roblox's camera goes on from the angle that it finds, so each crate left the player looking another way.
local looked = CFrame.lookAt(Vector3.new(3, 9, 100), Vector3.new(20, 0, 40))
camera.CFrame = looked
open(true)
assert(camera.CFrame == looked, "After a crate the player looks another way than before")

open(false)
assert(not gui.TouchControlsEnabled, "The crate brought back controls that something else had turned off")

-- What the player sees, on a tall and on a short screen, for the smallest and the biggest crate: the part stays in the
-- picture from the moment it comes out, and once the camera is there, nothing of the open crate is left at the lower edge.
-- In a recording half of it showed there, behind the plate.
-- On an upright phone a gun was cut off at the left edge.
for _, shape in { roblox.Vector2.new(667, 667), roblox.Vector2.new(667, 375), roblox.Vector2.new(402, 874) } do
	local high = shape.Y
	screen = shape
	camera.ViewportSize = screen
	for id, size in { Contraband = Vector3.new(14.9, 8.7, 9.4), Kingpin = Vector3.new(12, 11.3, 10.6) } do
		crateSize = size
		-- The highest thing left of an open crate is its hinge, at the back: on the pad, 5.3 and 6.3 studs up in the scripts of
		-- the models, and up to 0.7 thick.
		local top = 1.7 + if id == "Contraband" then 5.3 else 6.3
		for best, grade in
			{ JunkCannon = Parts.list.JunkCannon.grade, ForbiddenRailgun = Parts.list.ForbiddenRailgun.grade }
		do
			local times = Celebration.time(grade)
			local from
			-- How far down the screen a place is, from 0 at the top to 1 at the bottom.
			local function down(place: Vector3): number
				local seen = camera.CFrame:PointToObjectSpace(place)
				assert(seen.Z < 0, "it is behind the player")
				return 0.5 + seen.Y / seen.Z / math.tan(math.rad(35)) / 2
			end
			during = function()
				from = from or clock
				local now = Celebration.clock(times, Celebration.strength(grade), clock - from)
				if now >= 0.05 and now < times.burst and shape.X < shape.Y then
					for _, side in { -0.5, 0.5 } do
						local corner = camera.CFrame:PointToObjectSpace(
							(prizeTo * CFrame.new(side * size.X, 0, size.Z / 2 - 5)).Position * Vector3.new(1, 0, 1)
								+ Vector3.yAxis * (1 + size.Y / 2)
						)
						local share = math.abs(corner.X / corner.Z) / math.tan(math.rad(35)) * screen.Y / screen.X
						assert(share < 1, `{id}, {best}: the crate reaches {share} of the way to the edge at {now} s`)
					end
				end
				if now >= times.ends - 0.1 or now < times.burst + 0.05 then
					return
				end
				local part = down(prizeFrom.Position:Lerp(prizeTo.Position, Celebration.rise(now - times.burst)))
				assert(part > 0.12 and part < 0.75, `{id}, {best}: the part is at {part} of the screen after {now} s`)
				-- The explosion is over the plate at the lower edge while its white flash lasts. Three blind critics saw it
				-- behind the plate.
				if now <= times.burst + 0.13 then
					local open = down(prizeFrom.Position)
					assert(open < 0.8, `{id}, {best}, {high} high: the explosion is at {open} of the screen`)
				end
				-- The camera follows the part for less than half a second.
				if now >= times.show and now >= times.burst + 0.5 then
					assert(part > 0.22 and part < 0.45, `{id}, {best}: the part is at {part} and its name below it`)
					-- The deck is at 0 here.
					local hinge = down(
						(prizeTo * CFrame.new(0, 0, -5 - size.Z / 2)).Position * Vector3.new(1, 0, 1)
							+ Vector3.yAxis * top
					)
					assert(hinge > 1, `{id}, {best}, {high} high: the open crate still shows at {hinge} of the screen`)
					-- Its near end is up to 2 studs closer than its middle.
					local seen = camera.CFrame:PointToObjectSpace(prizeTo.Position)
					local half = (-seen.Z - 2) * math.tan(math.rad(35)) * screen.X / screen.Y
					local side = (math.abs(seen.X) + math.min(prizeRoom, 16) / 2) / half
					assert(side < 0.96, `{id}, {best}, {high} high: the part reaches {side} of the way to the edge`)
					assert(math.abs(seen.X) < 0.1, `{id}, {best}: the part is {seen.X} studs off the middle`)
				end
			end
			isSkipped = false
			CrateScene.play(id, best)
			-- Roblox's buttons lay over the start of the heading there.
			local isUpright = shape.X < shape.Y
			assert(
				heading.Position.Y.Offset == (if isUpright then 70 else 12),
				"the heading is behind Roblox's buttons"
			)
		end
	end
end

film = {}
for _, loaded in { true, false } do
	hasLoaded = loaded
	_, shown = open(true)
	assert(shown == 0, `The controls lie over the film for {shown} frames`)
	assert(
		gui.TouchControlsEnabled,
		`After a film that {if loaded then "ran" else "didn't load"} the player can't walk`
	)
end

print("crateTouch: ok")
