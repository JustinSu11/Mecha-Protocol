-- The two tabs under Awards are windows of one shape, so the close button stays where it is when a player changes tabs.
-- It moved on an upright iPhone (Studio's device emulator, 2026-12-25). Runs the real AchievementScreen and BordersPage.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

-- A stand-in for anything: every field and method is there.
local function thing(fields: { [string]: any }?): any
	local values: { [string]: any } = fields or {}
	local proxy = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key: string)
		if values[key] == nil then
			values[key] = thing()
		end
		return values[key]
	end
	function meta.__newindex(_, key: string, value: any)
		values[key] = value
	end
	function meta.__call()
		return thing()
	end
	return proxy
end

-- The shape each window was made in.
local shapes: { [string]: string } = {}
local modules: { [string]: any } = {
	Achievements = require("../src/shared/Achievements"),
	UiText = require("../src/shared/UiText"),
	LevelShow = require("../src/shared/LevelShow"),
	Levels = require("../src/shared/Levels"),
	PadPick = require("../src/shared/PadPick"),
	TvScale = {
		size = function()
			return { X = 800, Y = 600 }
		end,
	},
	HangarMenu = {
		create = function(name: string, _, wide: boolean?, shop: boolean?)
			shapes[name] = `wide {wide == true}, full screen {shop == true}`
			return thing({
				isShown = function()
					return false
				end,
				window = thing({ title = thing({ Position = { X = { Offset = 0 } } }) }),
			})
		end,
	},
	ShopUi = thing({
		HEADER_HEIGHT = 44,
		pick = function(big)
			return big
		end,
		text = function(letters)
			return letters
		end,
		textWidth = function()
			return 60
		end,
		tabs = function()
			return {}
		end,
		leastTabs = function()
			return 200
		end,
	}),
}
local shared: any = {}
function shared.WaitForChild(self, name: string)
	return if name == "Shared" then self else name
end
local environment: { [string]: any }
local function run(name: string): any
	return luau.load(luau.compile(fs.readFile(`src/client/{name}.luau`)), { environment = environment })()
end
environment = setmetatable({
	game = {
		GetService = function(_, name: string)
			return if name == "Players" then thing() else shared
		end,
	},
	script = { Parent = shared },
	require = function(name: string): any
		if name == "BordersPage" then
			return run(name)
		end
		return modules[name] or thing()
	end,
	Instance = thing({
		new = function()
			return thing()
		end,
	}),
	UDim2 = thing({ fromScale = function() end, fromOffset = function() end, new = function() end }),
	UDim = thing({ new = function() end }),
	Vector2 = thing({ new = function() end }),
	Enum = thing(),
	task = {
		wait = function()
			coroutine.yield()
		end,
	},
}, { __index = getfenv() }) :: any

local screen = run("AchievementScreen")
assert(coroutine.resume(coroutine.create(screen.start)))
assert(shapes.Achievements and shapes.Borders, "Awards has two windows")
assert(
	shapes.Achievements == shapes.Borders,
	`the close button moves between the tabs: achievements {shapes.Achievements}, borders {shapes.Borders}`
)
print("ok: both tabs of Awards have their close button at the same place")
