--!strict
-- Balance test in a local copy. It prints lines that start with BALANCE. Workspace.BalanceTest says which part runs:
-- "lanes": every gun against standing mechs, then the melee mechs against others, on a floor high over the map.
-- "arena": how long the bots of MechTest live.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local Server = ServerScriptService:WaitForChild("Server") :: any
local MechAssembly = require(Server.MechAssembly) :: any
local MechHealth = require(Server.MechHealth) :: any
local Collisions = require(Server.Collisions) :: any
local Weapons = require(Server.Weapons) :: any
local Fights = require(Server.Fights) :: any
local Bots = require(Server.Bots) :: any
local BotBrain = require(Server.BotBrain) :: any
local Fire = require(Server.Remotes.Fire) :: any
local builds = HttpService:JSONDecode((script:WaitForChild("Builds") :: StringValue).Value)

local mode = workspace:GetAttribute("BalanceTest")
local mechs = workspace:WaitForChild("Mechs")
local FLOOR = 4000
local random = Random.new(11)

local function say(...: any)
	print("BALANCE", ...)
end
local function round(value: number): string
	return string.format("%.1f", value)
end

-- The worst and the usual time between two server steps while `run` runs, in milliseconds.
local function timed(name: string, run: () -> ())
	local worst, sum, count = 0, 0, 0
	local link = RunService.Heartbeat:Connect(function(seconds)
		worst, sum, count = math.max(worst, seconds), sum + seconds, count + 1
	end)
	run()
	link:Disconnect()
	say("frames", name, `usual {round(sum / math.max(count, 1) * 1000)} ms, worst {round(worst * 1000)} ms`)
end

local function floor(at: Vector3)
	local part = Instance.new("Part")
	part.Name = "BalanceFloor"
	part.Anchored = true
	part.Size = Vector3.new(2048, 20, 2048)
	part.Position = at - Vector3.yAxis * 10
	part.Color = Color3.fromRGB(120, 116, 108)
	part.Parent = workspace
	return part
end

type Fighter = { mech: Model, goneAt: number?, leftAtEnd: number }
local function spawnMech(name: string, build: any, ground: CFrame, anchored: boolean): Fighter
	local mech = MechAssembly.create(build, ground)
	mech.Name = name
	mech:SetAttribute("Armed", true)
	local fighter: Fighter = { mech = mech, goneAt = nil, leftAtEnd = 0 }
	MechHealth.add(mech, build, function()
		fighter.goneAt = os.clock()
	end)
	Fights.begin(mech)
	Collisions.add(mech)
	mech.PrimaryPart.Anchored = anchored
	mech.Parent = mechs
	return fighter
end
local function powerLeft(fighter: Fighter): number
	local left = fighter.mech:GetAttribute("PowerLeft")
	return if fighter.goneAt then 0 elseif typeof(left) == "number" then left else 1
end
-- The middle of any part that the mech still has.
local function anyPart(mech: Model): Vector3?
	local blocks: { BasePart } = {}
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			table.insert(blocks, block)
		end
	end
	if #blocks == 0 then
		return nil
	end
	local boxes = MechHealth.boxes(blocks[random:NextInteger(1, #blocks)])
	return if #boxes > 0 then boxes[random:NextInteger(1, #boxes)].frame.Position else nil
end

local LANES = { "MachineGun", "Cannon", "Railgun", "Scattergun", "Launcher", "Mortar", "Missile", "Seeker", "Flak", "FlakUp" }
local function lanes(target: string, cap: number, distance: number)
	local running = 0
	for lane, name in LANES do
		running += 1
		task.spawn(function()
			local x = (lane - 1) * 800
			local job = if name == "FlakUp" then "Flak" else name
			-- A scattergun's pellets all land only from close up.
			local away = if job == "Scattergun" then distance / 2 else distance
			local gunner = spawnMech(`Gunner{name}`, builds[job], CFrame.new(x, FLOOR, away / 2), true)
			local up = if name == "FlakUp" then 100 else 0
			local ground = CFrame.new(x, FLOOR + up, -away / 2) * CFrame.Angles(0, math.pi, 0)
			local enemy = spawnMech(`Target{name}`, builds[target], ground, true)
			local start, shots, aim, aimedAt = os.clock(), 0, nil :: Vector3?, 0
			while not enemy.goneAt and os.clock() - start < cap do
				if os.clock() - aimedAt > 0.3 then
					aim, aimedAt = anyPart(enemy.mech), os.clock()
				end
				if aim then
					local fired = Weapons.fire(gunner.mech, aim, 1)
					shots += #fired
					Fire.show(fired)
				end
				task.wait(0.1)
			end
			local seconds = (enemy.goneAt or os.clock()) - start
			local dealt = gunner.mech:GetAttribute("Dealt")
			say(
				"gun",
				target,
				name,
				if enemy.goneAt then `destroyed in {round(seconds)} s` else `{round(powerLeft(enemy) * 100)}% left after {round(seconds)} s`,
				`{shots} shots`,
				`{if typeof(dealt) == "number" then dealt else 0} dealt`
			)
			Weapons.release(gunner.mech)
			gunner.mech:Destroy()
			if enemy.mech.Parent then
				enemy.mech:Destroy()
			end
			running -= 1
		end)
	end
	while running > 0 do
		task.wait(0.2)
	end
end

local function duel(index: number, melee: string, other: string, stays: boolean, hasWall: boolean): () -> boolean
	local middle = Vector3.new((index - 1) * 2600, FLOOR, 4000)
	floor(middle)
	if hasWall then
		local wall = Instance.new("Part")
		wall.Anchored = true
		wall.Size = Vector3.new(320, 160, 20)
		wall.Position = middle + Vector3.new(0, 80, 0)
		wall.Parent = workspace
	end
	local name = `{melee} against {other}{if hasWall then " behind a wall" else ""}`
	local done = false
	task.spawn(function()
		local one = spawnMech(`Melee{index}`, builds[melee], CFrame.new(middle + Vector3.new(0, 1, 350)), false)
		local ground = CFrame.new(middle + Vector3.new(0, 1, -350)) * CFrame.Angles(0, math.pi, 0)
		local two = spawnMech(`Other{index}`, builds[other], ground, false)
		Bots.add(one.mech, BotBrain.skill(0.5), function()
			return { one.mech, two.mech }
		end)
		Bots.add(two.mech, BotBrain.skill(0.5), function()
			return { one.mech, two.mech }
		end, stays)
		local start = os.clock()
		local firstHit: number?, hitting, down, before, lowest = nil, 0, 0, 0, 1
		while not one.goneAt and not two.goneAt and os.clock() - start < 100 do
			local seconds = task.wait(0.25)
			local dealt = one.mech:GetAttribute("Dealt")
			if typeof(dealt) == "number" and dealt > before then
				firstHit = firstHit or os.clock() - start
				hitting += seconds
				before = dealt
			end
			local root = one.mech.PrimaryPart
			if root and root.CFrame.UpVector.Y < 0.7 then
				down += seconds
			end
			lowest = powerLeft(one)
		end
		say(
			"duel",
			name,
			if two.goneAt then "WON" elseif one.goneAt then "lost" else `nobody, the other has {round(powerLeft(two) * 100)}% left`,
			`after {round(os.clock() - start)} s`,
			`first hit {if firstHit then round(firstHit) else "never"}`,
			`hitting for {round(hitting)} s`,
			`{before} dealt`,
			`leaning far for {round(down)} s`,
			`{round(lowest * 100)}% of its own left`
		)
		for _, fighter in { one, two } do
			if fighter.mech.Parent then
				fighter.mech:Destroy()
			end
		end
		done = true
	end)
	return function()
		return done
	end
end

local function runLanes()
	for index = 0, 3 do
		floor(Vector3.new(index * 2048 + 900, FLOOR, 0))
	end
	-- Clients load what is around here instead of around the pilot.
	local focus = Instance.new("Part")
	focus.Anchored, focus.Transparency, focus.CanCollide = true, 1, false
	focus.Position = Vector3.new(0, FLOOR + 60, 0)
	focus.Parent = workspace
	for _, player in Players:GetPlayers() do
		player.ReplicationFocus = focus
	end
	timed("ten guns at starter mechs", function()
		lanes("starter", 60, 350)
	end)
	task.wait(8)
	timed("ten guns at full mechs of 400 parts", function()
		lanes("full", 200, 350)
	end)
	task.wait(8)
	timed("ten guns at huge mechs", function()
		lanes("huge", 45, 500)
	end)
	task.wait(8)
	timed("ten guns at huge lopsided mechs", function()
		lanes("lopsided", 45, 600)
	end)
	task.wait(8)
	say("duels start")
	focus.Position = Vector3.new(0, FLOOR + 60, 4000)
	timed("melee duels", function()
		local waits: { () -> boolean } = {}
		local index = 0
		for _, melee in { "buzzsaw", "gorilla", "saw" } do
			for _, other in { "starter", "MachineGun", "full", "huge", "lopsided" } do
				index += 1
				table.insert(waits, duel(index, melee, other, other == "huge" or other == "lopsided", false))
			end
			index += 1
			table.insert(waits, duel(index, melee, "starter", true, true))
		end
		for _, done in waits do
			while not done() do
				task.wait(0.2)
			end
		end
	end)
	task.wait(8)
	local loose = 0
	for _, thing in workspace:GetDescendants() do
		if thing:IsA("BasePart") and not thing.Anchored and thing.Position.Y > FLOOR - 50 then
			loose += 1
		end
	end
	say("loose parts left on the floor after 8 s:", loose)
	say("RESULT done")
end

local function runArena()
	local SECONDS = 420
	local deaths, fell, dealtBefore = 0, 0, 0
	local alive, apart, looks = 0, 0, 0
	local counted: { [Model]: boolean } = {}
	local function dealtOf(mech: Model): number
		local dealt = mech:GetAttribute("Dealt")
		return if typeof(dealt) == "number" then dealt else 0
	end
	local over = false
	local function watch(mech: Instance)
		if not mech:IsA("Model") or not string.match(mech.Name, "^Bot") then
			return
		end
		local start, low = os.clock(), false
		Fights.begin(mech)
		counted[mech] = true
		task.spawn(function()
			while mech.Parent do
				local root = mech.PrimaryPart
				low = low or (root ~= nil and root.Position.Y < -100)
				task.wait(0.2)
			end
		end)
		-- An exploding mech and one that fell out of the map both leave the folder.
		mech.AncestryChanged:Connect(function()
			if mech.Parent == mechs or not counted[mech] then
				return
			end
			counted[mech] = nil
			if over then
				return
			end
			dealtBefore += dealtOf(mech)
			if low then
				fell += 1
				say("fell out of the map", mech.Name)
			else
				deaths += 1
				say("life", mech.Name, `{round(os.clock() - start)} s`, `dealt {dealtOf(mech)}`)
			end
		end)
	end
	mechs.ChildAdded:Connect(watch)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
	-- The mechs drop onto the ground first.
	task.wait(10)
	timed("bots in the arena", function()
		for _ = 1, SECONDS do
			task.wait(1)
			local spots: { Vector3 } = {}
			for mech in counted do
				local root = mech.PrimaryPart
				if root and root.Position.Y > -100 then
					table.insert(spots, root.Position)
				end
			end
			alive += #spots
			for index, spot in spots do
				local nearest = math.huge
				for other, at in spots do
					if other ~= index then
						nearest = math.min(nearest, (at - spot).Magnitude)
					end
				end
				if nearest < math.huge then
					apart += nearest
					looks += 1
				end
			end
		end
	end)
	over = true
	for mech in counted do
		dealtBefore += dealtOf(mech)
	end
	say(
		"RESULT done",
		`{deaths} bots destroyed and {fell} fell out of the map in {SECONDS} s`,
		`{round(alive / SECONDS)} alive on average`,
		`one death for every {round(alive / 60 / math.max(deaths, 1))} minutes a bot is alive`,
		`{round(dealtBefore / math.max(alive, 1))} damage a second for each bot`,
		`the nearest enemy is {round(apart / math.max(looks, 1))} studs away on average`
	)
end

if mode == "lanes" then
	task.wait(12)
	runLanes()
elseif mode == "arena" then
	runArena()
end
