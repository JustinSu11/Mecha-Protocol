--!strict
-- Melee and cloak test in a local copy. It prints lines that start with MELEE. Workspace.MeleeTest says which part runs:
-- "duels": melee mechs with and without a cloak against others, on floors high over the map.
-- "look": the twelve cloaking parts on a row of mechs, for pictures, and what stays visible of a cloaked mech.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")
local Server = ServerScriptService:WaitForChild("Server") :: any
local Abilities = require(Server.Abilities) :: any
local BotBrain = require(Server.BotBrain) :: any
local Bots = require(Server.Bots) :: any
local Collisions = require(Server.Collisions) :: any
local Fights = require(Server.Fights) :: any
local MechAssembly = require(Server.MechAssembly) :: any
local MechHealth = require(Server.MechHealth) :: any
local Parts = require(game:GetService("ReplicatedStorage").Shared.Parts) :: any
local Saw = require(game:GetService("ReplicatedStorage").Shared.Saw) :: any
local builds = HttpService:JSONDecode((script:WaitForChild("Builds") :: StringValue).Value)

local mechs = workspace:WaitForChild("Mechs")
local FLOOR = 4000
-- How far apart two mechs start, in studs, and how long a fight goes on, in seconds.
local APART, CAP = 1500, 100
local AT_ONCE = 6
-- Half as wide as the floor of a duel, in studs.
local HALF = 3000

local function say(...: any)
	print("MELEE", ...)
end
-- The energy of a mech, 100 while the game hasn't written any, which means all of it.
local function energy(mech: Model): number
	local value = mech:GetAttribute("EnergyLeft")
	return if typeof(value) == "number" then value else 100
end
local function round(value: number): string
	return string.format("%.1f", value)
end
local function number(mech: Model, name: string): number
	local value = mech:GetAttribute(name)
	return if typeof(value) == "number" then value else 0
end

local function block(size: Vector3, at: Vector3, transparency: number): Part
	local part = Instance.new("Part")
	part.Name = "MeleeFloor"
	part.Anchored = true
	part.Size = size
	part.Position = at
	part.Color = Color3.fromRGB(120, 116, 108)
	part.Transparency = transparency
	part.CanQuery = transparency == 0
	part.Parent = workspace
	return part
end

type Fighter = { mech: Model, goneAt: number? }
local function spawnMech(name: string, build: any, ground: CFrame, anchored: boolean): Fighter
	local mech = MechAssembly.create(build, ground)
	mech.Name = name
	mech:SetAttribute("Armed", true)
	local fighter: Fighter = { mech = mech, goneAt = nil }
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
local function weaponsLeft(mech: Model): number
	local count = 0
	for _, item in mech:GetChildren() do
		local part = Parts.list[item.Name]
		count += if part and (part.gun or part.cut) then 1 else 0
	end
	return count
end

-- How far the closest part of `other` is from the middle of `mech`.
local function nearest(mech: Model, other: Model): number
	local root, least = mech.PrimaryPart, math.huge
	for _, item in other:GetChildren() do
		if root and item:IsA("BasePart") and item:GetAttribute("Index") ~= nil then
			local inside, half = item.CFrame:PointToObjectSpace(root.Position), item.Size / 2
			local past = Vector3.new(
				math.max(math.abs(inside.X) - half.X, 0),
				math.max(math.abs(inside.Y) - half.Y, 0),
				math.max(math.abs(inside.Z) - half.Z, 0)
			)
			least = math.min(least, past.Magnitude)
		end
	end
	return least
end

-- Duels won and fought by each melee mech with the best pilot, by the damage of its weapon.
local tally: { [string]: { number } } = {}
local function keyOf(melee: string): string
	return `{melee} with {if melee == "gorilla" then Parts.list.JunkFist.gun.damage else Parts.list.JunkBlade.cut}`
end
type Arm = { name: string, good: boolean?, apart: number?, lag: number? }
local function duel(index: number, melee: string, other: string, round_: number, arm: Arm?)
	-- Far from the arena, or bots walk around the wrecks that stand on the ground under this floor.
	local middle = Vector3.new(20000 + index * (2 * HALF + 400), FLOOR, 0)
	-- 6,000 by 6,000 studs of floor: mechs drive 2.5 times as fast as on the old one of 2,000 by 2,400, and the arena is
	-- 16,000 studs across. The walls let shots through and nobody sees them.
	local stage = {}
	for x = -1, 1 do
		for z = -1, 1 do
			table.insert(stage, block(Vector3.new(2000, 400, 2000), middle + Vector3.new(x * 2000, -200, z * 2000), 0))
		end
		for _, side in { -1, 1 } do
			local along, far = x * 2000, side * (HALF + 45)
			table.insert(stage, block(Vector3.new(90, 600, 2000), middle + Vector3.new(far, 300, along), 1))
			table.insert(stage, block(Vector3.new(2000, 600, 90), middle + Vector3.new(along, 300, far), 1))
		end
	end
	local apart = if arm and arm.apart then arm.apart else APART
	local one = spawnMech(`Melee{index}`, builds[melee], CFrame.new(middle + Vector3.new(0, 1, apart / 2)), false)
	local ground = CFrame.new(middle + Vector3.new(0, 1, -apart / 2)) * CFrame.Angles(0, math.pi, 0)
	local two = spawnMech(`Other{index}`, builds[other], ground, false)
	for _, fighter in { one, two } do
		local skill = table.clone(BotBrain.skill(if arm and arm.good then 1 else 0.5))
		if arm and arm.good then
			skill.holds = math.huge
		end
		skill.lag = if arm and arm.lag then arm.lag else skill.lag
		Bots.add(fighter.mech, skill, function()
			return { one.mech, two.mech }
		end)
	end
	-- A pilot who knows the part cloaks before the enemy can shoot, and again whenever it is ready and nobody is close.
	local start = os.clock()
	local cloaked, cloaks, wasOn, saw = 0, 0, false, {}
	local firstHit: number?, leftAtFirst, energyAtFirst = nil, 1, 100
	local hitting, before, emptiest, charge = 0, 0, 100, nil :: number?
	-- How often it had to come back after more than a second without a hit: it slid past or got pushed off.
	local hitAt, returns = 0, 0
	-- After the first hit: the longest time without one, and for how long it stood still and was far away meanwhile.
	local gap, still, away = 0, 0, 0
	-- When it last said what it does while it hits nothing.
	local saidAt = start
	local tracedAt = 0.0
	local fell: string? = nil
	-- When the enemy lost its first and its last weapon.
	local armed = weaponsLeft(two.mech)
	local firstOff: number?, lastOff: number? = nil, nil
	while not one.goneAt and not two.goneAt and os.clock() - start < CAP do
		local a, b = one.mech.PrimaryPart, two.mech.PrimaryPart
		for _, body in { a, b } do
			local off = body.Position - middle
			if math.max(math.abs(off.X), math.abs(off.Z)) > HALF + 60 or off.Y < -60 then
				fell = `{if body == a then "itself" else "the other"} left the floor at {round(os.clock() - start)} s`
			end
		end
		if fell then
			break
		end
		local isOn = one.mech:GetAttribute("Cloaked") == true
		if string.find(melee, "Cloak") and a and b and not isOn and (a.Position - b.Position).Magnitude > 625 then
			Abilities.use(one.mech)
			isOn = one.mech:GetAttribute("Cloaked") == true
		end
		if isOn and not wasOn then
			cloaks += 1
		elseif wasOn and not isOn and a and b then
			table.insert(saw, `{round((a.Position - b.Position).Magnitude)} studs away`)
		end
		wasOn = isOn
		local seconds = task.wait(0.1)
		if isOn then
			cloaked += seconds
		end
		local dealt = number(one.mech, "Dealt")
		if not two.goneAt then
			local weapons = weaponsLeft(two.mech)
			firstOff = firstOff or if weapons < armed then os.clock() - start else nil
			lastOff = lastOff or if weapons == 0 then os.clock() - start else nil
		end
		emptiest = math.min(emptiest, energy(one.mech))
		if dealt > before then
			if not firstHit then
				firstHit, leftAtFirst, energyAtFirst = os.clock() - start, powerLeft(one), energy(one.mech)
			end
			hitting += seconds
			before = dealt
			if os.clock() - hitAt > 1 and hitAt > 0 then
				returns += 1
			end
			hitAt = os.clock()
		end
		if arm and round_ == 1 and a and b and os.clock() - tracedAt > 0.5 then
			tracedAt = os.clock()
			local from, to = a.Position - middle, b.Position - middle
			local look = a.CFrame.LookVector
			say(
				`trace {arm.name} {melee} {round_} {round(os.clock() - start)}`,
				`me {round(from.X)} {round(from.Z)} turned {math.round(math.deg(math.atan2(-look.X, -look.Z)))} up {round(
					math.deg(math.asin(look.Y))
				)} speed {round(a.AssemblyLinearVelocity.Magnitude)}`,
				`it {round(to.X)} {round(to.Z)} speed {round(b.AssemblyLinearVelocity.Magnitude)}`,
				`dealt {math.round(dealt)} blades {weaponsLeft(one.mech)} ahead {number(one.mech, "Cages")} {number(
					two.mech,
					"Cages"
				)}`
			)
		end
		if firstHit and a and os.clock() - hitAt > 1 then
			gap = math.max(gap, os.clock() - hitAt)
			if b and os.clock() - math.max(hitAt, saidAt) > 6 then
				saidAt = os.clock()
				local path = (b.Position - a.Position) * Vector3.new(1, 0, 1)
				local look = a.CFrame.LookVector * Vector3.new(1, 0, 1)
				say(
					`gap {melee} against {other} run {round_} at {round(os.clock() - start)} s: {round(
						os.clock() - hitAt
					)} s without a hit,`,
					`{round(path.Magnitude)} studs apart, its closest part {round(nearest(one.mech, two.mech))} from the middle,`,
					`{math.round(math.deg(look:Angle(path)))} degrees off, moves {round(
						a.AssemblyLinearVelocity.Magnitude
					)} of {round(number(one.mech, "Speed"))},`,
					`the other {round(b.AssemblyLinearVelocity.Magnitude)} of {round(number(two.mech, "Speed"))},`,
					`weapons {weaponsLeft(one.mech)} and {weaponsLeft(two.mech)},`,
					`repairs {one.mech:GetAttribute("Repairing") == true}, tilted {math.round(
						math.deg(a.CFrame.UpVector:Angle(Vector3.yAxis))
					)} degrees`
				)
			end
			still += if a.AssemblyLinearVelocity.Magnitude < 10 then seconds else 0
			away += if b and (a.Position - b.Position).Magnitude > 625 then seconds else 0
		end
		if firstHit and not charge and os.clock() - start - firstHit > 0.5 then
			charge = dealt
		end
	end
	say(
		if arm then `arm {arm.name}` else "duel",
		melee,
		"against",
		other,
		`run {round_}, punch {Parts.list.JunkFist.gun.damage}:`,
		if fell then "FELL" elseif two.goneAt then "WON" elseif one.goneAt then "lost" else "nobody",
		`after {round(os.clock() - start)} s`,
		`| first hit {if firstHit
			then `{round(firstHit :: number)} s with {round(leftAtFirst * 100)}% of itself and {round(energyAtFirst)} energy left`
			else "never"}`,
		`| {round(charge or 0)} damage in the first half second, {round(before)} in all, hitting for {round(hitting)} s, came back {returns} times, threw {number(
			one.mech,
			"Punches"
		)} punches, ended {if firstHit then round(os.clock() - start - firstHit) else "-"} s after its first hit`,
		`| enemy's first weapon off after {if firstOff then round(firstOff) else "-"} s, its last after {if lastOff
			then round(lastOff)
			else "-"} s`,
		`| longest {round(gap)} s without a hit, stood still {round(still)} s, over 625 studs away {round(away)} s`,
		`| least energy {round(emptiest)}`,
		`| straight ahead {number(one.mech, "Cages")} and {number(two.mech, "Cages")} times`,
		`| cloaked {cloaks} times, {round(cloaked)} s, seen again {table.concat(saw, ", ")}`,
		`| {fell or "nobody left the floor"}`,
		`| left: itself {round(powerLeft(one) * 100)}%, the other {round(powerLeft(two) * 100)}%`
	)
	if arm and arm.good and arm.apart ~= nil and other ~= "guns" then
		local key = if arm.lag then `lag {arm.lag}` else keyOf((string.gsub(melee, "Cloak", "")))
		local now = tally[key] or { 0, 0 }
		tally[key] = { now[1] + (if two.goneAt and not one.goneAt then 1 else 0), now[2] + 1 }
	end
	for _, fighter in { one, two } do
		if fighter.mech.Parent then
			fighter.mech:Destroy()
		end
	end
	for _, part in stage do
		part:Destroy()
	end
end

local function watchFrom(at: Vector3)
	local focus = Instance.new("Part")
	focus.Anchored, focus.Transparency, focus.CanCollide, focus.CanQuery = true, 1, false, false
	focus.Position = at
	focus.Parent = workspace
	for _, player in Players:GetPlayers() do
		player.ReplicationFocus = focus
	end
end

local function runJobs(jobs: { { any } })
	say(
		`{#jobs} duels, {AT_ONCE} at a time, a blade cuts for {Parts.list.JunkBlade.cut}, a blade reaches {Saw.REACH}, a punch deals {Parts.list.JunkFist.gun.damage}, a wheel drives {Parts.list.JunkWheel.speed}, the best bot steers {BotBrain.HARDEST.lag} s late`
	)
	local nextJob, busy = 1, 0
	for lane = 1, AT_ONCE do
		busy += 1
		task.spawn(function()
			while jobs[nextJob] do
				local job = jobs[nextJob]
				nextJob += 1
				duel(lane, job[1], job[2], job[3], job[4])
				task.wait(2)
			end
			busy -= 1
		end)
	end
	while busy > 0 do
		task.wait(0.5)
	end
end

-- Buzzsaw against mechs with guns and as much Power, with a pilot who steers 0.16, 0.22 or 0.28 seconds late. "good" are the
-- best bots, and the melee mech never lets go. "medium" are bots of medium skill, with their own lag. "match" is the car that
-- bots drive in matches, against mechs as new players and the other bots have them, all of medium skill.
local LAGS = { 0.16, 0.22, 0.28 }
local function against(lag: number, run: number, jobs: { { any } })
	for _, other in { "gunCarBig", "gunWalkerBig" } do
		for _, apart in { 3000, 1500, 700, 350, 0 } do
			local name = `good-{lag}-{if apart == 0 then "cloaked" else apart}`
			local arm = { name = name, good = true, apart = if apart == 0 then 1500 else apart, lag = lag }
			table.insert(jobs, { if apart == 0 then "buzzsawCloak" else "buzzsaw", other, run, arm })
		end
	end
end
local function runEqual()
	watchFrom(Vector3.new(26400, FLOOR + 60, 0))
	local start = os.clock()
	local jobs: { { any } } = {}
	for run = 1, 2 do
		for _, lag in LAGS do
			against(lag, run, jobs)
		end
		for _, apart in { 1500, 700 } do
			for _, other in { "starter", "guns", "botOne", "botTwo" } do
				table.insert(
					jobs,
					{ "matchBuzzsaw", other, run, { name = `match-{apart}`, good = false, apart = apart } }
				)
			end
		end
		for _, other in { "gunCarBig", "gunWalkerBig" } do
			for _, apart in { 1500, 700, 350, 0 } do
				local name = `medium-{if apart == 0 then "cloaked" else apart}`
				local arm = { name = name, good = false, apart = if apart == 0 then 1500 else apart }
				table.insert(jobs, { if apart == 0 then "buzzsawCloak" else "buzzsaw", other, run, arm })
			end
		end
	end
	runJobs(jobs)
	for key, now in tally do
		say(`tally {key}: {now[1]} of {now[2]}`)
	end
	say(`RESULT first round done after {round(os.clock() - start)} s`)
	-- With time left, twenty more with the lag that came closest to half.
	if os.clock() - start < 570 then
		local best, off = LAGS[2], math.huge
		for _, lag in LAGS do
			local now = tally[`lag {lag}`] or { 0, 1 }
			local far = math.abs(now[1] / now[2] - 0.5)
			if far < off then
				best, off = lag, far
			end
		end
		local again: { { any } } = {}
		for run = 3, 4 do
			against(best, run, again)
		end
		runJobs(again)
		for key, now in tally do
			say(`tally {key}: {now[1]} of {now[2]}`)
		end
	end
	say("RESULT equal done")
end

local function runDuels()
	watchFrom(Vector3.new(20900, FLOOR + 60, 0))
	for _, round_ in { { punch = 80, all = true } } do
		Parts.list.JunkFist.gun.damage = round_.punch
		local jobs: { { any } } = {}
		for run = 1, 3 do
			for _, other in { "guns", "lopsided", "full", "starter" } do
				for _, melee in { "buzzsaw", "buzzsawCloak", "gorilla", "gorillaCloak" } do
					local isIn = round_.all or string.find(melee, "gorilla") ~= nil
					if isIn then
						table.insert(jobs, { melee, other, run })
					end
				end
			end
		end
		say(`{#jobs} duels, {AT_ONCE} at a time, start {APART} studs apart, punch {round_.punch}`)
		local nextJob, busy = 1, 0
		for lane = 1, AT_ONCE do
			busy += 1
			task.spawn(function()
				while jobs[nextJob] do
					local job = jobs[nextJob]
					nextJob += 1
					duel(lane, job[1], job[2], job[3])
					task.wait(2)
				end
				busy -= 1
			end)
		end
		while busy > 0 do
			task.wait(0.5)
		end
	end
	say("RESULT done")
end

local GRADES = {
	"Junk",
	"Salvage",
	"Street",
	"Riot",
	"Military",
	"Siege",
	"Warlord",
	"Colossus",
	"Cataclysm",
	"Extinction",
	"God",
	"Forbidden",
	-- A mech of 361 parts, and one with all its weight on the left.
	"Huge",
	"Lopsided",
	"Gorilla",
	-- Two parts of the game that have flat rings too.
	"Railgun",
	"Seeker",
}
local function runLook()
	block(Vector3.new(3400, 20, 1200), Vector3.new(1300, FLOOR - 10, 0), 0)
	watchFrom(Vector3.new(720, FLOOR + 60, 100))
	local row: { Model } = {}
	for index, grade in GRADES do
		-- They face +z, where the camera stands.
		local x = if index <= 12 then (index - 1) * 130 else 1430 + (index - 12) * 190
		local ground = CFrame.new(x, FLOOR + 1, 0) * CFrame.Angles(0, math.pi, 0)
		local fighter = spawnMech(`Look{grade}`, builds["look" .. grade] or builds[string.lower(grade)], ground, true)
		fighter.mech:SetAttribute("Squad", 1)
		table.insert(row, fighter.mech)
	end
	say("RESULT row stands")
	-- MeleeCloak = true cloaks them all for as long as their energy lasts.
	workspace:GetAttributeChangedSignal("MeleeCloak"):Connect(function()
		for _, mech in row do
			if (workspace:GetAttribute("MeleeCloak") == true) ~= (mech:GetAttribute("Cloaked") == true) then
				mech:SetAttribute("AbilityReadyAt", nil)
				mech:SetAttribute("EnergyLeft", 100)
				Abilities.use(mech)
			end
		end
		say("cloaked:", workspace:GetAttribute("MeleeCloak"))
	end)
end

local mode = workspace:GetAttribute("MeleeTest")
task.wait(12)
if workspace:GetAttribute("MeleeEqual") then
	runEqual()
elseif mode == "duels" then
	runDuels()
elseif mode == "look" then
	runLook()
end
