-- On a small phone the weapon pictures are where Roblox's stick appears. In a playtest a finger that slid on one made the
-- mech walk 71 studs. While a finger is on a picture the stick has to be off, and it always has to come back. Runs the
-- real module against stand-ins for Roblox's stick and its frames.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Vector2 = roblox.Vector2
local now = 0
local waiting: { thread } = {}
local at: any = Vector2.new(-1, -1)
local stick: any = {
	Enabled = true,
	IsA = function(_, class)
		return class == "InputAction"
	end,
	GetState = function()
		return at
	end,
}
local found: any = stick
local services: { [string]: any } = {
	RunService = {
		PreRender = {
			Wait = function()
				table.insert(waiting, coroutine.running())
				coroutine.yield()
			end,
		},
	},
	StarterPlayer = {
		FindFirstChild = function(_, name, isDeep)
			return if name == "ThumbstickAction" and isDeep then found else nil
		end,
	},
}
local KeptTouch = luau.load(luau.compile(fs.readFile("src/client/KeptTouch.luau")), {
	debugName = "KeptTouch",
	environment = setmetatable({
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		os = {
			clock = function()
				return now
			end,
		},
		typeof = roblox.typeof or typeof,
		Enum = roblox.Enum,
	}, { __index = getfenv() }),
})()

local Begin, End, Cancel =
	roblox.Enum.UserInputState.Begin, roblox.Enum.UserInputState.End, roblox.Enum.UserInputState.Cancel
local function touch(): any
	local finger = { UserInputState = Begin }
	coroutine.wrap(KeptTouch.hold)(finger)
	return finger
end
local function pass(seconds: number)
	for _ = 1, math.round(seconds * 60) do
		now += 1 / 60
		local woken = waiting
		waiting = {}
		for _, thread in woken do
			coroutine.resume(thread)
		end
	end
end

for _, over in { End, Cancel } do
	local finger = touch()
	assert(not stick.Enabled, "The stick is on while a finger is on a picture")
	pass(0.5)
	assert(not stick.Enabled, "The stick came back under the finger")
	finger.UserInputState = over
	pass(0.1)
	assert(stick.Enabled, "The stick stays off after the finger lifted")
end

local one, other = touch(), touch()
one.UserInputState = End
pass(0.1)
assert(not stick.Enabled, "The stick came back under the second finger")
other.UserInputState = End
pass(0.1)
assert(stick.Enabled, "The stick stays off after both fingers lifted")

at = Vector2.new(80, 200)
touch()
assert(stick.Enabled, "A tap on a picture stopped a player who was walking")
at = Vector2.new(-1, -1)

touch()
pass(3)
assert(stick.Enabled, "The stick stays off after a touch whose end got lost")

found = nil
touch()
assert(stick.Enabled, "It needs the stick to be there")
print("ok: a finger on a weapon picture doesn't start the stick")
