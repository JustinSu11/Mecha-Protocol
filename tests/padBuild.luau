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
-- On a computer the mouse steers the camera, and nothing said which key frees it to click EXIT (Studio, 2026-12-25).
assert(string.find(screen, 'keys = "Q", words = "Parts, save, exit"', 1, true), "no key on the list leads to EXIT")
-- The crosshair is drawn in the middle of the builder's screen, which starts below Roblox's top bar. Aiming at the
-- middle of the whole screen instead put parts 43 pixels above it on a TV.
local aim = assert(string.match(builder, "local function crosshair%(%): Vector2(.-)\n\tend"), "nothing aims")
assert(string.find(aim, "gui.AbsoluteSize / 2", 1, true), "parts don't go where the crosshair points")

-- Phones and upright tablets have smaller pieces, and a controller has to work on them too. With no list out it builds
-- through the crosshair, and with one out it chooses in it, SAVE and EXIT included. The real screen runs on stand-ins.
local BuilderLayout = require("../src/shared/BuilderLayout")

local function thing(fields: any?): any
	local values: any = fields or {}
	local proxy: any = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key)
		if type(key) == "string" and string.sub(key, 1, 9) == "FindFirst" then
			return function() end
		end
		if values[key] == nil then
			values[key] = thing()
		end
		return values[key]
	end
	function meta.__newindex(_, key, value)
		values[key] = value
	end
	function meta.__call()
		return thing()
	end
	meta.__add, meta.__sub, meta.__mul, meta.__div = meta.__call, meta.__call, meta.__call, meta.__call
	meta.__unm, meta.__idiv = meta.__call, meta.__call
	function meta.__lt()
		return false
	end
	meta.__le = meta.__lt
	function meta.__len()
		return 0
	end
	function meta.__iter()
		return next, {}
	end
	return proxy
end

local isOpen: (() -> boolean)? = nil
local root: any, startsAt: any = nil, nil
local Pad = {
	panel = function(frame, open, _back, first)
		-- The builder's own panel comes after the one for its question.
		root, isOpen, startsAt = frame, open, first
	end,
	tabs = function() end,
}
local shared: { [string]: any } = {}
local function sharedModule(name: string): any
	-- The other shared modules are real too. The screens beside this one are stand-ins.
	shared[name] = shared[name]
		or if name == "PadBuild"
			then PadBuild
			elseif fs.isFile(`src/shared/{name}.luau`) then (require :: any)(`../src/shared/{name}`)
			else thing()
	return shared[name]
end
local BuilderUi = luau.load(luau.compile(fs.readFile("src/client/BuilderUi.luau")), {
	debugName = "BuilderUi",
	environment = setmetatable({
		game = thing({
			GetService = function()
				return thing({
					WaitForChild = function()
						return thing({
							WaitForChild = function(_, name)
								return name
							end,
						})
					end,
				})
			end,
		}),
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name: string): any
			if name == "Pad" then
				return Pad
			end
			return sharedModule(name)
		end,
		Instance = {
			new = function()
				return thing()
			end,
		},
		Enum = thing(),
		UDim = thing(),
		UDim2 = thing(),
		Vector2 = thing({ zero = thing() }),
		Color3 = thing(),
		NumberSequence = thing(),
		task = thing(),
	}, { __index = getfenv() }),
})()
local pickedColor = {}
local made = BuilderUi.new(
	thing(),
	thing({
		paintStart = function()
			return pickedColor
		end,
	})
)
assert(root and isOpen, "a controller has no way into the builder's lists")

-- A phone on its side, an upright phone, an upright tablet, a computer and a TV.
local screens = { { 844, 332 }, { 568, 262 }, { 390, 786 }, { 744, 1075 }, { 1280, 662 }, { 1109, 624 } }
type Open = { drawer: BuilderLayout.Drawer?, isPainting: boolean }
local opens: { Open } = {
	{ isPainting = false },
	{ drawer = "Parts", isPainting = false },
	{ drawer = "Parts", isPainting = true },
	{ drawer = "Stats", isPainting = false },
}
for _, size in screens do
	for _, open in opens do
		local width, height = size[1], size[2]
		local layout = BuilderLayout.of(width, height, open.drawer, open.isPainting, false, true)
		made.arrange(layout)
		local name =
			`{width} x {height} with {open.drawer or "nothing"} out{if open.isPainting then ", painting" else ""}`
		if open.drawer then
			assert(not layout.look and (isOpen :: () -> boolean)(), `a controller can't choose anything on {name}`)
			if open.isPainting then
				-- It started on black in Studio on 2026-12-24, with Bone as the picked color.
				assert(startsAt() == pickedColor, `a controller doesn't start on the picked color on {name}`)
			end
		else
			assert(layout.look and not (isOpen :: () -> boolean)(), `a controller can't build on {name}`)
		end
	end
end
-- Without a controller a phone is built on by tapping, so no crosshair shows.
assert(not BuilderLayout.of(844, 332).look, "a phone shows a crosshair without a controller")

print("Build mode on a controller works")
