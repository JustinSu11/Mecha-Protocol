--!strict
-- Tipping over, from "Mechs tip over" in docs/DESIGN.md, after Robocraft's robots that flip and get back up on a timer.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Tipping = luau.load(fs.readFile("src/shared/Tipping.luau"), {
	environment = {
		Vector3 = Vector3,
		CFrame = CFrame,
		require = function()
			return require("../src/shared/Pace")
		end,
	},
})()
local Parts = require("../src/shared/Parts")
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
Tipping.push(light, Vector3.xAxis, 0.1, 1, false)
local most = run(light, 4, false)
assert(most > 2 and most < 45, `A hit that took a tenth of its health leaned it {most} degrees`)
assert(not Tipping.isDown(light) and math.deg(light.lean.Magnitude) < 1, "It stands upright again")

-- A hit that takes a big share of its health knocks it over.
local heavy = Tipping.new()
Tipping.push(heavy, Vector3.xAxis, 0.5, 1, false)
run(heavy, 2, false)
assert(Tipping.isDown(heavy), "A hit that took half its health knocks it over")
assert(math.abs(math.deg(heavy.lean.Magnitude) - 90) < 0.1, "It ends up on its side")
assert(heavy.lean.Unit:Dot(Vector3.xAxis) > 0.999, "It falls the way it was pushed")

-- The same hit knocks a tall, narrow mech over and only rocks a wide one.
local steady, topHeavy = Tipping.new(), Tipping.new()
Tipping.push(steady, Vector3.zAxis, 0.2, 1, false)
Tipping.push(topHeavy, Vector3.zAxis, 0.2, 0.3, false)
run(steady, 3, false)
run(topHeavy, 3, false)
assert(not Tipping.isDown(steady) and Tipping.isDown(topHeavy), "A tall, narrow mech tips more easily")

-- Hits from opposite sides cancel out.
local both = Tipping.new()
Tipping.push(both, Vector3.xAxis, 0.3, 1, false)
Tipping.push(both, -Vector3.xAxis, 0.3, 1, false)
assert(run(both, 2, false) < 1, "Pushes from both sides cancel")

-- Lying there, it can't get up for 3 seconds, and nothing pushes it further.
local fallen = Tipping.new()
Tipping.push(fallen, Vector3.xAxis, 1, 1, false)
run(fallen, 1, true)
assert(Tipping.isDown(fallen) and not Tipping.canRight(fallen), "It can't get up at once")
Tipping.push(fallen, -Vector3.xAxis, 1, 1, false)
assert(fallen.speed == Vector3.zero, "A mech that lies there isn't pushed")
run(fallen, 2.8, false)
assert(Tipping.canRight(fallen), "It can get up 3 seconds after landing on its side")
run(fallen, 5, false)
assert(Tipping.isDown(fallen), "It stays down until its pilot asks to get up")
run(fallen, 1.05, true)
assert(not Tipping.isDown(fallen) and fallen.lean == Vector3.zero, "Getting up takes a second")
run(fallen, 11, false)
assert(Tipping.isSettled(fallen), "Up again, it stands still")

-- The lean turns the top of the mech the way it leans.
local up = Tipping.rotation(Vector3.xAxis * math.rad(90)).UpVector
assert((up - Vector3.xAxis).Magnitude < 1e-6, "Leaning 90 degrees toward +X puts its top there")
assert(Tipping.rotation(Vector3.zero) == CFrame.identity, "Upright, it isn't turned")

-- Turning: a steady car in its hardest turn at full speed, 275 studs a second at 2 radians a second, leans about 25
-- degrees and stays up. The most top-heavy one rolls over.
local GRAVITY = 196.2
local function turn(balance: number): (number, boolean)
	local state = Tipping.new()
	local most = 0
	for _ = 1, 4 * 60 do
		Tipping.sway(state, Vector3.new(-550, 0, 0), FRAME, GRAVITY, balance)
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
Tipping.sway(away, Vector3.new(-550, 0, 0), FRAME, GRAVITY, 1)
assert(away.speed.X > 0, "It leans away from the middle of the turn")

-- Justin decided on 2026-12-22 that the heaviest hits, or several landing together, can knock a mech over. One railgun
-- shot doesn't topple a usual walker, two close together do, and so do three cannon shots. A tall one falls from a single
-- strong shot. A car stays up through all of it. It comes out the same however many frames a second the game runs at.
local Shove = require("../src/shared/Shove")
local BotBuilds = require("../src/server/BotBuilds")
local WALKER, TALL, CAR = 0.31, 0.2, 2
-- The health of a usual walker, the first of the bots.
local WHOLE = 0
for _, placed in BotBuilds.list[1] do
	WHOLE += Parts.list[placed.id].health
end
local function volley(stance: number, id: string, shots: number, apart: number, rate: number)
	local hit = Tipping.new()
	local shove = Shove.of(id)
	for shot = 1, shots do
		Tipping.push(hit, Vector3.xAxis, Shove.share(shove, WHOLE), stance, shove.light)
		for _ = 1, math.round((if shot == shots then 2 else apart) * rate) do
			Tipping.step(hit, 1 / rate, false)
		end
	end
	return Tipping.isDown(hit)
end
for _, rate in { 20, 30, 60, 120 } do
	local at = `at {rate} steps a second`
	assert(not volley(WALKER, "JunkRailgun", 1, 0, rate), `One railgun shot leaves a walker standing {at}`)
	assert(volley(WALKER, "JunkRailgun", 2, 0.5, rate), `Two close together topple it {at}`)
	assert(not volley(WALKER, "JunkRailgun", 2, 4, rate), `Two far apart don't {at}`)
	assert(not volley(WALKER, "JunkCannon", 2, 0.2, rate), `Two cannon shots don't {at}`)
	assert(volley(WALKER, "JunkCannon", 3, 0.15, rate), `Three cannon shots close together do {at}`)
	assert(volley(TALL, "GodRailgun", 1, 0, rate), `One strong shot topples a tall mech {at}`)
	assert(not volley(CAR, "GodRailgun", 4, 0.2, rate), `A car stays up {at}`)
	-- Eight machine guns for ten seconds, against the least steady mech there is.
	local sprayed, bullet = Tipping.new(), Shove.of("GodMachineGun")
	for _ = 1, 66 do
		for _ = 1, 8 do
			Tipping.push(sprayed, Vector3.xAxis, Shove.share(bullet, WHOLE), TALL, bullet.light)
		end
		for _ = 1, math.round(0.15 * rate) do
			Tipping.step(sprayed, 1 / rate, false)
		end
	end
	assert(not Tipping.isDown(sprayed), `Machine guns topple nothing {at}`)
end

-- No single shot of any gun, of any grade, topples a usual walker.
for id, part in Parts.list do
	if part.gun and not part.gun.mend then
		local one = Tipping.new()
		local shove = Shove.of(id)
		Tipping.push(one, Vector3.xAxis, Shove.share(shove, WHOLE) * (part.gun.pellets or 1), WALKER, shove.light)
		run(one, 2, false)
		assert(not Tipping.isDown(one), `One shot of {id} toppled a walker`)
	end
end

-- A mech that got up can't be knocked over again for 10 seconds, however hard it is hit. After that it can.
local up10 = Tipping.new()
Tipping.push(up10, Vector3.xAxis, 1, WALKER, false)
run(up10, 6, true)
assert(not Tipping.isDown(up10), "It got up")
for _ = 1, 8 do
	Tipping.push(up10, Vector3.xAxis, 0.5, WALKER, false)
	run(up10, 1, false)
	assert(not Tipping.isDown(up10), "It catches itself right after getting up")
end
run(up10, 3, false)
Tipping.push(up10, Vector3.xAxis, 0.5, WALKER, false)
run(up10, 1, false)
assert(Tipping.isDown(up10), "Later it can be knocked over again")

print("ok: tipping")
