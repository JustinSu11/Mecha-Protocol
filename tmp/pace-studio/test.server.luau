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

local LANES =
	{ "MachineGun", "Cannon", "Railgun", "Scattergun", "Launcher", "Mortar", "Missile", "Seeker", "Flak", "FlakUp" }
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
				if enemy.goneAt
					then `destroyed in {round(seconds)} s`
					else `{round(powerLeft(enemy) * 100)}% left after {round(seconds)} s`,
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
		lanes("full", 180, 350)
	end)
	task.wait(8)
	say("RESULT done")
end

local function under(list: { number }, limit: number): number
	local count = 0
	for _, seconds in list do
		count += if seconds < limit then 1 else 0
	end
	return count
end

local function runArena()
	local SECONDS = 420
	local deaths, fell, dealtBefore = 0, 0, 0
	local alive, apart, looks = 0, 0, 0
	local fights: { number } = {}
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
		-- How long a fight takes: from the first part a mech loses until it explodes, and how fast parts come off.
		local firstLoss: number?, losses, before = nil, 0, 1
		mech:GetAttributeChangedSignal("PowerLeft"):Connect(function()
			local left = mech:GetAttribute("PowerLeft")
			if typeof(left) == "number" and left < before then
				firstLoss = firstLoss or os.clock()
				losses += 1
			end
			before = if typeof(left) == "number" then left else before
		end)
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
				local fight = os.clock() - (firstLoss or os.clock())
				table.insert(fights, fight)
				say(
					"life",
					mech.Name,
					`{round(os.clock() - start)} s`,
					`dealt {dealtOf(mech)}`,
					`from its first lost part to the end {round(fight)} s`,
					`parts came off {losses} times`
				)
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
	table.sort(fights)
	say(
		"fight length",
		`middle {round(fights[math.ceil(#fights / 2)] or 0)} s`,
		`shortest {round(fights[1] or 0)} s`,
		`under 5 s: {under(fights, 5)}`,
		`under 10 s: {under(fights, 10)}`,
		`over 60 s: {#fights - under(fights, 60)}`,
		`of {#fights}`
	)
end

if mode == "lanes" then
	task.wait(12)
	runLanes()
elseif mode == "arena" then
	runArena()
end
