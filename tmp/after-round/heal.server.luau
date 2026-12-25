--!strict
-- For a local copy only. It prints lines that start with HEAL: every kill repair, every payout, and a test with big
-- mechs once Workspace.HealLoad is true. Workspace.HealKick = true makes the first player leave.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Server = game:GetService("ServerScriptService"):WaitForChild("Server") :: any
local Bots = require(Server.Bots) :: any
local BotBrain = require(Server.BotBrain) :: any
local Collisions = require(Server.Collisions) :: any
local Fights = require(Server.Fights) :: any
local MatchPay = require(Server.MatchPay) :: any
local MechAssembly = require(Server.MechAssembly) :: any
local MechHealth = require(Server.MechHealth) :: any
local builds = HttpService:JSONDecode((script:WaitForChild("Builds") :: StringValue).Value)
local mechs = workspace:WaitForChild("Mechs")

local function say(...: any)
	print("HEAL", ...)
end
local function round(value: number): string
	return string.format("%.1f", value)
end

-- Every payout, with what it was counted from.
for _, name in { "out", "finish" } do
	local real = MatchPay[name]
	MatchPay[name] = function(player: Player, mech: Model, ...: any)
		local before = player:GetAttribute("EarnedScrap")
		real(player, mech, ...)
		if player:GetAttribute("EarnedScrap") ~= before or name == "finish" then
			local mine = Fights.stats(mech)
			local isWin = player:GetAttribute("Won") == true
			local normal = Fights.payout(mech, isWin)
			say(
				"pay",
				name,
				if mine
					then `{mine.kills} kills, {mine.damage} dealt, {mine.repaired} mended, stood {mine.survived} s`
					else "no fight",
				`won {isWin}`,
				`normal {normal.scrap} Scrap {normal.xp} XP`,
				`shown {tostring(player:GetAttribute("EarnedScrap"))} Scrap {tostring(player:GetAttribute("EarnedXP"))} XP`
			)
		end
	end
end

-- Every repair by a kill.
local function watch(mech: Instance)
	if mech:IsA("Model") then
		mech:GetAttributeChangedSignal("KillHealedAt"):Connect(function()
			say(
				"repair",
				mech.Name,
				`+{tostring(mech:GetAttribute("KillHealed"))}`,
				`health now {round(MechHealth.condition(mech) * 100)}%`,
				`Power now {tostring(mech:GetAttribute("PowerLeft"))}`
			)
		end)
	end
end
mechs.ChildAdded:Connect(watch)
for _, mech in mechs:GetChildren() do
	watch(mech)
end

-- A bot stands on a floor high over the map, loses most of its parts and destroys a starter mech.
local FLOOR = 4000
local function spawnMech(name: string, build: any, ground: CFrame): Model
	local mech = MechAssembly.create(build, ground)
	mech.Name = name
	mech:SetAttribute("Armed", true)
	MechHealth.add(mech, build, function() end)
	Fights.begin(mech)
	Collisions.add(mech)
	mech.Parent = mechs
	return mech
end
local function blocksOf(mech: Model): number
	local count = 0
	for _, thing in mech:GetChildren() do
		if thing:IsA("BasePart") and thing:GetAttribute("Index") ~= nil then
			count += 1
		end
	end
	return count
end
-- The worst time between two server steps while `run` runs, in milliseconds.
local function worst(run: () -> ()): number
	local most = 0
	local link = RunService.Heartbeat:Connect(function(seconds)
		most = math.max(most, seconds)
	end)
	run()
	link:Disconnect()
	return most * 1000
end

local function load()
	for index, name in { "starter", "full", "huge", "lopsided" } do
		local middle = Vector3.new((index - 1) * 2400, FLOOR, 0)
		local floor = Instance.new("Part")
		floor.Anchored = true
		floor.Size = Vector3.new(2048, 20, 2048)
		floor.Position = middle - Vector3.yAxis * 10
		floor.Parent = workspace
		local build = builds[name]
		local killer = spawnMech(`Killer {name}`, build, CFrame.new(middle + Vector3.new(0, 1, 300)))
		local victim = spawnMech("Victim", builds.starter, CFrame.new(middle + Vector3.new(0, 1, -300)))
		Bots.add(killer, BotBrain.skill(0.5), function()
			return { killer }
		end, true)
		task.wait(4)
		local whole = blocksOf(killer)
		local quiet = worst(function()
			task.wait(1)
		end)
		-- From the last part to the first, so what the rest hangs on goes last.
		for part = #build, 2, -1 do
			local left = killer:GetAttribute("PowerLeft")
			if killer.Parent and typeof(left) == "number" and left > 0.45 then
				MechHealth.hitPart(killer, part, 1e6, victim, "Shot")
				if part % 10 == 0 then
					task.wait()
				end
			end
		end
		task.wait(3)
		local root = killer.PrimaryPart
		if not killer.Parent or not root then
			say("load", name, "the killer is gone, the test hurt it too much")
			continue
		end
		local hurt, blocks, from = MechHealth.condition(killer), blocksOf(killer), root.Position
		local step = worst(function()
			for part in builds.starter do
				if victim.Parent then
					MechHealth.hitPart(victim, part, 1e6, killer, "Shot")
				end
			end
			task.wait(1)
		end)
		task.wait(3)
		say(
			"load",
			name,
			`{#build} parts`,
			`health {round(hurt * 100)}% to {round(MechHealth.condition(killer) * 100)}%`,
			`blocks {whole} whole, {blocks} hurt, {blocksOf(killer)} after`,
			`worst step {round(quiet)} ms in a quiet second, {round(step)} ms in the second of the kill`,
			`moved {round((root.Position - from).Magnitude)} studs, upright {round(root.CFrame.UpVector.Y)}`
		)
		if victim.Parent then
			say("load", name, "the victim survived")
			victim:Destroy()
		end
		killer:Destroy()
		floor:Destroy()
	end
	say("load done")
end
workspace:GetAttributeChangedSignal("HealLoad"):Connect(function()
	if workspace:GetAttribute("HealLoad") == true then
		load()
	end
end)
workspace:GetAttributeChangedSignal("HealKick"):Connect(function()
	local player = Players:GetPlayers()[1]
	if workspace:GetAttribute("HealKick") == true and player then
		say("leaves now", player.Name, "stands", tostring(player:GetAttribute("EarnedScrap")))
		player:Kick("Test of leaving in a fight")
	end
end)
say("ready")
