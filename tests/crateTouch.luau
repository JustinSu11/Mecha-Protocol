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
local gui: any = thing({ TouchControlsEnabled = true, ReducedMotionEnabled = false })
local isSkipped = false
-- What plays instead of the crate, and whether it loaded.
local film: any, hasLoaded = nil, false

local crate: any = thing({
	GetDescendants = function()
		return {}
	end,
	GetExtentsSize = function()
		return Vector3.new(16, 11, 12)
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
		build = function()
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
		plate = function() end,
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
			return { X = 375, Y = 667 }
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
			CurrentCamera = { ViewportSize = roblox.Vector2.new(375, 667), FieldOfView = 70 },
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
-- The last picture stays for one more frame, until the camera is back with the player.
assert(frames <= 31 and shown == 0, `Skipped after {frames} frames, with the controls in {shown} of them`)
assert(gui.TouchControlsEnabled, "After a skipped crate the player can't walk any more")

open(false)
assert(not gui.TouchControlsEnabled, "The crate brought back controls that something else had turned off")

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
