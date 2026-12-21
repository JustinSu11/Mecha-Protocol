--!strict
-- Steering, from "Wheels and tracks steer like vehicles" in docs/DESIGN.md, after Robocraft's default mouse steering.
local roblox = require("@lune/roblox")
local Steering = require("../src/shared/Steering")

local Vector3 = roblox.Vector3

local function near(a: roblox.Vector3, b: roblox.Vector3): boolean
	return (a - b).Magnitude < 1e-6
end

local north, east = Vector3.new(0, 0, -1), Vector3.new(1, 0, 0)
-- The pilot looks north and holds forward while the car still points east: it drives east and turns round.
assert(near(Steering.drive("car", north, east, north), east), "A car drives the way it points, not where the keys say")
assert(near(Steering.drive("car", -north, east, north), -east), "Holding back reverses")
assert(near(Steering.drive("tank", east, north, north), Vector3.zero), "A tank can't slide sideways")
assert(near(Steering.drive("strafe", east, north, north), east), "Legs and hover pads strafe")
-- A bot without a camera drives as fast as it asks to.
assert(near(Steering.drive("car", north * 0.5, east, nil), east * 0.5), "Without a camera it goes at the asked speed")

-- Turning: wheels need speed, tracks turn best standing still.
assert(Steering.turn("car", 1) == 1 and Steering.turn("car", 0) == 0.25, "A car turns fully only at speed")
assert(Steering.turn("tank", 0) == 1 and Steering.turn("tank", 1) == 0.5, "A tank turns on the spot")
assert(Steering.turn("strafe", 1) == 1, "Legs always turn at their rate")

print("ok: cars drive the way they point, tanks turn on the spot, legs strafe")
