-- What a cheater sends to the Spot remote never reaches the spotting code, unless it is a real place and direction.
local roblox = require("@lune/roblox")
local StandIns = require("./lib/standIns")

local Vector3 = roblox.Vector3
local uses: { { any } } = {}
local world = StandIns.server({
	["server/Spotters"] = {
		start = function() end,
		use = function(...)
			table.insert(uses, { ... })
		end,
	},
})
local mech = {}
world.load("server/Remotes/Spot").start(function()
	return mech
end)
local player = world.join(1)

local function press(from: any, look: any): number
	local before = #uses
	for _, handler in world.made.Spot.OnServerEvent.handlers do
		handler(player, from, look)
	end
	return #uses - before
end

local HERE, AHEAD = Vector3.new(1, 2, 3), Vector3.new(0, 0, -1)
local nan, inf = 0 / 0, math.huge
for _, bad in { Vector3.new(nan, nan, nan), Vector3.new(inf, 0, 0), Vector3.new(1e6, 0, 0), "x", 5, true, {} } do
	world.now += 1
	assert(press(bad, AHEAD) == 0, `The place {bad} got through`)
	world.now += 1
	assert(press(HERE, bad) == 0, `The direction {bad} got through`)
end
world.now += 1
assert(press(nil, nil) == 0 and #uses == 0, "Nothing at all got through")

world.now += 1
assert(press(HERE, AHEAD) == 1, "A real press didn't get through")
assert(uses[1][1] == mech and uses[1][2] == HERE and uses[1][3] == AHEAD, "It says something else than was pressed")
assert(press(HERE, AHEAD) == 0, "Two presses at once both got through")
print("ok: the Spot remote")
