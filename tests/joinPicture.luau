--!strict
-- The joining screen shows its picture. Until 2026-12-25 it waited for the picture while that was fully see-through, and
-- Roblox doesn't load one that nobody could see, so it never came. Runs the real src/first/Join.client.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local FxImages = require("../src/shared/FxImages")
local UiImages = require("../src/client/UiImages")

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

local FRAME = 1 / 60
-- The player's save and pilot are there after this many seconds.
local READY_AT = 4
-- How long Roblox takes to load a picture that shows, in seconds.
local LOADS_IN = 0.5

local clock, visibleFor = 0, 0
local picture: any = nil
local clearestAt: number? = nil
local destroyed = 0
-- The pictures it loads ahead of the game, and when it asked for them.
local ahead: { [string]: number } = {}

local services: { [string]: any } = {
	ContentProvider = {
		PreloadAsync = function(_, pictures: { any })
			for _, each in pictures do
				ahead[each.Texture] = clock
			end
		end,
	},
	Players = thing({
		LocalPlayer = thing({
			WaitForChild = function()
				return thing({
					FindFirstChild = function() end,
				})
			end,
			GetAttribute = function()
				return if clock >= READY_AT then 0 else nil
			end,
		}),
	}),
	TeleportService = thing({
		GetArrivingTeleportGui = function() end,
	}),
	RunService = {
		PreRender = {
			Wait = function()
				clock += FRAME
				if picture.Image ~= "" and picture.ImageTransparency < 1 then
					visibleFor += FRAME
				end
				picture.IsLoaded = visibleFor >= LOADS_IN
				if picture.ImageTransparency == 0 then
					clearestAt = clearestAt or clock
				end
			end,
		},
	},
}

luau.load(luau.compile(fs.readFile("src/first/Join.client.luau")), {
	debugName = "Join",
	environment = setmetatable({
		game = {
			GetService = function(_, name)
				return services[name] or thing()
			end,
			IsLoaded = function()
				return clock >= 1
			end,
		},
		workspace = { CurrentCamera = { ViewportSize = roblox.Vector2.new(1920, 1080) } },
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name): any
			return if name == "UiImages" then UiImages else (require)(`../src/shared/{name}`)
		end,
		Instance = {
			new = function(kind)
				local made = thing({
					Destroy = function()
						destroyed += 1
					end,
				})
				if kind == "ImageLabel" then
					assert(not picture, "It has one picture")
					made.IsLoaded = false
					picture = made
				end
				return made
			end,
		},
		Enum = thing(),
		Font = thing(),
		Color3 = roblox.Color3,
		UDim = roblox.UDim,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
		NumberSequence = roblox.NumberSequence,
		NumberSequenceKeypoint = roblox.NumberSequenceKeypoint,
		os = {
			clock = function()
				return clock
			end,
			time = os.time,
		},
		task = {
			delay = function() end,
			spawn = function(run: () -> ())
				run()
			end,
		},
	}, { __index = getfenv() }),
})()

assert(picture.Image == UiImages.icon("LoadingJoin"), "It shows another picture")
assert(clearestAt, "The joining screen never shows its picture")
assert(clearestAt < LOADS_IN + 0.5, `The picture was there after {LOADS_IN} seconds and showed after {clearestAt}`)
assert(destroyed == 2 and clock < READY_AT + 1, "The screen stays after the player's pilot is there")

for _, name in { "MarkArrow", "MarkArrowCore", "MarkCircle", "MarkCircleCore", "MarkGround", "MarkGroundCore" } do
	assert(ahead[FxImages[name]] == 0, `{name} doesn't load before the rest of the game`)
end

print("The joining screen shows its picture")
