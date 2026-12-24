-- Test only, never part of the game. Plays through the hangar's yard by itself and prints YARDTEST lines: getting into the mech, the
-- way out of the dock, the dome, the targets, and matches that start from the yard. Afterwards it stays on for pictures:
-- - Workspace.YardView = number: a view of client.luau, 0 gives the game's own camera back.
-- - Workspace.YardMech = "small" | "giant" | "lopsided" | "flyer": the player's mech, already out in the yard. The flyer's
--   height and speed are printed for 40 seconds.
-- - Workspace.YardStart = true: starts a match. Workspace.YardEnd = true: ends it. Workspace.SlowRise = seconds for the ride up.
-- - Workspace.YardDock = the same names, or "starter": the player's mech, left in the dock with the player on foot beside it.
-- - Workspace.YardLose = true: a bot wrecks the player's mech in the arena, and 4 seconds later the match ends.
-- - Workspace.YardCrowd = true: twelve parked mechs all over the yard, as if other players were there.
-- The speed test runs alone (speed_server.luau).
if workspace:GetAttribute("YardSpeed") then
	return
end
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Server = script.Parent.Server
local Trial = ReplicatedStorage.YardTrial
local Builds = require(Trial.builds)
local Plan = require(Trial.giant_plan)
Builds.starter = require(ReplicatedStorage.Shared.StarterKit).build
-- The bots' own flying mech.
for _, build in require(Server.BotBuilds).list do
	if require(ReplicatedStorage.Shared.MechStats).of(build).fly > 0 then
		Builds.flyer = Builds.flyer or build
	end
end
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Docks = require(Server.Docks)
local Dome = require(Server.Dome)
local FirstFight = require(Server.FirstFight)
local Match = require(Server.Match)
local MechAssembly = require(Server.MechAssembly)
local MechHealth = require(Server.MechHealth)
local MoveGuard = require(Server.MoveGuard)
local Muster = require(Server.Muster)
local PlayerData = require(Server.PlayerData)
local Queue = require(Server.Queue)
local Spectators = require(Server.Spectators)

local V = Vector3.new
local function say(text)
	print("YARDTEST " .. text)
end
local function check(ok, text)
	say(`{if ok then "PASS" else "FAIL"} {text}`)
end
local function round(number)
	return math.round(number * 10) / 10
end
local yard = workspace.SoloYard
local ring = yard.HangarRing
local middle = yard:GetAttribute("HangarMiddle")
if typeof(middle) ~= "Vector3" then
	say("FAIL the hangar isn't built: run setup in Edit first")
	return
end
-- Every step that stops the server for a moment.
RunService.Heartbeat:Connect(function(step)
	if step > 0.12 then
		say(`SLOW server step of {math.round(step * 1000)} ms, lifts "{yard:GetAttribute("LiftState")}"`)
	end
end)
local ask = Instance.new("RemoteFunction")
ask.Name = "YardAsk"
ask.Parent = Trial

local mechs = workspace:WaitForChild("Mechs", 120)
local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
local waited = os.clock()
repeat
	task.wait(0.5)
until (Docks.homeOf(player) and Docks.isDocked(player)) or os.clock() - waited > 120
check(Docks.isDocked(player), `the player has a dock after {round(os.clock() - waited)} s`)
task.wait(6)
FirstFight.skip(player)
task.wait(1)
local state = ReplicatedStorage:WaitForChild("MatchState")

local own, near = nil, math.huge
for _, dock in ring.Docks:GetChildren() do
	local far = (dock.MechSpot.Position - Docks.homeOf(player)).Magnitude
	if far < near then
		own, near = dock, far
	end
end
local slot = tonumber(string.match(own.Name, "%d+"))
local ground = own.MechSpot.CFrame * CFrame.new(0, own.MechSpot.Size.Y / 2, 0)
say(`the player's dock is {own.Name}`)

local function run(what, body)
	-- Set in Edit: only the pictures, without the tests before them.
	if workspace:GetAttribute("YardSkip") and what ~= "another mech" then
		return
	end
	-- These passed in the rounds before. Set YardAll in Edit to run them again.
	local passed = what == "driving out" or what == "the dome" or what == "the targets"
	if passed and not workspace:GetAttribute("YardAll") then
		return
	end
	local ok, problem = xpcall(body, debug.traceback)
	if not ok then
		say(`FAIL {what} stopped: {problem}`)
	end
end

-- How deep the solid parts of a mech reach, and the middle of its box.
local function boxOf(mech)
	local box, size = mech:GetBoundingBox()
	local low, high = math.huge, -math.huge
	for _, part in mech:GetChildren() do
		if part:IsA("BasePart") and part:GetAttribute("Index") then
			local frame, half = part.CFrame, part.Size / 2
			local reach = math.abs(frame.RightVector.Y) * half.X
				+ math.abs(frame.UpVector.Y) * half.Y
				+ math.abs(frame.LookVector.Y) * half.Z
			low, high = math.min(low, frame.Position.Y - reach), math.max(high, frame.Position.Y + reach)
		end
	end
	return box, size, low, high
end
local function lean(mech)
	return math.deg(math.acos(math.clamp(mech.PrimaryPart.CFrame.UpVector.Y, -1, 1)))
end

local function give(name)
	local save = PlayerData.get(player)
	save.builds[save.selected] = table.clone(Builds[name])
	Docks.dock(player)
	Docks.bringHome(player)
	task.wait(1)
end
-- Puts the player's mech somewhere in the yard and leaves it to the player's device.
local function putOut(frame)
	local mech = assert(Docks.piloted(player), "the player isn't in the mech")
	MoveGuard.pause(mech)
	mech:PivotTo(frame)
	MoveGuard.watch(mech)
	return mech
end

run("the hangar", function()
	local targets, others = 0, {}
	for _, mech in mechs:GetChildren() do
		if mech:GetAttribute("Target") then
			targets += 1
		elseif mech.Name ~= tostring(player.UserId) then
			table.insert(others, mech.Name)
		end
	end
	check(targets == 8, `{targets} of 8 practice targets stand in the yard`)
	check(#others == 0, `no bots in the hangar ({#others}: {table.concat(others, ", ")})`)
	check(state:GetAttribute("HasYard") == true, "the match knows that this map has a yard")
end)

run("getting into the mech", function()
	give("small")
	local began = os.clock()
	check(Muster.seat(player) and Docks.piloted(player) ~= nil, `from the floor in {round(os.clock() - began)} s`)
	Docks.dock(player)
	task.wait(1)
	-- Without a fight to watch, the game sends spectators home at once. So a mech stands in the arena as if it fought.
	local rival = MechAssembly.create(Builds.small, CFrame.new(yard:GetAttribute("Middle") + V(0, 60, 0)))
	rival.Name = "YardTestMech"
	rival:SetAttribute("InMatch", true)
	rival:SetAttribute("Armed", true)
	rival.PrimaryPart.Anchored = true
	rival.Parent = mechs
	Spectators.sit(player)
	task.wait(3)
	local sat = player:GetAttribute("Watching") == rival.Name
	local seatedAt = player.Character and player.Character:GetPivot().Position
	say(
		`the spectator sits {seatedAt and math.round((seatedAt - Docks.homeOf(player)).Magnitude)} studs from their dock`
	)
	began = os.clock()
	local worked = Muster.seat(player)
	check(
		sat and worked and Docks.piloted(player) ~= nil,
		`from a spectator's seat in {round(os.clock() - began)} s (seated first: {sat})`
	)
	rival:Destroy()
	Docks.dock(player)
	task.wait(1)
end)

-- Drives a mech without a pilot out of the player's dock, through the gate, to a place well inside the yard.
local GATE = Plan.DOCK - Plan.ARENA
local function drive(name, turn, OUT)
	local mech = MechAssembly.create(Builds[name], ground)
	mech.Name = "YardTestMech"
	mech.Parent = mechs
	local root = mech.PrimaryPart
	root.Anchored = false
	root:SetNetworkOwner(nil)
	local start = ground:PointToObjectSpace(root.Position)
	local out = ground.LookVector
	local direction, facing = Vector3.zero, out
	local highest, lowest, tilt = start.Y, start.Y, 0
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		MechDrive.step(mech, direction, seconds, false, facing)
		local y = ground:PointToObjectSpace(root.Position).Y
		highest, lowest = math.max(highest, y), math.min(lowest, y)
		tilt = math.max(tilt, lean(mech))
	end)
	local turning = math.rad(math.abs(turn)) / mech:GetAttribute("TurnRate")
	if turn ~= 0 then
		facing = (ground * CFrame.Angles(0, -math.rad(turn), 0)).LookVector
		task.wait(turning + 3)
	end
	facing, direction = out, out
	local began, most, gone = os.clock(), OUT / mech:GetAttribute("Speed") * 2 + turning + 5, 0
	local atGate = nil
	repeat
		task.wait(0.1)
		gone = start.Z - ground:PointToObjectSpace(root.Position).Z
		if gone >= GATE and not atGate then
			atGate = os.clock() - began
		end
	until gone >= OUT or os.clock() - began > most
	local took = os.clock() - began
	stepping:Disconnect()
	local at = ground:PointToObjectSpace(root.Position)
	check(
		gone >= OUT and tilt < 20,
		`{name} at {round(mech:GetAttribute("Speed"))} studs a second, turns {turn}: in the gate after {atGate and round(
			atGate
		)} s, {math.round(gone)} studs from its dock after {round(took)} s, `
			.. `{math.round(at.X - start.X)} aside, height {round(lowest - start.Y)} to {round(highest - start.Y)}, `
			.. `leans {math.round(tilt)} degrees at most`
	)
	MechDrive.forget(mech)
	mech:Destroy()
	task.wait(0.5)
end
run("driving out", function()
	local mech = mechs:FindFirstChild(tostring(player.UserId))
	if mech then
		mech.Parent = nil
	end
	drive("small", 0, Plan.DOCK - 2300)
	drive("lopsided", 90, Plan.DOCK - 2300)
	-- Its legs carry a sixth of its weight, so it is as slow as a mech can get.
	drive("giant", 0, GATE + 150)
	if mech then
		mech.Parent = mechs
	end
end)

run("the dome", function()
	-- Mechs that nobody guards fly at the forcefield from inside, faster than any mech can.
	local out, worst = 0, 0
	local tries = 0
	for _, name in { "small", "giant" } do
		for index = 0, 9 do
			local around, up = index * 0.63, math.rad(({ 8, 25, 45, 65, 88 })[index % 5 + 1])
			local way = V(math.cos(around) * math.cos(up), math.sin(up), math.sin(around) * math.cos(up))
			local mech = MechAssembly.create(Builds[name], CFrame.new(middle + way * 900 + V(0, 250, 0)))
			mech.Name = "YardTestMech"
			mech.Parent = mechs
			local root = mech.PrimaryPart
			root.Anchored = false
			root:SetNetworkOwner(nil)
			local left = 0
			local began = os.clock()
			while os.clock() - began < 6 do
				root.AssemblyLinearVelocity = way * 420
				RunService.Heartbeat:Wait()
				if not Dome.holds(root.Position, false) then
					left += 1
					worst = math.max(worst, (root.Position - middle).Magnitude)
				end
			end
			tries += 1
			if left > 0 then
				out += 1
				say(
					`{name} got past the dome toward {math.round(math.deg(around))} degrees, {math.round(math.deg(up))} up`
				)
			end
			mech:Destroy()
		end
	end
	check(
		out == 0,
		`{tries - out} of {tries} mechs at 420 studs a second stayed under the dome (farthest {math.round(worst)})`
	)
	-- A player who cheats jumps out of it. The server has to put them back.
	-- As long as somebody is in their first fight, no match takes them along.
	player:SetAttribute("Guide", "Aim")
	give("small")
	assert(Muster.seat(player), "the player didn't get into the mech")
	local mech = putOut(CFrame.new(middle + V(0, 60, 2000)))
	task.wait(2)
	for _, jump in { V(0, 2600, 0), V(0, 0, 3000), V(0, -900, 0) } do
		ask:InvokeClient(player, "jump", jump)
		task.wait(2.5)
		local at = mech.PrimaryPart.Position
		check(
			Dome.holds(at, false) and not Dome.isUnder(at, false),
			`the server put back a mech that jumped by {jump}: now {math.round((at - middle).X)}, {math.round(
				(at - middle).Y
			)}, {math.round((at - middle).Z)} from the middle`
		)
	end
end)

run("the targets", function()
	local target = mechs:FindFirstChild("YardTarget1")
	assert(target, "there is no target 1")
	local spot = target:GetPivot().Position
	local inward = ((middle - spot) * V(1, 0, 1)).Unit
	-- 300 studs beside it, toward the middle, looking at it.
	local stand = spot + inward * 300
	stand = V(stand.X, middle.Y + 60, stand.Z)
	putOut(CFrame.lookAt(stand, V(spot.X, stand.Y, spot.Z)))
	-- Somebody else's mech right beside the target.
	local other = MechAssembly.create(
		Builds.small,
		CFrame.new(middle.X, middle.Y, middle.Z) * CFrame.new(spot - middle + inward:Cross(Vector3.yAxis) * 160)
	)
	other.Name = "YardTestMech"
	other:SetAttribute("Practice", MechHealth.YARD)
	other:SetAttribute("Armed", true)
	other.PrimaryPart.Anchored = true
	MechHealth.add(other, Builds.small, function() end)
	other.Parent = mechs
	task.wait(4)
	say(
		`weapons are on in the yard: {Docks.piloted(player):GetAttribute("Armed")}, place {Docks.piloted(player)
			:GetAttribute("Practice")}`
	)
	ask:InvokeClient(player, "fire", target)
	check(
		MechHealth.condition(target) < 1,
		`the target is at {math.round(MechHealth.condition(target) * 100)}% after 8 s of fire`
	)
	ask:InvokeClient(player, "fire", other)
	check(
		MechHealth.condition(other) == 1,
		`another player's mech is at {math.round(MechHealth.condition(other) * 100)}% after 8 s of fire`
	)
	other:Destroy()
	task.wait(22)
	local again = mechs:FindFirstChild("YardTarget1")
	check(again ~= nil and MechHealth.condition(again) == 1, "the target is whole again 22 s later")
end)

-- Waits until `test` holds, for at most so many seconds.
local function wait(test, most)
	local began = os.clock()
	while not test() and os.clock() - began < most do
		task.wait(0.05)
	end
	return test(), os.clock() - began
end
local function liftUnder(mech)
	for _, lift in yard.SpawnPoints:GetChildren() do
		local platform = lift.Platform
		local at = platform.CFrame:PointToObjectSpace(mech:GetBoundingBox().Position)
		if math.abs(at.X) < platform.Size.X / 2 and math.abs(at.Z) < platform.Size.Z / 2 then
			return platform
		end
	end
	return nil
end
local function fighters()
	local list = {}
	for _, mech in mechs:GetChildren() do
		if mech:GetAttribute("InMatch") == true or mech == Docks.piloted(player) then
			table.insert(list, mech)
		end
	end
	return list
end
-- Every mech of the match against its lift: how far its feet are off the floor, how much it leans, how far it sticks out.
local function onLifts(when)
	local list = fighters()
	local gap, most, over, lost, worst = 0, 0, 0, 0, "nobody"
	for _, mech in list do
		local platform = liftUnder(mech)
		if not platform then
			lost += 1
			continue
		end
		local _, _, low = boxOf(mech)
		-- A mech on nothing but hover pads floats this far over the floor once it is free.
		local floats = if mech.PrimaryPart.Anchored then 0 else mech:GetAttribute("HoverGap") or 0
		local off = math.abs(low - (platform.Position.Y + platform.Size.Y / 2) - floats)
		if off > gap then
			gap, worst = off, `{mech.Name}, hover gap {mech:GetAttribute("HoverGap")}`
		end
		most = math.max(most, lean(mech))
		for _, part in mech:GetChildren() do
			if part:IsA("BasePart") and part:GetAttribute("Index") then
				local at = platform.CFrame:PointToObjectSpace(part.Position)
				over = math.max(over, math.abs(at.X) - platform.Size.X / 2, math.abs(at.Z) - platform.Size.Z / 2)
			end
		end
	end
	check(
		lost == 0 and gap < 8 and most < 6 and over <= 0,
		`{when}: {#list} mechs, {lost} without a lift, feet at most {round(gap)} studs off ({worst}), leaning {round(
			most
		)} degrees, ` .. `{round(over)} studs over the edge`
	)
	return #list
end

-- Presses FIGHT on the player's side, as the button does.
local function press(join)
	return ask:InvokeClient(player, "fight", join)
end
local function isFree()
	return state:GetAttribute("Phase") == "Break" and yard:GetAttribute("LiftState") == "Ready"
end

-- `place` puts the player somewhere, and `least` is how many mechs have to be in the match.
local function match(what, name, least, place)
	player:SetAttribute("Guide", nil)
	if name then
		give(name)
		assert(
			wait(isFree, 90),
			`the last match didn't end: {state:GetAttribute("Phase")}, {yard:GetAttribute("LiftState")}`
		)
	end
	place()
	ask:InvokeClient(player, "record")
	local worked, why = press(true)
	check(worked and player:GetAttribute("Queued") == true, `{what}: FIGHT queues the player ({why or "no problem"})`)
	local pressed = os.clock()
	local loading = wait(function()
		return yard:GetAttribute("LiftState") == "Loading"
	end, 40)
	local first = os.clock() - pressed
	assert(
		loading,
		`{what}: no launch, phase {state:GetAttribute("Phase")}, problem: {player:GetAttribute("QueueProblem")}`
	)
	-- docs/DESIGN.md: 5 seconds after every squad on the server has queued.
	-- After a fight, the arena has to be tidied up and to find its lifts first.
	check(first < (if name then 7 else 15), `{what}: the match starts {round(first)} s after FIGHT`)
	local mech = Docks.piloted(player)
	check(mech ~= nil and mech:GetAttribute("InMatch") == true, `{what}: the player is in their mech and in the match`)
	assert(mech, `{what}: the player has no mech`)
	local before = mech:GetPivot().Position
	task.wait(0.6)
	local moved = (mech:GetPivot().Position - before).Magnitude
	check(moved < 60, `{what}: the mech moved {round(moved)} studs before the loading screen covers it`)
	local up, covered = wait(function()
		return yard:GetAttribute("LiftState") == "Launching"
	end, 20)
	check(
		up and covered + 0.6 > 3.7 and covered + 0.6 < 10,
		`{what}: the loading screen stays {round(covered + 0.6)} s`
	)
	task.wait(0.5)
	local shows = state:GetAttribute("TimeLeft")
	check(shows == 4 or shows == 5, `{what}: the countdown shows {shows} s on the way up`)
	onLifts(`{what}, when the screen goes away`)
	local done, took = wait(function()
		return yard:GetAttribute("LiftState") == "Raised"
	end, 90)
	check(done, `{what}: up after {round(took)} s`)
	task.wait(0.3)
	local count = onLifts(`{what}, when the lift is up`)
	check(player:GetAttribute("Queued") == nil, `{what}: nobody is queued for the match after it`)
	check(count >= least, `{what}: {count} mechs in the match, bots included, {least} are needed`)
	for _, line in ask:InvokeClient(player, "told") do
		say(`{what}, {line}`)
	end
	task.wait(6)
	local mine = Docks.piloted(player)
	check(
		mine == nil or (Dome.holds(mine.PrimaryPart.Position, true) and mine.PrimaryPart.Position.Y > middle.Y - 20),
		`{what}: 6 s into the fight the mech is {if mine
			then `at height {math.round(mine.PrimaryPart.Position.Y)}`
			else "gone"}`
	)
end
local function finish(what)
	Match.command("end")
	local back = wait(function()
		return Docks.isDocked(player)
			and state:GetAttribute("Phase") ~= "Fight"
			and state:GetAttribute("Phase") ~= "End"
	end, 60)
	task.wait(3)
	local mech = mechs:FindFirstChild(tostring(player.UserId))
	local far = if mech then (mech:GetPivot().Position - Docks.homeOf(player)).Magnitude else math.huge
	local left = 0
	for _, item in mechs:GetChildren() do
		-- Bots for the next match wait 300 studs under the floor.
		if item ~= mech and not item:GetAttribute("Target") and item:GetPivot().Position.Y > middle.Y - 150 then
			left += 1
		end
	end
	check(back and far < 400, `{what}: the mech is back in its dock ({round(far)} studs from its middle)`)
	check(left == 0, `{what}: {left} mechs are left over`)
end
local turned = CFrame.new(middle)
-- The bots are the game's own: 16 mechs in a match, and at least 4 squads when there was no time to build them all.
local FULL, FEWEST = 16, 4
run("leaving the queue", function()
	player:SetAttribute("Guide", nil)
	give("small")
	assert(wait(isFree, 60), "the hangar isn't ready")
	local worked = press(true)
	task.wait(2.2)
	local left = press(false)
	check(worked and left and not Queue.isIn(player), "the player queues and leaves the queue again")
	local launched = wait(function()
		return yard:GetAttribute("LiftState") ~= "Ready"
	end, 10)
	check(not launched and Docks.isDocked(player), "no match takes them along, and their mech stays in its dock")
	-- The bots get built one by one, about 40 s for a whole match.
	task.wait(35)
end)
run("giant, on foot in the hall", function()
	match("giant, on foot in the hall", "giant", FULL, function()
		Docks.dock(player)
		task.wait(1)
		check(Docks.piloted(player) == nil, "giant, on foot in the hall: the player isn't in the mech")
	end)
end)
run("the end of it", function()
	finish("giant, on foot in the hall")
	task.wait(30)
end)
run("lopsided, falling over the stage", function()
	match("lopsided, falling over the stage", "lopsided", FULL, function()
		assert(Muster.seat(player), "the player didn't get into the mech")
		putOut(turned * CFrame.new(30, 900, 0) * CFrame.Angles(0.5, 1, -0.6))
	end)
end)
-- FIGHT during the results: they close, and the next match starts with the bots that are ready.
run("again, from the results", function()
	Match.command("end")
	assert(
		wait(function()
			return state:GetAttribute("Phase") == "End" and Docks.isDocked(player)
		end, 20),
		"no results"
	)
	task.wait(1)
	match("again, from the results", nil, FEWEST, function() end)
end)
run("the end of that", function()
	finish("again, from the results")
	task.wait(30)
end)
run("small, from a spectator's seat", function()
	local rival = MechAssembly.create(Builds.small, CFrame.new(yard:GetAttribute("Middle") + V(0, 60, 0)))
	match("small, from a spectator's seat", "small", FULL, function()
		rival.Name = "YardTestMech"
		rival:SetAttribute("InMatch", true)
		rival:SetAttribute("Armed", true)
		rival.PrimaryPart.Anchored = true
		rival.Parent = mechs
		Spectators.sit(player)
		task.wait(2)
		check(player:GetAttribute("Watching") == rival.Name, "small, from a spectator's seat: they sit and watch")
		task.delay(4.5, function()
			rival:Destroy()
		end)
	end)
end)
run("the last end", function()
	finish("small, from a spectator's seat")
end)
say("RESULT done")

-- For the pictures.
local function crowd()
	local kinds = { "giant", "small", "small", "lopsided", "small", "giant" }
	for index = 1, 12 do
		local frame = turned * CFrame.Angles(0, index * 0.52 + 0.2, 0) * CFrame.new(0, 0, 1500 + index % 3 * 420)
		local mech = MechAssembly.create(Builds[kinds[index % #kinds + 1]], frame * CFrame.Angles(0, index * 1.1, 0))
		mech.Name = "Crowd" .. index
		mech.PrimaryPart.Anchored = true
		mech.Parent = mechs
		task.wait()
	end
end
workspace:GetAttributeChangedSignal("YardCrowd"):Connect(function()
	for _, mech in mechs:GetChildren() do
		if string.match(mech.Name, "^Crowd") then
			mech:Destroy()
		end
	end
	if workspace:GetAttribute("YardCrowd") then
		crowd()
	end
end)
workspace:GetAttributeChangedSignal("YardMech"):Connect(function()
	run("another mech", function()
		give(workspace:GetAttribute("YardMech"))
		assert(Muster.seat(player), "the player didn't get into the mech")
		-- No match takes it along until YardStart.
		player:SetAttribute("Guide", "Aim")
		putOut(Plan.axes(yard, slot) * CFrame.new(0, 180, 2000))
		say("the mech is out in the yard")
		if workspace:GetAttribute("YardMech") == "flyer" then
			local mech = assert(Docks.piloted(player), "the player isn't in the mech")
			say(
				`the flyer has a lift of {round(mech:GetAttribute("Fly"))} and drives at {round(
					mech:GetAttribute("Speed")
				)}`
			)
			local floor = Plan.axes(yard, slot).Position.Y
			for tick = 1, 160 do
				local root = mech.PrimaryPart
				if not root or not mech.Parent then
					break
				end
				say(
					`FLY {tick / 4} s: feet {math.round(root.Position.Y - mech:GetAttribute("Height") - floor)} studs up, `
						.. `{math.round(root.AssemblyLinearVelocity.Y)} up, {math.round(
							(root.AssemblyLinearVelocity * V(1, 0, 1)).Magnitude
						)} ahead{if mech:GetAttribute("Lifting") then ", lifting" else ""}`
				)
				task.wait(0.25)
			end
		end
	end)
end)
workspace:GetAttributeChangedSignal("YardDock"):Connect(function()
	run("another mech", function()
		give(workspace:GetAttribute("YardDock"))
		player:SetAttribute("Guide", nil)
		say("the mech stands in its dock")
	end)
end)
workspace:GetAttributeChangedSignal("YardLose"):Connect(function()
	if workspace:GetAttribute("YardLose") then
		workspace:SetAttribute("YardLose", nil)
		run("another mech", function()
			local mech = assert(Docks.piloted(player), "the player isn't in the mech")
			local squad = mech:GetAttribute("Squad")
			for _, bot in mechs:GetChildren() do
				if bot ~= mech and bot:GetAttribute("InMatch") and bot:GetAttribute("Squad") ~= squad then
					for index in PlayerData.get(player).builds[PlayerData.get(player).selected] do
						MechHealth.hitPart(mech, index, 1e6, bot, "Shot")
					end
					break
				end
			end
			task.wait(4)
			check(Docks.piloted(player) ~= mech, "the player's mech is a wreck")
			Match.command("end")
		end)
	end
end)
workspace:GetAttributeChangedSignal("YardStart"):Connect(function()
	if workspace:GetAttribute("YardStart") then
		workspace:SetAttribute("YardStart", nil)
		player:SetAttribute("Guide", nil)
		task.wait(0.5)
		say(`FIGHT: {press(true)}`)
	end
end)
workspace:GetAttributeChangedSignal("YardEnd"):Connect(function()
	if workspace:GetAttribute("YardEnd") then
		workspace:SetAttribute("YardEnd", nil)
		Match.command("end")
	end
end)
say("ready for pictures")
