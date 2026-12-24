-- Test only, never part of the game. Runs by itself in Play once the new arena stands in Edit (attribute ArenaTrial). The
-- game's own scripts are off, because today's hangar stands inside the new arena. Prints lines that start with ARENATEST:
-- 1. Do mechs still stand and walk cleanly 24,000 studs from the middle of the world? 2. Small and huge mechs drive to
-- all 32 lift places and all sites. 3. 32 bots fight, and the ones that get nowhere are named. 4. Views for pictures.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
if not workspace:GetAttribute("ArenaTrial") then
	return
end
local Server = script.Parent.Server
local Trial = ReplicatedStorage:WaitForChild("ArenaPlay")
local Builds = require(Trial.builds)
local Paths = require(Trial.paths)
local Look = require(ServerStorage.NewArena.Look)
local Map = require(ServerStorage.NewArena.Map)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local ArenaWays = require(Server.ArenaWays)
local BotBrain = require(Server.BotBrain)
local BotBuilds = require(Server.BotBuilds)
local Bots = require(Server.Bots)
local Collisions = require(Server.Collisions)
local MechAssembly = require(Server.MechAssembly)
local MechHealth = require(Server.MechHealth)
local Scavenging = require(Server.Scavenging)

local V = Vector3.new
local round = math.round
local function say(text)
	print("ARENATEST " .. text)
end
local yard = workspace:WaitForChild("SoloYard")
local middle = yard:GetPivot().Position
local mechs = Instance.new("Folder")
mechs.Name = "Mechs"
mechs.Parent = workspace
yard:SetAttribute("ArenaApothem", 8002)
if not yard:FindFirstChild("Foundations") then
	Instance.new("Folder", yard).Name = "Foundations"
end

-- The ground itself, without the wrecks on it.
local bare = RaycastParams.new()
bare.FilterType = Enum.RaycastFilterType.Include
bare.FilterDescendantsInstances = { workspace.Terrain }
local function groundAt(x, z)
	local hit = workspace:Raycast(V(x, middle.Y + 1700, z), Vector3.yAxis * -2600, bare)
	return if hit then hit.Position.Y else nil
end
local function lean(root)
	return math.deg(math.acos(math.clamp(root.CFrame.UpVector.Y, -1, 1)))
end
local function flatOf(position)
	return V(position.X, 0, position.Z)
end

local function make(name, ground, squad)
	local mech = MechAssembly.create(Builds[name], ground)
	mech.Name = "Test" .. name
	mech:SetAttribute("Squad", squad)
	mech.PrimaryPart.Anchored = true
	mech.Parent = mechs
	return mech
end
local function remove(list)
	for _, mech in list do
		MechDrive.forget(mech)
		mech:Destroy()
	end
	table.clear(list)
end
local function letGo(mech)
	mech.PrimaryPart.Anchored = false
	mech.PrimaryPart:SetNetworkOwner(nil)
end

-- 1. Far from the middle of the world. A flat plate high above the arena at each place, with a small and a huge mech.
local function farOut()
	local plates, runs = {}, {}
	for index, x in { 0, 8000, 16000, 24000 } do
		local plate = Instance.new("Part")
		plate.Name = "FarPlate"
		plate.Anchored = true
		plate.Size = V(2000, 40, 2000)
		plate.Position = V(x, middle.Y + 2500, 9500)
		plate.Parent = workspace
		table.insert(plates, plate)
		for side, name in { "small", "giant" } do
			local ground = CFrame.new(x + (side - 1.5) * 700, middle.Y + 2520, 9500 + 800)
			table.insert(runs, { mech = make(name, ground, 100 + index * 2 + side), x = x, name = name })
		end
	end
	task.wait(1)
	for _, run in runs do
		letGo(run.mech)
		run.low, run.high, run.tilt, run.count, run.jerk = math.huge, -math.huge, 0, 0, 0
	end
	local began = os.clock()
	local step = RunService.PreSimulation:Connect(function(seconds)
		local t = os.clock() - began
		for _, run in runs do
			local walks = t > 8
			MechDrive.step(run.mech, if walks then V(0, 0, -1) else Vector3.zero, seconds, false, V(0, 0, -1))
			local root = run.mech.PrimaryPart
			-- The first three seconds it settles, then it stands for five and walks for six.
			if t > 3 and not walks then
				run.low, run.high = math.min(run.low, root.Position.Y), math.max(run.high, root.Position.Y)
				run.tilt = math.max(run.tilt, root.AssemblyAngularVelocity.Magnitude)
			elseif walks then
				run.start = run.start or root.Position
				if run.last then
					run.jerk = math.max(run.jerk, math.abs(root.Position.Y - run.last))
				end
				run.last = root.Position.Y
			end
		end
	end)
	task.wait(14)
	step:Disconnect()
	for _, run in runs do
		local root = run.mech.PrimaryPart
		say(
			`far out: {run.name} mech at x = {run.x}: standing it moves up and down by {string.format(
				"%.4f",
				run.high - run.low
			)} studs and turns {string.format("%.4f", run.tilt)} rad/s at most. In 6 s it walks {round(
				(flatOf(root.Position) - flatOf(run.start)).Magnitude
			)} studs, height jumps {string.format("%.3f", run.jerk)} in one step at most, ends {round(
				root.Position.Y - middle.Y - 2520
			)} over the plate`
		)
	end
	local list = {}
	for _, run in runs do
		table.insert(list, run.mech)
	end
	remove(list)
	for _, plate in plates do
		plate:Destroy()
	end
end

-- 2. The drives.
local LONGEST = 12500
local function legs(name)
	local list = {}
	for tour, path in Paths do
		if path.build == name then
			local points, long = {}, 0
			for index = 1, #path.way, 2 do
				local at = V(path.way[index], 0, path.way[index + 1])
				long += if #points > 0 then (at - points[#points]).Magnitude else 0
				table.insert(points, at)
				if long > LONGEST then
					table.insert(list, { name = `{name} tour {tour}`, points = points, long = long })
					points, long = { at }, 0
				end
			end
			if #points > 1 then
				table.insert(list, { name = `{name} tour {tour}`, points = points, long = long })
			end
		end
	end
	return list
end
local function touched(mech)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { yard.Arena, mechs }
	params.RespectCanCollide = true
	local names = {}
	local box, size = mech:GetBoundingBox()
	for _, hit in workspace:GetPartBoundsInBox(box, size + V(14, 0, 14), params) do
		if not hit:IsDescendantOf(mech) then
			local owner = hit
			while
				owner.Parent
				and owner.Parent.Name ~= "Landmarks"
				and owner.Parent.Name ~= "Layout"
				and owner.Parent ~= mechs
				and owner.Parent ~= yard.Arena
			do
				owner = owner.Parent
			end
			names[owner:GetAttribute("ModuleId") or owner.Name] = true
		end
	end
	local list = {}
	for name in names do
		table.insert(list, name)
	end
	return if #list > 0 then table.concat(list, ", ") else "only ground"
end
local function drive(name)
	local list, runs = {}, legs(name)
	for index, run in runs do
		local a, b = middle + run.points[1], middle + run.points[2]
		local y = groundAt(a.X, a.Z)
		run.mech = make(name, CFrame.lookAt(V(a.X, y, a.Z), V(b.X, y, b.Z)), 2000 + index)
		run.next, run.tilt, run.stuck, run.falls, run.low = 2, 0, 0, 0, math.huge
		table.insert(list, run.mech)
	end
	task.wait(1)
	local speed = list[1]:GetAttribute("Speed")
	local size = list[1]:GetExtentsSize()
	say(`{#runs} {name} mechs start, speed {round(speed)}, size {round(size.X)} x {round(size.Y)} x {round(size.Z)}`)
	local began = os.clock()
	for _, run in runs do
		letGo(run.mech)
		run.from, run.since = run.mech.PrimaryPart.Position, began
	end
	local left = #runs
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		local now = os.clock()
		for _, run in runs do
			local root = run.mech.PrimaryPart
			if run.done then
				MechDrive.step(run.mech, Vector3.zero, seconds, false, root.CFrame.LookVector)
				continue
			end
			local position = root.Position
			local flat = flatOf(position) - flatOf(middle)
			while run.next < #run.points and (run.points[run.next] - flat).Magnitude < 150 do
				run.next += 1
			end
			local way = run.points[run.next] - flat
			if run.next == #run.points and way.Magnitude < 60 then
				run.done, run.took = true, now - began
				left -= 1
				continue
			end
			local tilt = lean(root)
			run.tilt = math.max(run.tilt, tilt)
			if tilt > 60 then
				run.falls += if run.lying then 0 else 1
				run.lying = true
			elseif tilt < 30 then
				run.lying = false
			end
			MechDrive.getUp(run.mech)
			MechDrive.step(run.mech, way.Unit, seconds, false, way.Unit)
			if (position - run.from).Magnitude > 30 then
				run.from, run.since = position, now
			elseif now - run.since > 5 then
				run.stuck += 1
				say(
					`STUCK {run.name} at {round(flat.X)}, {round(position.Y - middle.Y)}, {round(flat.Z)}, step {run.next} of {#run.points}, leans {round(
						tilt
					)}, touches: {touched(run.mech)}`
				)
				-- Put it two steps on, so the rest of the way gets tested, too.
				run.next = math.min(run.next + 2, #run.points)
				local on = middle + run.points[run.next]
				local y = groundAt(on.X, on.Z)
				MechDrive.forget(run.mech)
				run.mech:PivotTo(CFrame.new(on.X, y + run.mech:GetAttribute("Height") + 6, on.Z) * root.CFrame.Rotation)
				root.AssemblyLinearVelocity = Vector3.zero
				run.from, run.since = root.Position, now
			end
			local ground = groundAt(position.X, position.Z)
			if ground then
				run.low = math.min(run.low, position.Y - ground)
			end
		end
	end)
	local most = LONGEST / speed * 1.7 + 30
	local nextShow = 0
	repeat
		task.wait(0.5)
		if os.clock() > nextShow then
			nextShow = os.clock() + 20
			say(`{name}: {left} of {#runs} still drive after {round(os.clock() - began)} s`)
		end
	until left <= 0 or os.clock() - began > most
	stepping:Disconnect()
	for _, run in runs do
		local good = run.done and run.stuck == 0 and run.falls == 0
		say(
			`{if good then "PASS" else "FAIL"} {run.name}: {if run.done
				then `{round(run.long)} studs in {round(run.took)} s`
				else `not there, at step {run.next} of {#run.points}`}, stuck {run.stuck}, fell {run.falls}, leans {round(
				run.tilt
			)} at most, middle at least {round(run.low)} over the ground`
		)
	end
	remove(list)
end

-- 3. The fight: every bot for itself, from the 32 lift places. A wrecked one comes back at its place.
local BOTS, FIGHT = 32, 150
local wrecked, away = 0, false
local function targets()
	local list = {}
	for _, mech in mechs:GetChildren() do
		if mech:IsA("Model") and mech.PrimaryPart then
			table.insert(list, mech)
		end
	end
	return list
end
local function addBot(index)
	local at = middle + Map.lifts[index]
	local ground = CFrame.lookAt(at, V(middle.X, at.Y, middle.Z))
	local coat = BotBuilds.COATS[(index - 1) % #BotBuilds.COATS + 1]
	local build = BotBuilds.painted(BotBuilds.list[(index - 1) % #BotBuilds.list + 1], coat)
	local mech = MechAssembly.create(build, ground)
	mech.Name = "Bot" .. index
	mech:SetAttribute("Squad", 5000 + index)
	mech:SetAttribute("Armed", true)
	MechHealth.add(mech, build, function()
		wrecked += 1
		task.wait(3)
		if not away then
			addBot(index)
		end
	end)
	Collisions.add(mech)
	mech.Parent = mechs
	mech.PrimaryPart:SetNetworkOwner(nil)
	Scavenging.add(mech, 200)
	Bots.add(mech, BotBrain.skill((index - 1) / (BOTS - 1)), targets)
	return mech
end
local function fight()
	local began = os.clock()
	ArenaWays.survey(yard)
	for index = 1, BOTS do
		addBot(index)
		task.wait()
	end
	local health = {}
	local last, stuck, seen = {}, {}, {}
	for second = 1, FIGHT do
		task.wait(1)
		if second % 10 ~= 0 then
			continue
		end
		local still, lying, under, far, count, lines = 0, 0, 0, 0, 0, {}
		for _, mech in targets() do
			local root = mech.PrimaryPart
			count += 1
			local at = root.Position
			local near = math.huge
			for _, other in targets() do
				if other ~= mech then
					near = math.min(near, (other.PrimaryPart.Position - at).Magnitude)
				end
			end
			far += near
			local ground = groundAt(at.X, at.Z)
			under += if not ground or at.Y < ground then 1 else 0
			lying += if lean(root) > 60 then 1 else 0
			local was = last[mech]
			if was and (at - was).Magnitude < 40 then
				still += 1
				stuck[mech.Name] = (stuck[mech.Name] or 0) + 1
				table.insert(
					lines,
					`{mech.Name} at {round(at.X - middle.X)}, {round(at.Z - middle.Z)}, nearest rival {round(near)}, touches {touched(
						mech
					)}`
				)
			end
			last[mech] = at
		end
		say(
			`fight {second} s: {count} bots, nearest rival {round(far / count)} studs off on average, {wrecked} wrecked, {still} moved under 40 studs in 10 s, {lying} lie, {under} under the ground`
		)
		for _, line in lines do
			say("  still: " .. line)
		end
	end
	local worst = 0
	for _, times in stuck do
		worst = math.max(worst, times)
	end
	say(`the fight ran {round(os.clock() - began)} s, {wrecked} wrecked, the worst bot stood still {worst} of 15 times`)
end

-- 4. Views. The server says where the camera stands, and sends what is around it, also far from the player's body.
local focus = Instance.new("Part")
focus.Name = "ArenaFocus"
focus.Anchored, focus.Transparency = true, 1
focus.CanCollide, focus.CanQuery, focus.CanTouch = false, false, false
focus.Parent = workspace
local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
player.ReplicationFocus = focus
local follow = nil
workspace:GetAttributeChangedSignal("ArenaView"):Connect(function()
	local view = workspace:GetAttribute("ArenaView")
	follow = nil
	if view == nil then
		workspace:SetAttribute("ViewFrom", nil)
		return
	end
	local bot = typeof(view) == "string" and mechs:FindFirstChild(view)
	if bot then
		-- From behind and above its shoulder, the way its pilot would see it.
		follow = bot
		return
	end
	local from, at, wide = Look.view(yard, view)
	focus.Position = from
	workspace:SetAttribute("ViewAt", at)
	workspace:SetAttribute("ViewWide", wide)
	workspace:SetAttribute("ViewFrom", from)
end)
RunService.Heartbeat:Connect(function()
	local root = follow and follow.Parent and follow.PrimaryPart
	if root then
		focus.Position = root.Position
		workspace:SetAttribute("ViewAt", root.Position + root.CFrame.LookVector * 300)
		workspace:SetAttribute("ViewWide", 70)
		workspace:SetAttribute("ViewFrom", root.Position - root.CFrame.LookVector * 260 + V(0, 130, 0))
	end
end)

local function try(what, name)
	local ok, problem = xpcall(what, debug.traceback, name)
	if not ok then
		say(`FAIL {name or "test"}: {problem}`)
	end
end
task.wait(5)
say("starts")
-- Only the fight, for pictures.
if not workspace:GetAttribute("ArenaSkip") then
	try(farOut)
	try(drive, "small")
	try(drive, "giant")
end
try(fight)
say("RESULT done, the bots fight on")
workspace:GetAttributeChangedSignal("ArenaStop"):Connect(function()
	away = true
	for _, mech in targets() do
		mech:Destroy()
	end
end)
