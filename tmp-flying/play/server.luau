--!nonstrict
-- Test only, never part of the game. Runs by itself in Play once replay.luau has put it in (attribute FlyTrial on
-- Workspace). The game's own Main scripts are off. It builds its own flat ground far from the map and prints lines that
-- start with FLYTEST:
-- 1. Every build flies the same course. 2. A wall, a ramp, a block, the ceiling and lost rotors. 3. Four flying and four
-- walking bots fight. 4. The client flies one mech of each kind with real keys (client.luau). 5. A row of hovering mechs
-- for pictures, with views.
-- Expected numbers come from docs/DESIGN.md and the request, never from the flight code.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
if not workspace:GetAttribute("FlyTrial") then
	return
end
local Server = script.Parent.Server
local Shared = ReplicatedStorage.Shared
local Trial = ReplicatedStorage:WaitForChild("FlyPlay")
local MechDrive = require(Shared.MechDrive)
local MechLayout = require(Shared.MechLayout)
local Parts = require(Shared.Parts)
local Grades = require(Shared.Grades)
local Builds = require(Trial.builds)(MechLayout, Grades)
local BotBrain = require(Server.BotBrain)
local BotBuilds = require(Server.BotBuilds)
local Bots = require(Server.Bots)
local Collisions = require(Server.Collisions)
local Fights = require(Server.Fights)
local MechAssembly = require(Server.MechAssembly)
local MechHealth = require(Server.MechHealth)
local MoveGuard = require(Server.MoveGuard)
local Scavenging = require(Server.Scavenging)

local V = Vector3.new
local round = math.round

-- What the design says, in studs and seconds.
local RISE_MOST = 60
local LIFT_PER_CARRY = 20
local SINK = 60
local DIVE_MOST = 120
local FLOAT = 8
local CEILING_FADE = 100

local function say(text)
	print("FLYTEST " .. text)
end
local passed, failed = 0, 0
local function check(name, good, measured, expected)
	if good then
		passed += 1
	else
		failed += 1
	end
	say(`{if good then "ok" else "FAIL"} | {name} | measured {measured} | expected {expected}`)
end
local function one(n)
	return string.format("%.1f", n)
end
local function near(a, b, share)
	return math.abs(a - b) <= math.max(math.abs(b) * share, 1)
end

-- The ground of the test. Y of `O` is the top of the plate.
local O = V(30000, 3000, 30000)
local ground = Instance.new("Model")
ground.Name = "FlyGround"
ground.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
local function block(name, size, frame, color)
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.CFrame = frame
	part.Color = color
	part.Material = Enum.Material.Concrete
	part.Parent = ground
	return part
end
-- 6,000 x 6,000, in nine pieces, because a part can't be wider than 2,048.
for x = -1, 1 do
	for z = -1, 1 do
		local color = if (x + z) % 2 == 0 then Color3.fromRGB(150, 150, 140) else Color3.fromRGB(120, 120, 112)
		block("Plate", V(2000, 40, 2000), CFrame.new(O + V(x * 2000, -20, z * 2000)), color)
	end
end
local WALL_Z = O.Z - 2000
block("Wall", V(900, 300, 20), CFrame.new(O.X - 1500, O.Y + 150, WALL_Z - 10), Color3.fromRGB(150, 80, 60))
-- A ramp of 30 degrees that climbs toward -z, 400 long and 300 wide.
local rampFoot = O + V(600, 0, -1700)
local rampTurn = CFrame.Angles(math.rad(30), 0, 0)
block(
	"Ramp",
	V(300, 20, 400),
	CFrame.new(rampFoot + rampTurn.LookVector * 200 - rampTurn.UpVector * 10) * rampTurn,
	Color3.fromRGB(90, 110, 150)
)
local BLOCK_AT = O + V(1500, 0, -1900)
block("Block", V(160, 60, 160), CFrame.new(BLOCK_AT + V(0, 30, 0)), Color3.fromRGB(90, 140, 90))
ground.Parent = workspace

local mechs = workspace:FindFirstChild("Mechs") or Instance.new("Folder")
mechs.Name = "Mechs"
mechs:ClearAllChildren()
mechs.Parent = workspace
workspace:SetAttribute("FlyFloor", O.Y)

-- A place from before rotors has no model for them, so they would be plain blocks with nothing to spin. This stand-in
-- has two blades marked `Fan`, so the game's own spinning code runs.
local models = ReplicatedStorage:FindFirstChild("PartModels")
if not models then
	models = Instance.new("Folder")
	models.Name = "PartModels"
	models.Parent = ReplicatedStorage
end
if models:FindFirstChild("JunkRotor") then
	say("info: the place has its own JunkRotor model")
else
	local skin = Instance.new("Model")
	skin.Name = "JunkRotor"
	local function piece(name, size, at, color)
		local part = Instance.new("Part")
		part.Name, part.Size, part.CFrame, part.Color = name, size, at, color
		part.Anchored = true
		part.Parent = skin
		return part
	end
	local mast = piece("Mast", V(8, 18, 8), CFrame.new(0, -1, 0), Color3.fromRGB(60, 60, 60))
	skin.PrimaryPart = mast
	for index, size in { V(58, 1, 6), V(6, 1, 58) } do
		local blade = piece("Blade" .. index, size, CFrame.new(0, 8 + index, 0), Color3.fromRGB(230, 180, 40))
		blade:SetAttribute("Fan", true)
	end
	for _, part in skin:GetChildren() do
		if part ~= mast then
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1 = mast, part
			weld.Parent = part
			part.Anchored = false
		end
	end
	mast.Anchored = false
	skin.Parent = models
	say("info: the place has no JunkRotor model, so a stand-in with two Fan blades is used")
end
-- Scavenging drops one of these when a bot with Scrap dies.
if not ReplicatedStorage:FindFirstChild("ScrapPile") then
	local pile = Instance.new("Model")
	pile.Name = "ScrapPile"
	local part = Instance.new("Part")
	part.Anchored, part.CanCollide, part.Size = true, false, V(8, 8, 8)
	part.Parent = pile
	pile.PrimaryPart = part
	pile.Parent = ReplicatedStorage
end

-- What the design says a build does, worked out from its parts.
local function design(build, attached)
	local weight, thrust, lifted, carry = 0, 0, 0, 0
	local air, walk = math.huge, math.huge
	for index, placed in build do
		if not attached or attached[index] then
			local part = Parts.list[placed.id]
			weight += part.weight
			thrust += part.thrust or 0
			if part.lifts then
				lifted += part.carry
				air = math.min(air, part.speed)
			elseif part.speed then
				carry += part.carry
				walk = math.min(walk, part.speed)
			end
		end
	end
	local function load(most)
		return math.clamp((most / weight) ^ 2, 0.1, 1)
	end
	local walks = carry > 0
	local groundSpeed = if walks then walk * load(carry) elseif lifted > 0 then air * load(lifted) else 0
	return {
		weight = weight,
		lift = math.min((thrust + LIFT_PER_CARRY * lifted) / weight, RISE_MOST),
		-- A mech that only flies on thrusters keeps its ground speed in the air.
		air = if lifted > 0 then air * load(lifted) else groundSpeed,
		walk = groundSpeed,
		floats = not walks and lifted > 0 and weight <= lifted,
	}
end

-- Every mech of the test is driven here, on the server, the way Bots drives its mechs.
local active = {}
local clock = 0
local function flat(v)
	return V(v.X, 0, v.Z)
end
local function lean(root)
	return math.deg(math.acos(math.clamp(root.CFrame.UpVector.Y, -1, 1)))
end
local function feet(r)
	return r.root.Position.Y - r.mech:GetAttribute("Height") - O.Y
end
RunService.PreSimulation:Connect(function(seconds)
	clock += seconds
	for r in active do
		if not r.mech.Parent or not r.root.Parent then
			active[r] = nil
			continue
		end
		local velocity = r.root.AssemblyLinearVelocity
		local flight = r.flight
		if flight then
			flight.tilt = math.max(flight.tilt, lean(r.root))
			if r.lastVelocity then
				flight.jerk = math.max(flight.jerk, (velocity - r.lastVelocity).Magnitude)
			end
			flight.most = math.max(flight.most, feet(r))
			flight.least = math.min(flight.least, feet(r))
			flight.spin = math.max(flight.spin, math.abs(r.root.AssemblyAngularVelocity.Y))
			flight.flew = flight.flew or MechDrive.isFlying(r.mech)
		end
		r.lastVelocity = velocity
		MechDrive.step(r.mech, r.way, seconds, false, r.facing, false, r.jump, r.sink, r.look)
		local lifting = MechDrive.isFlying(r.mech)
		if lifting ~= r.lifting then
			r.lifting = lifting
			r.mech:SetAttribute("Lifting", lifting or nil)
		end
	end
end)

local function sleep(seconds)
	local ends = clock + seconds
	while clock < ends do
		task.wait()
	end
end
-- Waits until `done` is true, at most `most` seconds. Returns whether it happened.
local function till(done, most)
	local ends = clock + most
	while clock < ends do
		if done() then
			return true
		end
		task.wait()
	end
	return done()
end

local function begin(r, name)
	local at = feet(r)
	r.flight = { name = name, tilt = 0, jerk = 0, most = at, least = at, spin = 0, flew = false }
	return r.flight
end
local function finish(r)
	local f = r.flight
	say(
		`flight | {r.name}: {f.name} | tilt at most {one(f.tilt)} deg | biggest jerk {one(f.jerk)} studs/s in one step | feet from {one(
			f.least
		)} to {one(f.most)}`
	)
	r.flight = nil
	return f
end

local squad = 0
local function spawn(name, at, keep)
	squad += 1
	local build = Builds[name]
	local mech = MechAssembly.create(build, CFrame.new(at))
	mech.Name = "Test" .. name
	mech:SetAttribute("Squad", 100 + squad)
	if keep then
		mech:SetAttribute("Armed", true)
		MechHealth.add(mech, build, function() end)
	end
	mech.Parent = mechs
	local root = mech.PrimaryPart
	root:SetNetworkOwner(nil)
	local r = {
		name = name,
		mech = mech,
		root = root,
		build = build,
		design = design(build),
		way = Vector3.zero,
		facing = V(0, 0, -1),
		jump = false,
		sink = false,
		look = nil,
		lifting = false,
	}
	active[r] = true
	return r
end
local function remove(r)
	active[r] = nil
	MechDrive.forget(r.mech)
	r.mech:Destroy()
end
local function still(r)
	r.way, r.jump, r.sink, r.look = Vector3.zero, false, false, nil
end
-- Puts a mech with its feet `height` over the plate at x, z, at rest, facing -z.
local function place(r, x, z, height)
	still(r)
	MechDrive.forget(r.mech)
	local y = O.Y + height + r.mech:GetAttribute("Height")
	r.mech:PivotTo(CFrame.new(x, y, z))
	r.root.AssemblyLinearVelocity = Vector3.zero
	r.root.AssemblyAngularVelocity = Vector3.zero
	r.lastVelocity = nil
	r.facing = V(0, 0, -1)
end
-- Takes off and climbs until its feet are `height` up, then holds.
local function takeOff(r, height)
	r.jump, r.sink = true, false
	till(function()
		return feet(r) >= height
	end, height / 10 + 5)
	r.jump = false
	sleep(1.5)
end
local function rise(r, seconds)
	local from, at = feet(r), clock
	sleep(seconds)
	return (feet(r) - from) / (clock - at)
end
-- Sinks until it no longer flies. Returns whether it did, and how fast it went down on the way.
local function land(r)
	r.jump, r.sink, r.look, r.way = false, true, nil, Vector3.zero
	local speed
	local from = feet(r)
	if from > 80 then
		sleep(0.4)
		local high, at = feet(r), clock
		till(function()
			return feet(r) < 40 or not MechDrive.isFlying(r.mech)
		end, 20)
		speed = (high - feet(r)) / (clock - at)
	end
	local down = till(function()
		return not MechDrive.isFlying(r.mech)
	end, 30)
	sleep(0.3)
	r.sink = false
	return down, speed
end

-- 1. The course every build that can fly flies.
local function course(r)
	local name, d = r.name, r.design
	local mech = r.mech
	local jumper = mech:GetAttribute("Jump") > 0
	local glides = mech:GetAttribute("Glides") == true
	say(
		`build | {name} | weight {d.weight} | design: lift {one(d.lift)}, air speed {one(d.air)}, ground {one(d.walk)} | mech: Fly {one(
			mech:GetAttribute("Fly")
		)}, AirSpeed {one(mech:GetAttribute("AirSpeed"))}, Speed {one(mech:GetAttribute("Speed"))}, Jump {one(
			mech:GetAttribute("Jump")
		)}, HoverGap {mech:GetAttribute("HoverGap")}, Glides {glides} | size {tostring(mech:GetExtentsSize())}`
	)
	local problems = MechLayout.problems(r.build)
	check(
		`{name}: a player can build it`,
		#problems == 0,
		if #problems > 0 then table.concat(problems, ", ") else "no problems",
		"no problems"
	)

	begin(r, "rest")
	sleep(4)
	local rest = feet(r)
	finish(r)
	if d.floats then
		check(`{name}: floats before take-off`, math.abs(rest - FLOAT) <= 1.5, one(rest) .. " studs", "8 studs")
	else
		check(
			`{name}: stands before take-off`,
			rest >= -0.5 and rest <= 2.5,
			one(rest) .. " studs",
			"on its feet, 0 to 2"
		)
	end

	begin(r, "tap of jump")
	r.jump = true
	sleep(0.1)
	r.jump = false
	sleep(3.5)
	local f = finish(r)
	if jumper then
		check(
			`{name}: a tap only jumps`,
			not f.flew and f.most > rest + 3 and feet(r) < rest + 1.5,
			`rose to {one(f.most)}, ends at {one(feet(r))}, flew {f.flew}`,
			"a jump, no flight, back down"
		)
	else
		check(`{name}: a tap takes off at once (no jump)`, f.flew, `flew {f.flew}, feet {one(feet(r))}`, "it flies")
		land(r)
		sleep(1)
	end

	begin(r, "hold jump")
	r.jump = true
	sleep(3)
	local speed = rise(r, 3)
	finish(r)
	check(`{name}: rises at the listed speed`, near(speed, d.lift, 0.08), one(speed) .. " studs/s", one(d.lift))

	begin(r, "let go and hold for 10 s")
	local released = feet(r)
	r.jump = false
	sleep(1.5)
	local held = feet(r)
	local most = 0
	local ends = clock + 10
	while clock < ends do
		most = math.max(most, math.abs(feet(r) - held))
		task.wait()
	end
	finish(r)
	check(
		`{name}: holds its height`,
		most <= 2 and MechDrive.isFlying(mech),
		`off by {one(most)} studs at most, coasted {one(held - released)} up after the key went up`,
		"within 2 studs for 10 s"
	)

	-- Flies `way` for a while and returns the flat speed and the climb over the last 2 seconds.
	local function go(way, look, seconds)
		r.way, r.look = way, look
		sleep(seconds - 1.5)
		local from, at = r.root.Position, clock
		sleep(1.5)
		local moved = r.root.Position - from
		local took = clock - at
		return flat(moved).Magnitude / took, moved.Y / took
	end
	local ahead = V(0, 0, -1)
	local level = if glides then ahead else nil
	begin(r, "forward at full speed")
	local top = go(ahead, level, 4)
	finish(r)
	check(`{name}: top air speed`, near(top, d.air, 0.08), one(top) .. " studs/s", one(d.air))
	begin(r, "keys up")
	r.way = Vector3.zero
	sleep(2)
	local from = r.root.Position
	sleep(1)
	finish(r)
	local drift = (r.root.Position - from).Magnitude
	check(`{name}: stops and hovers with no direction`, drift < 3, one(drift) .. " studs in 1 s", "under 3")

	local function along(degrees)
		return V(0, math.sin(math.rad(degrees)), -math.cos(math.rad(degrees)))
	end
	if glides then
		for side, way in { sideways = V(1, 0, 0), backward = V(0, 0, 1) } do
			begin(r, side)
			local half = go(way, ahead, 3)
			finish(r)
			check(`{name}: {side} at half speed`, near(half, d.air / 2, 0.08), one(half) .. " studs/s", one(d.air / 2))
			r.way = Vector3.zero
			sleep(1.5)
		end
		-- Climbing is never faster than 60, diving never faster than 120, and it slows down rather than leave the view.
		for _, degrees in { 30, -30, 60 } do
			if degrees < 0 then
				takeOff(r, 320)
			end
			begin(r, `look {degrees} degrees and fly forward`)
			local across, up = go(ahead, along(degrees), if degrees < 0 then 2.5 else 3)
			finish(r)
			local angle = math.deg(math.atan2(up, across))
			local vertical = d.air * math.sin(math.rad(degrees))
			local want = math.clamp(vertical, -DIVE_MOST, RISE_MOST)
			check(
				`{name}: wings follow the look at {degrees} degrees`,
				math.abs(angle - degrees) <= 4 and near(up, want, 0.1),
				`{one(angle)} deg, {one(up)} studs/s up, {one(across)} along`,
				`{degrees} deg, {one(want)} studs/s up`
			)
			r.way = Vector3.zero
			sleep(1.5)
		end
		begin(r, "look up with no direction")
		r.look = along(45)
		local height = feet(r)
		sleep(2)
		finish(r)
		check(
			`{name}: looking up alone does not move it`,
			math.abs(feet(r) - height) <= 2,
			one(feet(r) - height) .. " studs",
			"0"
		)
		r.look = ahead
	else
		begin(r, "forward looking 30 degrees up")
		local height = feet(r)
		go(ahead, along(30), 2.5)
		finish(r)
		check(
			`{name}: keeps level however its pilot looks`,
			math.abs(feet(r) - height) <= 3,
			one(feet(r) - height) .. " studs",
			"0"
		)
		r.way, r.look = Vector3.zero, nil
		sleep(1.5)
	end

	begin(r, "turn around while flying")
	local height, started = feet(r), clock
	local back = V(0, 0, 1)
	r.facing, r.way = back, back
	local turned = till(function()
		return flat(r.root.CFrame.LookVector).Unit:Dot(back) > 0.97
	end, 12)
	local took = clock - started
	sleep(2)
	finish(r)
	check(
		`{name}: turns in the air`,
		turned and math.abs(feet(r) - height) <= 3,
		`half a turn in {one(took)} s, height changed {one(feet(r) - height)}`,
		`turns, turn rate {one(mech:GetAttribute("TurnRate"))} rad/s, keeps its height`
	)
	r.way = Vector3.zero
	sleep(1.5)

	begin(r, "sink and land")
	if feet(r) < 150 then
		takeOff(r, 200)
	end
	local down, falling = land(r)
	local touched = finish(r)
	check(`{name}: sink goes down at 60`, falling ~= nil and near(falling, SINK, 0.08), one(falling or 0), "60 studs/s")
	begin(r, "after landing")
	sleep(2)
	local settled = finish(r)
	check(
		`{name}: lands without bouncing or tipping`,
		down and settled.most - rest <= 2.5 and touched.tilt <= 5 and settled.tilt <= 5 and touched.least >= -2,
		`landed {down}, lowest {one(touched.least)}, up again to {one(settled.most)}, tilt {one(
			math.max(touched.tilt, settled.tilt)
		)} deg`,
		`lands, feet stay above {one(rest - 2)} and under {one(rest + 2.5)}, tilt under 5`
	)
	check(`{name}: rests as before`, math.abs(feet(r) - rest) <= 1.5, one(feet(r)) .. " studs", one(rest) .. " studs")

	if not jumper then
		begin(r, "a second press after landing")
		r.jump = true
		sleep(1.5)
		r.jump = false
		sleep(0.5)
		local again = finish(r)
		check(`{name}: takes off again`, again.flew and feet(r) > rest + 20, one(feet(r)), "it flies")
		land(r)
	end
end

local function heavy(r)
	local d = r.design
	say(`build | tooHeavy | weight {d.weight} | design lift {one(d.lift)}, under 20 so it can't fly`)
	sleep(4)
	local rest = feet(r)
	begin(r, "hold jump for 5 s")
	r.jump = true
	sleep(5)
	local f = finish(r)
	r.jump = false
	sleep(3)
	check(
		"tooHeavy: never leaves the ground but for its legs' jump",
		f.most < 25 and math.abs(feet(r) - rest) <= 1.5,
		`up to {one(f.most)}, ends at {one(feet(r))}, counted as flying for a moment: {f.flew}`,
		"no higher than its legs' jump (under 25)"
	)
	begin(r, "300 studs up with jump held")
	place(r, r.root.Position.X, r.root.Position.Z, 300)
	sleep(0.3)
	r.jump = true
	sleep(1.5)
	local speed = -rise(r, 2)
	finish(r)
	check(
		"tooHeavy: sinks in the air, slower than a fall",
		speed >= 10 and speed <= 100,
		one(speed) .. " studs/s down",
		"10 to 100"
	)
	r.jump = false
	till(function()
		return feet(r) < rest + 3
	end, 30)
	sleep(2)
end

-- 2. Obstacles, the ceiling and lost rotors.
local function ceiling(name, x)
	local r = spawn(name, V(x, O.Y, O.Z + 500))
	sleep(3)
	local top = 300
	r.mech:SetAttribute("Ceiling", O.Y + top)
	begin(r, "hold jump into a ceiling of 300")
	r.jump = true
	sleep(16)
	local f = finish(r)
	check(
		`{name}: stays under the ceiling`,
		f.most <= top + 3 and feet(r) >= top - CEILING_FADE,
		`highest {one(f.most)}, now {one(feet(r))}`,
		"between 200 and 303"
	)
	if r.mech:GetAttribute("Glides") then
		r.jump = false
		r.way = V(0, 0, -1)
		begin(r, "wings climbing into the ceiling")
		r.look = V(0, math.sin(math.rad(45)), -math.cos(math.rad(45)))
		sleep(5)
		local g = finish(r)
		check(`{name}: wings stay under the ceiling`, g.most <= top + 3, one(g.most), "at most 303")
	end
	remove(r)
end

local function wall(name, x)
	local r = spawn(name, V(x, O.Y, WALL_Z + 500))
	sleep(3)
	takeOff(r, 100)
	begin(r, "into the wall at full speed")
	r.way = V(0, 0, -1)
	sleep(11)
	local f = finish(r)
	local at = r.root.Position
	local through = at.Z < WALL_Z
	check(
		`{name}: the wall stops it`,
		not through and f.tilt <= 15 and f.spin <= 1 and f.least > 80,
		`{one(at.Z - WALL_Z)} studs in front of it, tilt {one(f.tilt)}, spin {one(f.spin)} rad/s, feet {one(f.least)} to {one(
			f.most
		)}, still flies {MechDrive.isFlying(r.mech)}`,
		"stays in front, level, no spin, no fall"
	)
	begin(r, "back off the wall")
	r.way = V(0, 0, 1)
	sleep(3)
	finish(r)
	local off = r.root.Position.Z - at.Z
	check(`{name}: comes away from the wall`, off > 80, one(off) .. " studs", "over 80")
	remove(r)
end

-- How far the lowest point of the feet is over what is under the middle of the mech.
local function over(r)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { ground }
	local hit = workspace:Raycast(r.root.Position, V(0, -600, 0), params)
	return if hit then r.root.Position.Y - hit.Position.Y - r.mech:GetAttribute("Height") else math.huge,
		if hit then hit.Instance.Name else "nothing"
end

local function landOn(name, what, spot)
	local r = spawn(name, V(spot.X, O.Y, O.Z - 900))
	sleep(3)
	place(r, spot.X, spot.Z, 320)
	-- A press in the air catches it.
	r.jump = true
	sleep(0.6)
	r.jump = false
	sleep(1.5)
	check(`{name}: a press catches it in the air (over the {what})`, MechDrive.isFlying(r.mech), one(feet(r)), "flies")
	begin(r, "land on the " .. what)
	land(r)
	sleep(1)
	local at = r.root.Position
	sleep(3)
	local f = finish(r)
	local gap, under = over(r)
	local moved = (r.root.Position - at).Magnitude
	local lowest = if what == "block" then 58 else -2
	check(
		`{name}: lands on the {what}`,
		not MechDrive.isFlying(r.mech) and moved <= 5 and f.least >= lowest and f.tilt <= 5,
		`over the {under} by {one(gap)} at its middle, feet {one(feet(r))} over the plate, moved {one(moved)} in 3 s, tilt {one(
			f.tilt
		)} deg`,
		if what == "block"
			then "rests on top (about 60 over the plate), level"
			else "rests on the ramp, level, no sliding"
	)
	remove(r)
end

local function breakRotors(name, x, count, shouldSink)
	local r = spawn(name, V(x, O.Y, O.Z + 200), true)
	sleep(3)
	takeOff(r, 250)
	local rotors = {}
	for index, placed in r.build do
		if Parts.jobs[placed.id] == "Rotor" then
			table.insert(rotors, index)
		end
	end
	local attacker = spawn("smallThruster", V(x + 450, O.Y, O.Z + 200), true)
	local attached = table.create(#r.build, true)
	begin(r, `lose {count} of {#rotors} rotors in the air`)
	local before = feet(r)
	-- The first and the last, so front and back and left and right both lose one.
	for _, index in if count == 2 then { rotors[1], rotors[#rotors] } else { rotors[1] } do
		MechHealth.hitPart(r.mech, index, Parts.list[r.build[index].id].health, attacker.mech, "Ram")
		attached[index] = false
	end
	sleep(1.5)
	if not r.mech.Parent then
		check(`{name}: survives losing {count} rotors`, false, "it blew up", "it stays in one piece")
		remove(attacker)
		return
	end
	local d = design(r.build, attached)
	local speed = -rise(r, 3)
	local f = finish(r)
	say(
		`{name}: {count} rotors gone, design lift {one(d.lift)}, mech Fly {one(r.mech:GetAttribute("Fly"))}, was at {one(
			before
		)}, tilt {one(f.tilt)} after the hit`
	)
	if shouldSink then
		check(
			`{name}: losing half its rotors sinks it`,
			d.lift < 20 and speed >= 5 and speed <= 100,
			`{one(speed)} studs/s down`,
			"sinks at 5 to 100, not a fall"
		)
		till(function()
			return not MechDrive.isFlying(r.mech) or not r.mech.Parent
		end, 40)
		sleep(2)
		if r.mech.Parent then
			check(
				`{name}: comes to rest on the ground`,
				feet(r) < 3 and lean(r.root) < 10,
				`feet {one(feet(r))}, tilt {one(lean(r.root))}`,
				"on the ground, upright"
			)
		end
	else
		check(
			`{name}: one rotor of two still carries it`,
			math.abs(speed) < 1,
			`{one(speed)} studs/s down`,
			`holds (lift {one(d.lift)})`
		)
	end
	remove(r)
	remove(attacker)
end

-- 3. The bots.
local FIGHT = 90
local function fight()
	local bots, hits, dealt = {}, {}, {}
	local record = Fights.record
	Fights.record = function(attacker, mech, damage, ...)
		if damage > 0 then
			hits[attacker.Name] = (hits[attacker.Name] or 0) + 1
			dealt[attacker.Name] = (dealt[attacker.Name] or 0) + damage
		end
		return record(attacker, mech, damage, ...)
	end
	-- One kind on thrusters and one under rotors.
	local flyers = {}
	for _, build in BotBuilds.list do
		for _, placed in build do
			if string.find(placed.id, "Thruster") or string.find(placed.id, "Rotor") then
				table.insert(flyers, build)
				break
			end
		end
	end
	assert(#flyers == 2, "BotBuilds has no two flying bots")
	-- A cliff in the middle of the fight. Flyers have to get over it, and walkers around it.
	local cliff = Instance.new("Part")
	cliff.Name = "Cliff"
	cliff.Anchored = true
	cliff.Size = V(300, 300, 60)
	cliff.Position = O + V(0, 150, -1000)
	cliff.Parent = workspace
	local bumps = 0
	local walkers = { BotBuilds.list[1], BotBuilds.list[2], BotBuilds.list[4], BotBuilds.list[8] }
	local function targets()
		local list = {}
		for _, mech in mechs:GetChildren() do
			if string.sub(mech.Name, 1, 3) == "Fly" or string.sub(mech.Name, 1, 4) == "Walk" then
				table.insert(list, mech)
			end
		end
		return list
	end
	local closed = false
	local deaths = 0
	local function add(name, index, build, walks)
		local angle = index / 8 * 2 * math.pi
		local middle = O + V(0, 0, -1000)
		local at = middle + V(math.cos(angle), 0, math.sin(angle)) * 500
		local mech = MechAssembly.create(BotBuilds.painted(build, BotBuilds.COATS[index]), CFrame.lookAt(at, middle))
		mech.Name = name
		mech:SetAttribute("Squad", 5000 + index)
		mech:SetAttribute("Armed", true)
		mech:SetAttribute("Ceiling", O.Y + 1800)
		MechHealth.add(mech, build, function()
			deaths += 1
			say(`bots: {name} was wrecked`)
			task.wait(3)
			if not closed then
				add(name, index, build, walks)
			end
		end)
		Collisions.add(mech)
		mech.Parent = mechs
		mech.PrimaryPart:SetNetworkOwner(nil)
		Scavenging.add(mech, 200)
		Bots.add(mech, BotBrain.skill(0.7), targets, false, walks)
		bots[name] = bots[name]
			or { flies = not walks, time = 0, air = 0, high = 0, sum = 0, stuck = 0, upside = 0, spin = 0 }
		bots[name].from = nil
	end
	for index = 1, 4 do
		add("Fly" .. index, index * 2 - 1, flyers[(index - 1) % 2 + 1], false)
		add("Walk" .. index, index * 2, walkers[index], true)
	end
	local began = clock
	while clock - began < FIGHT do
		local was = clock
		task.wait(0.25)
		local step = clock - was
		for _, mech in targets() do
			local b, root = bots[mech.Name], mech.PrimaryPart
			if not b or not root then
				continue
			end
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Include
			params.FilterDescendantsInstances = { ground }
			local hit = workspace:Raycast(root.Position, V(0, -4000, 0), params)
			local height = if hit then root.Position.Y - hit.Position.Y - mech:GetAttribute("Height") else 0
			b.time += step
			if height > 10 then
				b.air += step
				b.sum += height * step
			end
			b.high = math.max(b.high, height)
			b.spin = math.max(b.spin, root.AssemblyAngularVelocity.Magnitude)
			if root.CFrame.UpVector.Y < 0 then
				if not b.isOver then
					b.upside += 1
					say(`bots: {mech.Name} is upside down at {tostring(root.Position - O)}`)
				end
				b.isOver = true
			else
				b.isOver = false
			end
			if not b.from then
				b.from, b.since = root.Position, clock
			elseif (root.Position - b.from).Magnitude > 30 or mech:GetAttribute("Repairing") == true then
				-- A bot stands still while it repairs, so that isn't being stuck.
				b.from, b.since = root.Position, clock
			elseif clock - b.since > 10 then
				b.stuck += 1
				say(
					`bots: {mech.Name} STUCK for 10 s at {tostring(root.Position - O)}, feet {one(height)}, tilt {one(
						lean(root)
					)}, flying {MechDrive.isFlying(mech)}`
				)
				b.since = clock
			end
			-- Half a flyer is up to 70 studs, so nearer than this below the top it has flown into the cliff.
			local off = root.Position - cliff.Position
			if height > 10 and math.abs(off.X) < 150 and math.abs(off.Z) < 45 and off.Y < 140 then
				bumps += 1
				say(`bots: {mech.Name} flew into the cliff at {tostring(off)}`)
			end
			if height < -20 then
				say(`bots: {mech.Name} is under the ground by {one(-height)}`)
			end
		end
	end
	closed = true
	Fights.record = record
	local allHits, stuck, upside = 0, 0, 0
	for name, b in bots do
		say(
			`bot | {name} | in the air {round(b.air / math.max(b.time, 1) * 100)}% | mean height when up {one(
				if b.air > 0 then b.sum / b.air else 0
			)} | highest {one(b.high)} | hits {hits[name] or 0}, damage {round(dealt[name] or 0)} | stuck {b.stuck} | upside down {b.upside}`
		)
		stuck += b.stuck
		upside += b.upside
		if b.flies then
			allHits += hits[name] or 0
			check(`bots: {name} flies`, b.air / math.max(b.time, 1) > 0.5, round(b.air) .. " s", "most of 90 s")
			check(
				`bots: {name} flies at its height`,
				b.high >= 90 and b.high <= 500,
				one(b.high),
				"100 to 140 over ground"
			)
		end
	end
	cliff:Destroy()
	check("bots: none flies into the cliff", bumps == 0, bumps .. " times", "0")
	check("bots: flyers land hits", allHits > 0, allHits, "more than 0")
	check("bots: none gets stuck", stuck == 0, stuck .. " times", "0")
	check("bots: none ends upside down", upside == 0, upside .. " times", "0")
	say(`bots: {deaths} wrecked in {FIGHT} s`)
	for _, mech in targets() do
		MechDrive.forget(mech)
		mech:Destroy()
	end
end

-- 4. The pilot's run, and taking a mech by hand. The client asks with this.
local ask = Instance.new("RemoteEvent")
ask.Name = "FlyPilot"
ask.Parent = ReplicatedStorage
local PILOT_AT = O + V(0, 0, 1800)
local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
local function mine()
	return mechs:FindFirstChild(tostring(player.UserId))
end
local function park()
	local character = player.Character or player.CharacterAdded:Wait()
	local body = character:WaitForChild("HumanoidRootPart", 10)
	if body then
		character:PivotTo(CFrame.new(PILOT_AT + V(300, 6, 0)))
		body.Anchored = true
	end
end
local function release()
	local old = mine()
	if old then
		old:Destroy()
	end
end
local function take(name)
	release()
	if not Builds[name] then
		return
	end
	park()
	local build = Builds[name]
	local mech = MechAssembly.create(build, CFrame.new(PILOT_AT))
	mech.Name = tostring(player.UserId)
	mech:SetAttribute("Armed", true)
	MechHealth.add(mech, build, function() end)
	mech.Parent = mechs
	mech.PrimaryPart:SetNetworkOwner(player)
	player.ReplicationFocus = mech.PrimaryPart
	MoveGuard.watch(mech)
	mech:SetAttribute("Piloted", true)
end
local pilotDone = false
do
	local function mechOf(who)
		return if who == player then mine() else nil
	end
	require(Server.Remotes.Fire).start(mechOf)
	require(Server.Remotes.Thrust).start(mechOf)
	require(Server.Remotes.Crouch).start(mechOf)
	ask.OnServerEvent:Connect(function(_, what)
		if what == "done" then
			pilotDone = true
		elseif typeof(what) == "string" then
			take(what)
		else
			release()
		end
	end)
end
workspace:GetAttributeChangedSignal("FlyTake"):Connect(function()
	local name = workspace:GetAttribute("FlyTake")
	if typeof(name) == "string" and Builds[name] then
		take(name)
	else
		release()
	end
end)

-- 5. Pictures. The server says where the camera stands and sends what is around it.
local focus = Instance.new("Part")
focus.Name = "FlyFocus"
focus.Anchored, focus.Transparency = true, 1
focus.CanCollide, focus.CanQuery, focus.CanTouch = false, false, false
focus.Parent = workspace
local gallery = {}
local ORDER = {
	"smallThruster",
	"bigThruster",
	"twoRotor",
	"fourRotor",
	"smallPlane",
	"bigPlane",
	"mixed",
	"lopsided",
	"legsRotors",
	"tooHeavy",
}
local function show()
	for index, name in ORDER do
		local r = spawn(name, V(O.X + (index - 5.5) * 450, O.Y, O.Z + 800))
		gallery[name] = r
		if name ~= "tooHeavy" then
			task.spawn(function()
				sleep(3)
				takeOff(r, 60)
			end)
		end
	end
	-- A row for the 12 grades, behind the others.
	for index, grade in Grades.names do
		local r = spawn("grade" .. grade, V(O.X + (index - 6.5) * 450, O.Y, O.Z + 1500))
		gallery["grade" .. grade] = r
		task.spawn(function()
			sleep(3)
			takeOff(r, 60)
		end)
	end
end
workspace:GetAttributeChangedSignal("FlyView"):Connect(function()
	local view = workspace:GetAttribute("FlyView")
	local name, side, far = string.match(if typeof(view) == "string" then view else "", "^(%S+) (%S+) (%S+)$")
	local r = gallery[name]
	if not r then
		workspace:SetAttribute("ViewFrom", nil)
		if view ~= nil then
			say(
				`views: no view "{view}". Use "<mech> side|front|top|quarter near|far", mechs: {table.concat(
					ORDER,
					", "
				)}`
			)
		end
		return
	end
	local box, size = r.mech:GetBoundingBox()
	local reach = math.max(size.X, size.Y, size.Z) * (if far == "far" then 5 else 1.3)
	local ways = { side = V(1, 0.08, 0), front = V(0, 0.2, -1).Unit, top = V(0.1, 1, -0.3).Unit }
	local way = ways[side] or V(0.7, 0.35, -0.7).Unit
	focus.Position = box.Position
	player.ReplicationFocus = focus
	workspace:SetAttribute("ViewAt", box.Position)
	workspace:SetAttribute("ViewFrom", box.Position + way * reach)
end)

local function try(what, name, ...)
	local ok, problem = xpcall(what, debug.traceback, ...)
	if not ok then
		failed += 1
		say(`FAIL | {name} stopped | {problem}`)
	end
end
-- Runs all of them at the same time and waits for the last.
local function together(jobs)
	local left = #jobs
	for _, job in jobs do
		task.spawn(function()
			try(table.unpack(job))
			left -= 1
		end)
	end
	while left > 0 do
		task.wait(0.5)
	end
end

task.wait(3)
park()
player.ReplicationFocus = focus
focus.Position = O + V(0, 100, 0)
say("starts")

if not workspace:GetAttribute("FlySkip") then
	local runs = {}
	for index, name in ORDER do
		local r = spawn(name, V(O.X + (index - 5.5) * 500, O.Y, O.Z + 2000))
		table.insert(runs, { if name == "tooHeavy" then heavy else course, name, r })
	end
	together(runs)
	for r in table.clone(active) do
		remove(r)
	end
	say("courses done")
	together({
		{ ceiling, "ceiling, thrusters", "smallThruster", O.X - 900 },
		{ ceiling, "ceiling, rotors", "twoRotor", O.X - 300 },
		{ ceiling, "ceiling, wings", "smallPlane", O.X + 300 },
		{ wall, "wall, rotors", "twoRotor", O.X - 1800 },
		{ wall, "wall, wings", "smallPlane", O.X - 1500 },
		{ wall, "wall, thrusters", "smallThruster", O.X - 1200 },
	})
	local onRamp = rampFoot + rampTurn.LookVector * 200
	together({
		{ landOn, "ramp, rotors", "twoRotor", "ramp", onRamp },
		{ landOn, "block, rotors", "twoRotor", "block", BLOCK_AT },
	})
	together({
		{ landOn, "ramp, legs", "legsRotors", "ramp", onRamp },
		{ landOn, "block, thrusters", "smallThruster", "block", BLOCK_AT },
	})
	together({
		{ breakRotors, "half the rotors", "fourRotor", O.X - 700, 2, true },
		{ breakRotors, "one of two rotors", "twoRotor", O.X + 700, 1, false },
	})
	say("obstacles done")
end
try(fight, "bots")
say("bots done")

workspace:SetAttribute("FlyPhase", "pilot")
say("pilot run starts (client)")
local began = clock
while not pilotDone and clock - began < 600 do
	task.wait(1)
end
if not pilotDone then
	check("pilot: the client finishes its run", false, "no answer in 600 s", "done")
end
release()
show()
sleep(14)
workspace:SetAttribute("FlyPhase", "views")
say(`views ready: workspace:SetAttribute("FlyView", "<mech> side|front|top|quarter near|far")`)
say(`server checks: {passed} ok, {failed} FAIL`)
say("RESULT done")
