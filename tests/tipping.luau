--!strict
-- Tipping over, from "Mechs tip over" in docs/DESIGN.md, after Robocraft's robots that flip and get back up on a timer.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Tipping =
	luau.load(fs.readFile("src/shared/Tipping.luau"), { environment = { Vector3 = Vector3, CFrame = CFrame } })()
local FRAME = 1 / 60

-- Runs it for `seconds` and returns how far it leaned at most, in degrees.
local function run(state, seconds: number, right: boolean): number
	local most = 0
	for _ = 1, math.round(seconds / FRAME) do
		Tipping.step(state, FRAME, right)
		most = math.max(most, math.deg(state.lean.Magnitude))
	end
	return most
end

-- A light hit rocks a steady mech, and it settles upright again within a few seconds.
local light = Tipping.new()
Tipping.push(light, Vector3.xAxis, 0.1, 1)
local most = run(light, 4, false)
assert(most > 2 and most < 45, `A hit that took a tenth of its health leaned it {most} degrees`)
assert(not Tipping.isDown(light) and math.deg(light.lean.Magnitude) < 1, "It stands upright again")

-- A hit that takes a big share of its health knocks it over.
local heavy = Tipping.new()
Tipping.push(heavy, Vector3.xAxis, 0.5, 1)
run(heavy, 2, false)
assert(Tipping.isDown(heavy), "A hit that took half its health knocks it over")
assert(math.abs(math.deg(heavy.lean.Magnitude) - 90) < 0.1, "It ends up on its side")
assert(heavy.lean.Unit:Dot(Vector3.xAxis) > 0.999, "It falls the way it was pushed")

-- The same hit knocks a top-heavy mech over and only rocks a steady one.
local steady, topHeavy = Tipping.new(), Tipping.new()
Tipping.push(steady, Vector3.zAxis, 0.2, 1)
Tipping.push(topHeavy, Vector3.zAxis, 0.2, 0.6)
run(steady, 3, false)
run(topHeavy, 3, false)
assert(not Tipping.isDown(steady) and Tipping.isDown(topHeavy), "A top-heavy mech tips more easily")

-- Hits from opposite sides cancel out.
local both = Tipping.new()
Tipping.push(both, Vector3.xAxis, 0.3, 1)
Tipping.push(both, -Vector3.xAxis, 0.3, 1)
assert(run(both, 2, false) < 1, "Pushes from both sides cancel")

-- Lying there, it can't get up for 3 seconds, and nothing pushes it further.
local fallen = Tipping.new()
Tipping.push(fallen, Vector3.xAxis, 1, 1)
run(fallen, 1, true)
assert(Tipping.isDown(fallen) and not Tipping.canRight(fallen), "It can't get up at once")
Tipping.push(fallen, -Vector3.xAxis, 1, 1)
assert(fallen.speed == Vector3.zero, "A mech that lies there isn't pushed")
run(fallen, 2.5, false)
assert(Tipping.canRight(fallen), "It can get up 3 seconds after landing on its side")
run(fallen, 5, false)
assert(Tipping.isDown(fallen), "It stays down until its pilot asks to get up")
run(fallen, 1.05, true)
assert(not Tipping.isDown(fallen) and fallen.lean == Vector3.zero, "Getting up takes a second")
assert(Tipping.isSettled(fallen), "Up again, it stands still")

-- The lean turns the top of the mech the way it leans.
local up = Tipping.rotation(Vector3.xAxis * math.rad(90)).UpVector
assert((up - Vector3.xAxis).Magnitude < 1e-6, "Leaning 90 degrees toward +X puts its top there")
assert(Tipping.rotation(Vector3.zero) == CFrame.identity, "Upright, it isn't turned")

print("ok: tipping")
