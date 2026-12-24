-- Test only, never part of the game. Runs by itself in Play once the new arena stands in Edit (attribute ArenaTrial):
-- 1. 32 mechs ride the lifts up the way a match does it, with the walls. 2. Small and huge mechs drive to all lifts.
-- 3. A stage for the pictures of the walls. Then a real match can start. Prints lines that start with ARENATEST.
local Lighting = game:GetService("Lighting")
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
local ArenaLaunch = require(Server.ArenaLaunch)
local ArenaRotation = require(Server.ArenaRotation)
local BlastWalls = require(Server.BlastWalls)
local MechAssembly = require(Server.MechAssembly)

local function say(text)
	print("ARENATEST " .. text)
end
local round = math.round
local yard = workspace:WaitForChild("SoloYard")
local middle = yard:GetPivot().Position
local mechs = workspace:WaitForChild("Mechs", 120)

-- Every sky of the kit gets the light of the new Clear sky, so the pictures are of the light that comes with this arena.
local function light()
	for _, name in { "TestAir", "TestGrade" } do
		local old = Lighting:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	Look.light()
end
local function watchSky()
	yard.Arena.Layout:GetAttributeChangedSignal("Sky"):Connect(function()
		task.wait()
		light()
	end)
end
watchSky()

local only = RaycastParams.new()
only.FilterType = Enum.RaycastFilterType.Include
only.FilterDescendantsInstances = { workspace.Terrain, yard.Arena }
local function groundAt(x, z)
	local hit = workspace:Raycast(Vector3.new(x, middle.Y + 1000, z), Vector3.yAxis * -1400, only)
	return if hit then hit.Position.Y else nil
end
-- The ground itself, without the wrecks on it.
local bare = RaycastParams.new()
bare.FilterType = Enum.RaycastFilterType.Include
bare.FilterDescendantsInstances = { workspace.Terrain }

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
local function waitForArena()
	local began = os.clock()
	repeat
		task.wait(0.25)
	until yard:GetAttribute("LiftState") == "Ready" and not ArenaLaunch.isSearching() or os.clock() - began > 180
	say(`the arena is ready: {yard:GetAttribute("LiftState")}, searching {ArenaLaunch.isSearching()}`)
end

-- 1. The lifts.
local function sights(list)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = list
	params.CollisionGroup = "Mechs"
	local seen = 0
	for _, a in list do
		for _, b in list do
			if
				a ~= b
				and not workspace:Raycast(
					a.PrimaryPart.Position,
					b.PrimaryPart.Position - a.PrimaryPart.Position,
					params
				)
			then
				seen += 1
				break
			end
		end
	end
	return seen
end
local function ride()
	local locks = yard.HangarRing.Airlocks:GetChildren()
	local squads, list = {}, {}
	for index, lock in locks do
		local platform = lock.Platform
		local floor = platform.CFrame * CFrame.new(0, platform.Size.Y / 2, 0)
		local name = if index % 8 == 3 then "giant" elseif index % 8 == 6 then "lopsided" else "small"
		local mech = make(name, floor, 1000 + index)
		if not ArenaLaunch.isAboard(lock, mech) then
			say(
				`a {name} mech doesn't count as aboard today's airlock, its middle is {round(
					(mech.PrimaryPart.Position - platform.Position).Y
				)} high`
			)
			mech:Destroy()
			name = "small"
			mech = make(name, floor, 1000 + index)
		end
		table.insert(list, mech)
		squads[index] = { airlock = lock, riders = { { model = mech } } }
	end
	local highest, count = 0, 0
	local watching = RunService.Heartbeat:Connect(function()
		count = 0
		for _, item in yard.SpawnPoints:GetDescendants() do
			if item.Name == "BlastWalls" then
				count += 1
				local box, size = item:GetBoundingBox()
				highest = math.max(highest, box.Position.Y + size.Y / 2 - middle.Y)
			end
		end
	end)
	local began = os.clock()
	local ok, problem = pcall(ArenaLaunch.launch, yard, squads)
	say(
		`{if ok then "PASS" else "FAIL"} the launch with {#squads} mechs, {round(os.clock() - began)} s {problem or ""}`
	)
	say(
		`{if count == #squads then "PASS" else "FAIL"} {count} rings of walls stand when everyone is up, the highest ends {round(
			highest
		)} above the yard's floor`
	)
	say(`with the walls {sights(list)} of {#list} mechs see a rival`)
	for _, mech in list do
		mech.PrimaryPart.Anchored = false
		mech.PrimaryPart:SetNetworkOwner(nil)
	end
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		for _, mech in list do
			MechDrive.step(mech, Vector3.zero, seconds, false, mech.PrimaryPart.CFrame.LookVector)
		end
	end)
	task.wait(8)
	say(`{if count == 0 then "PASS" else "FAIL"} {count} rings of walls are left 8 s later`)
	say(`without the walls {sights(list)} of {#list} mechs see a rival`)
	local bad = 0
	for _, mech in list do
		local root = mech.PrimaryPart
		local ground = groundAt(root.Position.X, root.Position.Z)
		local lean = math.deg(math.acos(math.clamp(root.CFrame.UpVector.Y, -1, 1)))
		if not ground or root.Position.Y < ground or lean > 25 then
			bad += 1
			say(`FAIL {mech.Name} at {root.Position}: ground {ground}, leans {round(lean)}`)
		end
	end
	say(`{if bad == 0 then "PASS" else "FAIL"} {#list - bad} of {#list} mechs stand on their lift`)
	watching:Disconnect()
	stepping:Disconnect()
	remove(list)
end

-- 2. The drives.
local LONGEST = 5000
local function legs(name)
	local list = {}
	for tour, path in Paths do
		if path.build == name then
			local points, long, first = {}, 0, nil
			for index = 1, #path.way, 2 do
				local at = Vector3.new(path.way[index], 0, path.way[index + 1])
				first = first or at
				long += if #points > 0 then (at - points[#points]).Magnitude else 0
				table.insert(points, at)
				if long > LONGEST then
					table.insert(list, { name = `{name} tour {tour}`, points = points, long = long })
					points, long = { at }, 0
				end
			end
			table.insert(list, { name = `{name} tour {tour}`, points = points, long = long })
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
	for _, hit in workspace:GetPartBoundsInBox(box, size + Vector3.new(14, 0, 14), params) do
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
		local at = Vector3.new(a.X, y, a.Z)
		run.mech = make(name, CFrame.lookAt(at, Vector3.new(b.X, y, b.Z)), 2000 + index)
		run.next, run.tilt, run.stuck, run.falls, run.low = 2, 0, 0, 0, math.huge
		table.insert(list, run.mech)
	end
	task.wait(1)
	local speed = list[1]:GetAttribute("Speed")
	say(
		`{#runs} {name} mechs start, speed {round(speed)}, size {round(list[1]:GetExtentsSize().X)} x {round(
			list[1]:GetExtentsSize().Y
		)} x {round(list[1]:GetExtentsSize().Z)}`
	)
	local began = os.clock()
	for _, run in runs do
		local root = run.mech.PrimaryPart
		root.Anchored = false
		root:SetNetworkOwner(nil)
		run.from, run.since = root.Position, began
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
			local flat = Vector3.new(position.X, 0, position.Z) - Vector3.new(middle.X, 0, middle.Z)
			while run.next < #run.points and (run.points[run.next] - flat).Magnitude < 60 do
				run.next += 1
			end
			local way = run.points[run.next] - flat
			if run.next == #run.points and way.Magnitude < 25 then
				run.done, run.took = true, now - began
				left -= 1
				continue
			end
			local lean = math.deg(math.acos(math.clamp(root.CFrame.UpVector.Y, -1, 1)))
			run.tilt = math.max(run.tilt, lean)
			if lean > 60 then
				run.falls += if run.lying then 0 else 1
				run.lying = true
			elseif lean < 30 then
				run.lying = false
			end
			MechDrive.getUp(run.mech)
			MechDrive.step(run.mech, way.Unit, seconds, false, way.Unit)
			if (position - run.from).Magnitude > 12 then
				run.from, run.since = position, now
			elseif now - run.since > 5 then
				run.stuck += 1
				say(
					`STUCK {run.name} at {round(flat.X)}, {round(position.Y - middle.Y)}, {round(flat.Z)}, step {run.next} of {#run.points}, leans {round(
						lean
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
			local hit = workspace:Raycast(position + Vector3.yAxis * 400, Vector3.yAxis * -1200, bare)
			if hit then
				run.low = math.min(run.low, position.Y - hit.Position.Y)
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

-- 3. The stage: a small, a huge and a lopsided mech inside their walls, for as long as the pictures take.
local stage = {}
local function setStage()
	local folder = Instance.new("Folder")
	folder.Name = "ArenaStage"
	folder.Parent = workspace
	for index, item in { { "small", 23 }, { "giant", 9 }, { "lopsided", 14 } } do
		local at = middle + Map.lifts[item[2]]
		local ground = CFrame.lookAt(at, Vector3.new(middle.X, at.Y, middle.Z))
		local mech = make(item[1], ground, 3000 + index)
		local ring = BlastWalls.build(folder, ground, Vector3.new(180, 176, 180), mech:GetExtentsSize().Y)
		if ring then
			BlastWalls.move(ring, 1)
			table.insert(stage, ring)
			say(
				`stage: the walls around the {item[1]} mech stand {round(ring.rise)} high, the mech {round(
					mech:GetExtentsSize().Y
				)}`
			)
		else
			say("FAIL there is no BlastWall in the kit")
		end
		folder:SetAttribute(item[1], ground)
	end
end
workspace:GetAttributeChangedSignal("ArenaStageOut"):Connect(function()
	for _, ring in stage do
		BlastWalls.move(ring, workspace:GetAttribute("ArenaStageOut"))
	end
end)

-- What the client looks at is sent to it, also far from its pilot.
local focus = Instance.new("Part")
focus.Name = "ArenaFocus"
focus.Anchored, focus.Transparency = true, 1
focus.CanCollide, focus.CanQuery, focus.CanTouch = false, false, false
focus.Parent = workspace
local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
workspace:GetAttributeChangedSignal("ArenaView"):Connect(function()
	local view = workspace:GetAttribute("ArenaView")
	local at = if typeof(view) == "number" then middle + Map.sites[view] else nil
	if typeof(view) == "string" then
		local ground = workspace.ArenaStage:GetAttribute(string.match(view, "^%w+"))
		at = ground and ground.Position
	end
	if at then
		focus.Position = at
	end
	player.ReplicationFocus = if at then focus else nil
end)

local function try(what, name)
	local ok, problem = pcall(what, name)
	if not ok then
		say(`FAIL {name or "ride"}: {problem}`)
	end
end
waitForArena()
try(ride)
local before = os.clock()
try(ArenaRotation.prepareBreak, yard)
say(`the next arena stood after {round((os.clock() - before) * 10) / 10} s`)
waitForArena()
require(ServerStorage.NewArena.Ground).compare(yard, 5000)
-- The routes were planned for this roll of the wrecks.
Look.roll(yard)
watchSky()
light()
task.wait(2)
try(drive, "small")
try(drive, "giant")
try(setStage)
say("RESULT done, the stage stands")
workspace:GetAttributeChangedSignal("ArenaMatch"):Connect(function()
	for _, mech in mechs:GetChildren() do
		if string.sub(mech.Name, 1, 4) == "Test" then
			mech:Destroy()
		end
	end
	workspace.ArenaStage:Destroy()
	try(ArenaRotation.prepareBreak, yard)
	waitForArena()
	say("ready for a real match")
end)

-- In a real match: which mechs of the others get nowhere for ten seconds.
local last = {}
while task.wait(10) do
	if workspace:GetAttribute("ArenaMatch") and yard:GetAttribute("LiftState") == "Raised" then
		local still, all, lines = 0, 0, {}
		for _, mech in mechs:GetChildren() do
			local root = mech:IsA("Model") and mech.PrimaryPart
			if root and not root.Anchored then
				all += 1
				local was = last[mech]
				if was and (root.Position - was).Magnitude < 25 then
					still += 1
					local at = root.Position - middle
					table.insert(lines, `{round(at.X)},{round(at.Z)}`)
				end
				last[mech] = root.Position
			end
		end
		say(`match: {all} mechs, {still} moved less than 25 studs in 10 s: {table.concat(lines, " ")}`)
	end
end
