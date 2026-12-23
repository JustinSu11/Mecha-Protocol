-- Build mode on a controller, as Justin picked it on 2026-12-22 ("Like Robocraft on Xbox"): the right trigger places,
-- the left one removes, the bumpers turn the part, A and B go up and down, and Y brings out the parts.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Key = roblox.Enum.KeyCode
local PadBuild = luau.load(luau.compile(fs.readFile("src/shared/PadBuild.luau")), {
	debugName = "PadBuild",
	environment = { Enum = roblox.Enum },
})()

local picked = {
	place = Key.ButtonR2,
	remove = Key.ButtonL2,
	turnBack = Key.ButtonL1,
	turn = Key.ButtonR1,
	up = Key.ButtonA,
	down = Key.ButtonB,
	parts = Key.ButtonY,
}
for action, key in picked do
	assert(PadBuild.BUTTONS[action] == key, `{action} isn't on {key.Name}`)
end

-- No button does two things, and the two that Roblox keeps for itself are left alone.
local used = {}
for action, key in PadBuild.BUTTONS do
	assert(not used[key.Name], `{action} shares {key.Name}`)
	assert(key ~= Key.ButtonStart and key ~= Key.ButtonSelect, `{action} is on a button that Roblox uses`)
	used[key.Name] = true
end

-- A resting stick doesn't drift, a full push is full speed, and half a push is slower than half.
local x, y = PadBuild.stick(0.1, -0.05)
assert(x == 0 and y == 0, "a stick at rest moves the camera")
x, y = PadBuild.stick(0, 1)
assert(x == 0 and math.abs(y - 1) < 0.001, "a full push isn't full speed")
x, y = PadBuild.stick(-0.5, 0)
assert(x < 0 and x > -0.5 and y == 0, "a small push is too fast to aim with")

-- The mirror: the middle, half a cell over, off.
local isOn, line = PadBuild.nextMirror(false, 0)
assert(isOn and line == 0, "the mirror doesn't start in the middle")
isOn, line = PadBuild.nextMirror(isOn, line)
assert(isOn and line == 1, "the mirror doesn't move half a cell")
isOn, line = PadBuild.nextMirror(isOn, line)
assert(not isOn and line == 0, "the mirror doesn't turn off again")

-- Every action is built, and the list of keys on the screen names it.
local builder, screen = fs.readFile("src/client/Builder.luau"), fs.readFile("src/client/BuilderUi.luau")
for action in PadBuild.BUTTONS do
	assert(string.find(builder, `PAD.{action}%f[%W]`), `the builder doesn't do "{action}" on a controller`)
	if action ~= "slotBefore" and action ~= "slotAfter" then
		assert(string.find(screen, `PAD.{action}%f[%W]`), `the list of keys leaves out "{action}"`)
	end
end
-- The crosshair is drawn in the middle of the builder's screen, which starts below Roblox's top bar. Aiming at the
-- middle of the whole screen instead put parts 43 pixels above it on a TV.
local aim = assert(string.match(builder, "local function crosshair%(%): Vector2(.-)\n\tend"), "nothing aims")
assert(string.find(aim, "gui.AbsoluteSize / 2", 1, true), "parts don't go where the crosshair points")

print("Build mode on a controller works")
