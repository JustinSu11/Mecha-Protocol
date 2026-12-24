-- Roblox says that the screen is one pixel big until it knows better. A PC that builds its screens in that moment would
-- get the phone's for the whole session, so nothing is built before that. And a screen that sets a text's sizes again
-- and again, as the results do five times a second, leaves nothing behind each time.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local function signal(): any
	return {
		Connect = function(self)
			self.count += 1
			return { Disconnect = function() end }
		end,
		count = 0,
	}
end

-- Loads the real code on a device whose screen gets its size after `late` seconds.
local function load(late: number, width: number, height: number): (any, number)
	local camera = {
		ViewportSize = roblox.Vector2.new(1, 1),
		GetPropertyChangedSignal = signal,
	}
	local waited = 0
	local function pass()
		if waited >= late then
			camera.ViewportSize = roblox.Vector2.new(width, height)
		end
	end
	pass()
	local folder: any = {}
	function folder.WaitForChild(_, name: string)
		return if name == "Shared" then folder else name
	end
	folder.GetPropertyChangedSignal = signal
	folder.ViewportDisplaySize = "Medium"
	local module = luau.load(fs.readFile("src/client/TvScale.luau"), {
		environment = setmetatable({
			game = {
				GetService = function()
					return folder
				end,
			},
			workspace = { CurrentCamera = camera, GetPropertyChangedSignal = signal },
			Enum = { DisplaySize = { Large = "Large" } },
			Vector2 = roblox.Vector2,
			UDim2 = roblox.UDim2,
			task = {
				wait = function()
					waited += 1 / 60
					pass()
					return 1 / 60
				end,
			},
			require = function(name: string)
				return (require :: any)(`../src/shared/{name}`)
			end,
		}, { __index = getfenv() }),
	})()
	return module, waited
end

for _, late in { 0, 0.5, 2 } do
	assert(not load(late, 1920, 1080).isPhone(), `a PC that is {late} seconds late gets the phone's screens`)
	assert(load(late, 844, 390).isPhone(), `a phone that is {late} seconds late gets the PC's screens`)
end
-- A device that never says still gets its screens.
local _, waited = load(math.huge, 1920, 1080)
assert(waited < 10, `the screens come after {waited} seconds`)

local TvScale = load(0, 1920, 1080)
local limit = { Destroying = signal() }
for _ = 1, 100 do
	TvScale.limit(limit, 24)
end
assert(limit.Destroying.count == 1, `{limit.Destroying.count} connections for one text`)
assert(limit.MaxTextSize == 36, `24 pixels are {limit.MaxTextSize} in a window 1.5 times the frame`)
print("ok: screens wait for the screen's size and leave nothing behind")
