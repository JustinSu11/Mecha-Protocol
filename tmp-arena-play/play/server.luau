-- Test only, never part of the game. Runs by itself in Play once the new arena stands in Edit (attribute ArenaTrial). The
-- game's own start is off, so nothing else happens. Prints lines that start with ARENATEST: 0. The game's own change of wrecks
-- between two matches. 1. Do mechs still stand and walk cleanly 24,000 studs from the middle of the world? 2. Small and huge
-- mechs drive to all 32 lift places and all sites. 3. 32 bots fight, and the ones that get nowhere are named. 4. Views.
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
local Scenes = require(Trial.scenes)
local Critic = require(Trial.critic)
local Look = require(ServerStorage.NewArena.Look)
local Map = require(ServerStorage.NewArena.Map)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local ArenaRotation = require(Server.ArenaRotation)
local ArenaWays = require(Server.ArenaWays)
local BlastWalls = require(Server.BlastWalls)
local BotBrain = require(Server.BotBrain)
local BotBuilds = require(Server.BotBuilds)
local Bots = require(Server.Bots)
local Collisions = require(Server.Collisions)
local MechAssembly = require(Server.MechAssembly)
local MechHealth = require(Server.MechHealth)

local V = Vector3.new
local round = math.round
local function say(text)
	print("ARENATEST " .. text)
end
local yard = workspace:WaitForChild("SoloYard")
local middle = yard.Arena:GetAttribute("Middle")
local mechs = Instance.new("Folder")
mechs.Name = "Mechs"
mechs.Parent = workspace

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
	for index, x in { 0, 24200 } do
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
				local step = if #points > 0 then (at - points[#points]).Magnitude else 1
				if step < 1 then
					continue
				end
				long += if #points > 0 then step else 0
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
	local near = if name == "giant" then 60 else 150
	local began = os.clock()
	for _, run in runs do
		letGo(run.mech)
		run.from, run.since = run.mech.PrimaryPart.Position, 0
	end
	local left = #runs
	-- Seconds of the simulation, because a mech isn't stuck while the whole of Studio stands still.
	local now = 0
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		now += seconds
		for _, run in runs do
			local root = run.mech.PrimaryPart
			if not root then
				-- Deleted, most likely because it fell under FallenPartsDestroyHeight.
				if not run.lost then
					run.lost, run.stuck = true, run.stuck + 1
					left -= if run.done then 0 else 1
					run.done = false
					say(`LOST {run.name} at step {run.next} of {#run.points}`)
				end
				continue
			end
			if run.done then
				MechDrive.step(run.mech, Vector3.zero, seconds, false, root.CFrame.LookVector)
				continue
			end
			local position = root.Position
			local flat = flatOf(position) - flatOf(middle)
			while run.next < #run.points and (run.points[run.next] - flat).Magnitude < near do
				run.next += 1
			end
			local way = run.points[run.next] - flat
			if run.next == #run.points and way.Magnitude < 60 then
				run.done, run.took = true, now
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
				-- Two test mechs whose ways cross don't make way for each other. That says nothing about the arena.
				local met = false
				for _, other in runs do
					local body = other ~= run and other.mech.PrimaryPart
					met = met or body and (body.Position - position).Magnitude < 420 or false
				end
				run.stuck += if met then 0 else 1
				say(
					`{if met then "MET another" else "STUCK"} {run.name} at {round(flat.X)}, {round(
						position.Y - middle.Y
					)}, {round(flat.Z)}, step {run.next} of {#run.points}, leans {round(tilt)}, touches: {touched(
						run.mech
					)}`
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
-- 16 is what the speed limits are for. Set ArenaBots on Workspace in Edit for another number.
local BOTS, FIGHT = workspace:GetAttribute("ArenaBots") or 16, 150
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
			if not ground or at.Y < ground then
				under += 1
				table.insert(
					lines,
					`{mech.Name} at {round(at.X - middle.X)}, {round(at.Y - middle.Y)}, {round(at.Z - middle.Z)}, UNDER the ground at {round(
						(ground or -9999) - middle.Y
					)}`
				)
			end
			lying += if lean(root) > 60 then 1 else 0
			local was = last[mech]
			if was and (at - was).Magnitude < 40 then
				still += 1
				stuck[mech.Name] = (stuck[mech.Name] or 0) + 1
				table.insert(
					lines,
					`{mech.Name} at {round(at.X - middle.X)}, {round(at.Z - middle.Z)}, nearest rival {round(near)}, touches {touched(
						mech
					)}, speed {round(mech:GetAttribute("Speed") or 0)}, {round(MechHealth.condition(mech) * 100)}% whole{if mech:GetAttribute(
							"Repairing"
						)
						then ", repairing"
						else ""}`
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

-- A pilot and a mech beside one object, to judge its size by (play/scenes.luau). First set ArenaStop, so no bot walks in.
local cast = {}
local function standing(place, one)
	local at = place * V(one[1], 0, one[2])
	local ground = V(at.X, groundAt(at.X, at.Z), at.Z)
	return CFrame.lookAt(ground, ground + place:VectorToWorldSpace(V(one[3], 0, one[4])))
end
local function bodyFor()
	local folder = ServerStorage:FindFirstChild("PilotLooks")
	local look = folder and folder:GetChildren()[1]
	if look then
		return look:Clone()
	end
	local suit = Instance.new("HumanoidDescription")
	for _, name in { "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg" } do
		suit[name .. "Color"] = Color3.fromRGB(224, 110, 30)
	end
	suit.HeadColor = Color3.fromRGB(217, 162, 124)
	return Players:CreateHumanoidModelFromDescriptionAsync(suit, Enum.HumanoidRigType.R15)
end
local usual = nil
-- The bot whose mech is closest to 100 studs tall, the usual size.
local function usualBot()
	if not usual then
		local closest = math.huge
		for index, build in BotBuilds.list do
			local mech = MechAssembly.create(build, CFrame.identity)
			local tall = mech:GetExtentsSize().Y
			mech:Destroy()
			if math.abs(tall - 100) < closest then
				closest, usual = math.abs(tall - 100), index
			end
		end
	end
	return usual
end
-- Where the wreck of a scene stands: the middle of its ground, turned like it.
local function placeOf(plan)
	local object
	for _, model in yard.Arena[if plan.fixed then "Landmarks" else "Layout"]:GetChildren() do
		if (model:GetAttribute("ModuleId") or model.Name) == plan.piece then
			object = model
			break
		end
	end
	if not object then
		-- This match left it out, so it stands in for the one at site 10.
		object = Look.swap(yard, 10, plan.piece)
		task.wait(3)
	end
	-- Only its turn around the upright counts, and the ground says how high everything stands.
	local pivot = object:GetPivot()
	local way = pivot.LookVector
	return CFrame.lookAt(pivot.Position, pivot.Position + V(way.X, 0, way.Z))
end
local function perform(name, plan, place)
	for _, thing in cast do
		thing:Destroy()
	end
	table.clear(cast)
	for index, one in plan.mechs do
		local build = BotBuilds.painted(BotBuilds.list[usualBot()], BotBuilds.COATS[(index + 2) % #BotBuilds.COATS + 1])
		-- The foot models end about 2 studs over the lowest point of a leg, so without this the mech floats in a picture.
		local mech = MechAssembly.create(build, standing(place, one) - V(0, 2, 0))
		mech.Name = "SceneMech" .. index
		mech:SetAttribute("Squad", 9000 + index)
		mech.PrimaryPart.Anchored = true
		mech.Parent = mechs
		table.insert(cast, mech)
		say(`scene {name}: the mech is {round(mech:GetExtentsSize().Y)} studs tall`)
	end
	for _, one in plan.pilots do
		local body = bodyFor()
		body.Name = "ScenePilot"
		local at = standing(place, one)
		body:PivotTo(at)
		local box, size = body:GetBoundingBox()
		body:PivotTo(body:GetPivot() + Vector3.yAxis * (at.Position.Y - box.Position.Y + size.Y / 2))
		local humanoid = body:FindFirstChildOfClass("Humanoid")
		if humanoid then
			humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		end
		body:FindFirstChild("HumanoidRootPart").Anchored = true
		body.Parent = workspace
		table.insert(cast, body)
		say(`scene {name}: the pilot is {string.format("%.1f", size.Y)} studs tall`)
	end
end
local function scene(name)
	local plan = assert(Scenes[name], `there is no scene {name}`)
	local place = placeOf(plan)
	perform(name, plan, place)
	local from, at = place * plan.from, place * plan.at
	from = V(from.X, groundAt(from.X, from.Z) + plan.from.Y, from.Z)
	at = V(at.X, from.Y - plan.from.Y + plan.at.Y, at.Z)
	focus.Position = from
	workspace:SetAttribute("ViewAt", at)
	workspace:SetAttribute("ViewWide", plan.wide)
	workspace:SetAttribute("ViewFrom", from)
end

-- The places that the critic saw as drawings, with the same wrecks on the same sites: "crit:near". "look:near" leaves
-- out the mech and the pilot, for the speed test.
local rolled
local function critic(name, alone)
	local plan = assert(Critic.views[name], `the critic has no view {name}`)
	if rolled ~= plan.roll then
		rolled = plan.roll
		Look.critic(yard, Critic.rolls[plan.roll])
	end
	if not alone then
		perform(name, plan, CFrame.new(middle))
	end
	local from = middle + plan.from
	-- The camera of a player's mech never ends up in the ground.
	from = V(from.X, math.max(from.Y, (groundAt(from.X, from.Z) or from.Y) + 5), from.Z)
	focus.Position = from
	workspace:SetAttribute("ViewAt", middle + plan.at)
	workspace:SetAttribute("ViewWide", plan.wide)
	workspace:SetAttribute("ViewFrom", from)
end

-- A mech that walks to a place the way bots do, with the camera behind it: ArenaWalk = Vector3 from the arena's middle.
workspace:GetAttributeChangedSignal("ArenaWalk"):Connect(function()
	local to = workspace:GetAttribute("ArenaWalk")
	if typeof(to) ~= "Vector3" then
		return
	end
	local goal = V(middle.X + to.X, groundAt(middle.X + to.X, middle.Z + to.Z), middle.Z + to.Z)
	local start, nearest = nil, math.huge
	for _, lift in Map.lifts do
		local gap = (flatOf(middle + lift) - flatOf(goal)).Magnitude
		if gap > 1200 and gap < nearest then
			start, nearest = middle + lift, gap
		end
	end
	local mech = make("small", CFrame.lookAt(start, V(goal.X, start.Y, goal.Z)), 9500)
	mech.Name = "Walker"
	task.wait(1)
	letGo(mech)
	workspace:SetAttribute("ArenaView", "Walker")
	local began = os.clock()
	local step
	step = RunService.PreSimulation:Connect(function(seconds)
		local at = mech.PrimaryPart.Position
		local gap = flatOf(goal) - flatOf(at)
		if gap.Magnitude < 80 or os.clock() - began > 90 then
			step:Disconnect()
			mech.PrimaryPart.Anchored = true
			say(`the walker stopped {round(gap.Magnitude)} studs from its goal after {round(os.clock() - began)} s`)
			return
		end
		local spot = ArenaWays.toward(mech, at, goal, os.clock()) or goal
		local way = (flatOf(spot) - flatOf(at)).Unit
		MechDrive.getUp(mech)
		MechDrive.step(mech, way, seconds, false, way)
	end)
end)

-- A mech of the usual size walks straight through a wreck and crushes what is under it: ArenaCrush = "town", "refinery" or "arch".
-- The player's side counts what broke.
workspace:GetAttributeChangedSignal("ArenaCrush"):Connect(function()
	local plan = Scenes.crush[workspace:GetAttribute("ArenaCrush") or ""]
	if not plan then
		return
	end
	local place = placeOf(plan)
	local function ground(at)
		local spot = place * at
		return V(spot.X, groundAt(spot.X, spot.Z) + at.Y, spot.Z)
	end
	local start, goal = ground(plan.start), ground(plan.goal)
	local mech = MechAssembly.create(
		BotBuilds.painted(BotBuilds.list[usualBot()], BotBuilds.COATS[1]),
		CFrame.lookAt(start, V(goal.X, start.Y, goal.Z))
	)
	mech.Name = "Crusher"
	mech:SetAttribute("Squad", 9700)
	mech.PrimaryPart.Anchored = true
	mech.Parent = mechs
	local from = ground(plan.from)
	focus.Position = from
	workspace:SetAttribute("ViewAt", ground(plan.at))
	workspace:SetAttribute("ViewWide", plan.wide)
	workspace:SetAttribute("ViewFrom", from)
	-- Time for the small things to appear, and for a picture before.
	task.wait(8)
	workspace:SetAttribute("ArenaCrushing", true)
	task.wait(1)
	letGo(mech)
	local began, moved, last = os.clock(), os.clock(), start
	while mech.PrimaryPart and os.clock() - began < 60 do
		local seconds = RunService.PreSimulation:Wait()
		local at = mech.PrimaryPart.Position
		local gap = flatOf(goal) - flatOf(at)
		if gap.Magnitude < 60 then
			break
		end
		if (at - last).Magnitude > 30 then
			last, moved = at, os.clock()
		elseif os.clock() - moved > 5 then
			say(`STUCK the crusher, {round(gap.Magnitude)} studs before its goal, touches: {touched(mech)}`)
			break
		end
		MechDrive.getUp(mech)
		MechDrive.step(mech, gap.Unit, seconds, false, gap.Unit)
	end
	say(`the crusher walked for {round(os.clock() - began)} s`)
	mech.PrimaryPart.Anchored = true
	task.wait(2)
	workspace:SetAttribute("ArenaCrushing", nil)
	workspace:SetAttribute("ArenaCrush", nil)
	task.wait(20)
	MechDrive.forget(mech)
	mech:Destroy()
end)

-- The walls around the lifts at the start: ArenaWalls = true puts them up around the first eight lift places, with a mech in
-- each, and false lets them sink. The player's side shows them where they stand first, so nobody sees them move here.
local rings, boxes, riders = {}, {}, {}
workspace:GetAttributeChangedSignal("ArenaWalls"):Connect(function()
	local up = workspace:GetAttribute("ArenaWalls")
	if up then
		for index = 1, 8 do
			local at = middle + Map.lifts[index]
			local ground = CFrame.lookAt(at, V(middle.X, at.Y, middle.Z))
			local mech = make("small", ground, 9600 + index)
			table.insert(riders, mech)
			local lift = Instance.new("Model")
			lift.Name = "TestLift" .. index
			local ring = BlastWalls.build(lift, ground, V(180, 176, 180), mech:GetExtentsSize().Y)
			BlastWalls.move(ring, 1)
			lift.Parent = yard.Arena
			table.insert(rings, ring)
			table.insert(boxes, lift)
			-- What keeps a wall from standing on the ground: how far its foot is off it at the four sides.
			local gaps = {}
			for _, side in { V(190, 0, 0), V(-190, 0, 0), V(0, 0, 190), V(0, 0, -190) } do
				local foot = ground * side
				table.insert(gaps, round((groundAt(foot.X, foot.Z) or -9999) - at.Y))
			end
			say(
				`walls {index}: {round(ring.rise)} studs high, the mech is {round(mech:GetExtentsSize().Y)}, the ground under the four sides is {table.concat(
					gaps,
					", "
				)} studs off the lift's`
			)
		end
	elseif #rings > 0 then
		local began = os.clock()
		BlastWalls.drop(rings)
		while rings[1].model.Parent and os.clock() - began < 10 do
			task.wait(0.5)
			say(
				`walls after {string.format("%.1f", os.clock() - began)} s: {round(
					rings[1].root.Position.Y - rings[1].up.Position.Y
				)} studs below their full height`
			)
		end
		for _, lift in boxes do
			lift:Destroy()
		end
		remove(riders)
		table.clear(rings)
		table.clear(boxes)
	end
end)

-- The closing edge on hilly ground: ArenaClosing = the view "hill", "pit" or "ring". The circle stands still for 25 seconds,
-- so there is time for a picture, and then closes in on the arena's middle.
local EDGES = {
	hill = { radius = 5000, turn = -5.76 },
	pit = { radius = 6000, turn = -1.117 },
	ring = { radius = 700, turn = 0 },
}
workspace:GetAttributeChangedSignal("ArenaClosing"):Connect(function()
	local state = ReplicatedStorage:FindFirstChild("MatchState")
	if not state then
		state = Instance.new("Folder")
		state.Name = "MatchState"
		state.Parent = ReplicatedStorage
	end
	local plan = EDGES[workspace:GetAttribute("ArenaClosing") or ""]
	if not plan then
		state:SetAttribute("CloseMiddle", nil)
		player:SetAttribute("Watching", nil)
		return
	end
	player:SetAttribute("Watching", "Bot1")
	state:SetAttribute("CloseStart", plan.radius)
	state:SetAttribute("CloseFinal", 700)
	state:SetAttribute("CloseMovesAt", workspace:GetServerTimeNow() + 25)
	state:SetAttribute("CloseMiddle", middle)
	-- From the height of a cockpit, 350 studs inside the edge, along it.
	local way = V(math.cos(plan.turn), 0, math.sin(plan.turn))
	local side = V(way.Z, 0, -way.X)
	local from = middle + way * (plan.radius - 350) - side * 500
	local at = middle + way * plan.radius + side * 700
	focus.Position = from
	workspace:SetAttribute("ViewAt", V(at.X, groundAt(at.X, at.Z) + 60, at.Z))
	workspace:SetAttribute("ViewWide", 76)
	workspace:SetAttribute("ViewFrom", V(from.X, groundAt(from.X, from.Z) + 120, from.Z))
end)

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
	local how, drawn = string.match(tostring(view), "^(%a+):([%w_]+)$")
	if how == "crit" or how == "look" then
		critic(drawn, how == "look")
		return
	end
	local shown = typeof(view) == "string" and string.match(view, "^scene:(%w+)$")
	if shown then
		scene(shown)
		return
	end
	-- "walls:3" shows the walls around lift 3 from outside, "in:3" from over the mech's shoulder.
	local where, number = string.match(tostring(view), "^(%a+):(%d+)$")
	if where then
		local lift = middle + Map.lifts[tonumber(number)]
		local ground = CFrame.lookAt(lift, V(middle.X, lift.Y, middle.Z))
		local from = ground * (if where == "in" then V(40, 125, 165) else V(420, 330, -560))
		focus.Position = from
		workspace:SetAttribute("ViewAt", ground * (if where == "in" then V(0, 80, -180) else V(0, 40, 0)))
		workspace:SetAttribute("ViewWide", 70)
		workspace:SetAttribute("ViewFrom", from)
		return
	end
	local from, at, wide = Look.view(yard, tonumber(view) or view)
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
-- How long a server takes until the saved ground stands under every lift place.
do
	local missing
	repeat
		missing = 0
		for _, lift in Map.lifts do
			missing += if groundAt(middle.X + lift.X, middle.Z + lift.Z) then 0 else 1
		end
		if missing > 0 then
			task.wait()
		end
	until missing == 0 or workspace.DistributedGameTime > 120
	say(
		`the ground stands under {#Map.lifts - missing} of {#Map.lifts} lift places {string.format(
			"%.1f",
			workspace.DistributedGameTime
		)} s after the server started`
	)
end
task.wait(5)
-- The change of wrecks between two matches, until the sky is the clear one that the pictures need.
local function change()
	for turn = 1, 8 do
		local slowest = 0
		local beat = RunService.Heartbeat:Connect(function(seconds)
			slowest = math.max(slowest, seconds)
		end)
		local began = os.clock()
		ArenaRotation.prepareBreak(yard)
		beat:Disconnect()
		local layout = yard.Arena.Layout
		local wrong = 0
		for index, slot in layout:GetChildren() do
			local site = middle + Map.sites[slot:GetAttribute("Slot") or index]
			wrong += if (slot:GetPivot().Position - site).Magnitude > 1 then 1 else 0
		end
		local sky = layout:GetAttribute("Sky")
		say(
			`change {turn}: {#layout:GetChildren()} wrecks, {wrong} off their site, sky {sky}, {string.format(
				"%.1f",
				os.clock() - began
			)} s, the slowest step {round(slowest * 1000)} ms, {round(gcinfo() / 1024)} MB of scripts`
		)
		if sky == "Clear" and turn > 1 then
			break
		end
	end
	-- The drives below were planned on this one.
	Look.roll(yard)
end
say("starts")
try(change)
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

-- Which mechs a graphics level still draws: ArenaRow = true puts the same mech at these distances from the camera, from left
-- to right, high over the arena, so that nothing hides them.
workspace:GetAttributeChangedSignal("ArenaRow"):Connect(function()
	local from = middle + V(0, 3000, 0)
	for index, far in { 300, 500, 800, 1000, 1200, 1600, 2000 } do
		local at = from + V((index - 4) * 0.17 * far, -50, -math.sqrt(1 - ((index - 4) * 0.17) ^ 2) * far)
		local mech = MechAssembly.create(
			BotBuilds.painted(BotBuilds.list[usualBot()], BotBuilds.COATS[index % #BotBuilds.COATS + 1]),
			CFrame.lookAt(at, V(from.X, at.Y, from.Z))
		)
		mech.Name = "RowMech" .. far
		mech:SetAttribute("Squad", 9100 + index)
		mech.PrimaryPart.Anchored = true
		mech.Parent = mechs
		say(
			`row: {mech.Name} is {round((mech:GetPivot().Position - from).Magnitude)} studs off, number {index} from the left`
		)
	end
	focus.Position = from
	workspace:SetAttribute("ViewAt", from + V(0, 0, -100))
	workspace:SetAttribute("ViewWide", 74)
	workspace:SetAttribute("ViewFrom", from)
end)

-- 5. Speed, only when the PC is quiet: set the attribute ArenaSpeed on Workspace to the views, such as "low giant". The bots
-- fight on meanwhile. The player's side measures each view with everything, without the wrecks and without the mechs, three
-- times in turn.
workspace:GetAttributeChangedSignal("ArenaSpeed"):Connect(function()
	local views = workspace:GetAttribute("ArenaSpeed")
	if not views then
		return
	end
	for _, view in string.split(views, " ") do
		workspace:SetAttribute("ArenaView", view)
		task.wait(3)
		for turn = 1, 3 do
			for _, mode in { "everything", "no wrecks", "no small things", "no mechs" } do
				workspace:SetAttribute("SpeedOf", `{view}, {mode}, {turn}`)
				task.wait(5)
			end
		end
	end
	workspace:SetAttribute("SpeedOf", nil)
	workspace:SetAttribute("ArenaSpeed", nil)
	say(
		`SPEED done with {#targets()} mechs, the server uses {round(game:GetService("Stats"):GetTotalMemoryUsageMb())} MB`
	)
end)
