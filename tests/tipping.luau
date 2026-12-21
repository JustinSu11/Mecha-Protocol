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

-- Turning: a steady car in its hardest turn at full speed, 110 studs a second at 2 radians a second, leans about 25
-- degrees and stays up. The most top-heavy one rolls over.
local GRAVITY = 196.2
local function turn(balance: number): (number, boolean)
	local state = Tipping.new()
	local most = 0
	for _ = 1, 4 * 60 do
		Tipping.sway(state, Vector3.new(-220, 0, 0), FRAME, GRAVITY, balance)
		Tipping.step(state, FRAME, false)
		most = math.max(most, math.deg(state.lean.Magnitude))
	end
	return most, Tipping.isDown(state)
end
local steadyLean, steadyDown = turn(1)
assert(not steadyDown and steadyLean > 20 and steadyLean < 35, `A steady car leaned {steadyLean} degrees`)
local _, shakyDown = turn(0.6)
assert(shakyDown, "A top-heavy car rolls over in a hard turn")
local away = Tipping.new()
Tipping.sway(away, Vector3.new(-220, 0, 0), FRAME, GRAVITY, 1)
assert(away.speed.X > 0, "It leans away from the middle of the turn")

-- Half its health in one hit knocks a steady mech over and 40% doesn't, however many frames a second the game runs at.
for _, rate in { 20, 30, 60, 120 } do
	for share, falls in { [0.4] = false, [0.5] = true } do
		local hit = Tipping.new()
		Tipping.push(hit, Vector3.xAxis, share, 1)
		for _ = 1, 2 * rate do
			Tipping.step(hit, 1 / rate, false)
		end
		assert(
			Tipping.isDown(hit) == falls,
			`At {rate} steps a second, a hit of {share} should {if falls then "" else "not "}tip it`
		)
	end
end

print("ok: tipping")
