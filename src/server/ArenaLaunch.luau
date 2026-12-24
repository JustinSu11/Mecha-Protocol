--!strict
-- The match controller owns readiness and calls launch once with the locked-in roster.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local Hatch = require(script.Parent.Hatch)
local LiftSites = require(script.Parent.LiftSites)
local Lifts = require(script.Parent.Lifts)
local ReadyCheck = require(script.Parent.ReadyCheck)
local SpawnPlan = require(script.Parent.SpawnPlan)

-- How high above the platform a mech's pivot can be while it stands on it, in studs. A bigger mech's can be higher.
local HIGHEST = 147
-- Seconds the last part of the ride takes, up into the arena. The arrivals in src/client/LookShows.luau end within it.
local RISE = 4.5
-- Seconds the doors of the airlocks take to shut, and the platforms to go down.
local SHUT, SINK = 2, 5
-- In the yard, mechs in the air come down to the floor first. Both ways take equally long.
local SET_DOWN, YARD_SINK = 3, 4
-- How much wider than the mech its hatch in the yard is, in studs.
local HATCH_ROOM = 12

local Launch = {}
export type Rider = { model: Model, player: Player? }
export type Squad = { airlock: Model, riders: { Rider } }
-- `start` is where the mech was, and `stand` where it stands on the floor of the yard. In an airlock it stands already.
type Passenger = {
	model: Model,
	root: BasePart,
	anchored: boolean,
	offset: CFrame,
	start: CFrame,
	stand: CFrame?,
	hatch: Hatch.Hatch?,
}
type Trip = {
	leaves: { BasePart },
	source: BasePart,
	platform: BasePart,
	hatch: BasePart,
	passengers: { Passenger },
}

local lifts: { Lifts.Lift } = {}
-- Where a lift can come up in the arena as it is now, or nothing while the search still runs.
local sites: { CFrame }? = nil
local surveys = 0

local function group(parent: Instance, name: string): Model
	local item = parent:FindFirstChild(name)
	assert(item and item:IsA("Model"), `Missing {name}`)
	return item
end

local function part(parent: Instance, name: string): BasePart
	local p = parent:FindFirstChild(name)
	assert(p and p:IsA("BasePart") and p.Anchored, `Missing anchored {parent.Name}.{name}`)
	return p
end

local function home(p: BasePart): CFrame
	local frame = p:GetAttribute("Home")
	if typeof(frame) == "CFrame" then
		return frame
	end
	p:SetAttribute("Home", p.CFrame)
	return p.CFrame
end

-- Moves a platform or a leaf of the door with everything that hangs directly under it in the model, such as tread plates or
-- the modeled side of a leaf.
local function moveWhole(p: BasePart, goal: CFrame)
	local delta = goal * home(p):Inverse()
	for _, detail in p:GetChildren() do
		if detail:IsA("BasePart") then
			detail.CFrame = delta * home(detail)
		end
	end
	p.CFrame = goal
end

-- Whether this is a place in the hangar's yard and no airlock. Since Justin's choice of 2026-12-24, a map with a yard has no
-- airlocks: mechs sink into the ground from wherever they are in the yard. These places are only where bots wait.
function Launch.isInYard(airlock: Model): boolean
	return airlock:FindFirstChild("HangarDoor") == nil
end

-- The leaves of an airlock's door. HangarDoor is the one that reaches the floor.
local function leavesOf(lock: Model): { BasePart }
	if Launch.isInYard(lock) then
		return {}
	end
	local leaves = { part(lock, "HangarDoor") }
	for _, item in lock:GetChildren() do
		local name: string = item.Name
		if name == "DoorLeaf" and item:IsA("BasePart") then
			table.insert(leaves, item)
		end
	end
	return leaves
end

-- `shut` goes from 0, with the way out free, to 1.
local function moveDoor(leaves: { BasePart }, shut: number)
	for _, leaf in leaves do
		local index = leaf:GetAttribute("Leaf")
		local drop = DockPlan.leafDrop(if type(index) == "number" then index else 1, #leaves, leaf.Size.Y, shut)
		moveWhole(leaf, home(leaf) - Vector3.yAxis * drop)
	end
end

local function depth(yard: Model): number
	local value = yard:GetAttribute("LiftDepth")
	assert(typeof(value) == "number" and value >= 160, "Shallow lift shaft")
	return value
end

-- Where a mech rides on its platform, with its pivot `height` above the middle of it. Squads stand side by side, `spacing`
-- studs apart, facing forward.
local function laneOf(model: Model, height: number, lane: number, lanes: number, spacing: number): CFrame
	local box = model:GetBoundingBox()
	-- A mech's pivot doesn't have to be in its middle.
	local middle = model:GetPivot():PointToObjectSpace(box.Position)
	local across = (lane - (lanes + 1) / 2) * spacing
	return CFrame.new(across - middle.X, height, -middle.Z)
end

-- A round hatch that a mech fits through.
local function hatchWidth(model: Model): number
	local _, size = model:GetBoundingBox()
	return math.sqrt(size.X ^ 2 + size.Z ^ 2) + HATCH_ROOM
end

-- How far a mech's pivot is above the ground when it stands on it, as MechAssembly puts it there.
local function standHeight(model: Model): number
	local height = model:GetAttribute("Height")
	assert(typeof(height) == "number", `{model.Name} has no height`)
	return height + 2
end

-- Where a mech stands upright on the floor of the yard, right below where it is now. One above the stage comes down beside it.
local function standAt(yard: Model, model: Model, floor: number): CFrame
	local pivot = model:GetPivot()
	local at = Vector3.new(pivot.Position.X, floor + standHeight(model), pivot.Position.Z)
	local middle, stage = yard:GetAttribute("HangarMiddle"), group(yard, "HangarRing"):GetAttribute("StageRadius")
	if typeof(middle) == "Vector3" and typeof(stage) == "number" then
		local out = (at - middle) * Vector3.new(1, 0, 1)
		local least = stage + hatchWidth(model) / 2
		if out.Magnitude < least then
			at += (if out.Magnitude > 0.01 then out.Unit else Vector3.xAxis) * (least - out.Magnitude)
		end
	end
	local look = pivot.LookVector * Vector3.new(1, 0, 1)
	return if look.Magnitude > 0.01 then CFrame.lookAt(at, at + look) else CFrame.new(at)
end

-- Whether a mech or pilot goes down with the airlock's floor, or is down there already.
function Launch.isOver(airlock: Model, model: Model): boolean
	local source = part(airlock, "Platform")
	local pos = home(source):PointToObjectSpace(model:GetPivot().Position)
	local highest = HIGHEST + 2 * MechSize.beyond(model)
	return math.abs(pos.X) <= source.Size.X / 2 and math.abs(pos.Z) <= source.Size.Z / 2 and pos.Y <= highest
end

-- The ready check uses this too, so a squad that counts as ready always passes the launch checks.
function Launch.isAboard(airlock: Model, model: Model): boolean
	local above = home(part(airlock, "Platform")):PointToObjectSpace(model:GetPivot().Position).Y
	return above >= 0 and Launch.isOver(airlock, model)
end

-- Whether a mech stands in front of the airlock, such as when the first one inside blocks the way.
function Launch.isAtDoor(airlock: Model, model: Model): boolean
	local door = part(airlock, "HangarDoor")
	local pos = home(door):PointToObjectSpace(model:GetPivot().Position)
	return ReadyCheck.isAtDoor(pos.X, pos.Z, door.Size.X, MechSize.beyond(model))
end

-- Called only in an empty arena, after the previous roster has been returned.
function Launch.reset(yard: Model)
	assert(yard:GetAttribute("LiftState") ~= "Launching", "Launch in progress")
	yard:SetAttribute("WeaponsEnabled", false)
	if #lifts == 0 then
		lifts = Lifts.take(yard)
	end
	for _, lift in lifts do
		Lifts.remove(lift)
	end
	for _, lock in group(group(yard, "HangarRing"), "Airlocks"):GetChildren() do
		local source = part(lock, "Platform")
		moveWhole(source, home(source))
		moveDoor(leavesOf(lock :: Model), 0)
	end
	yard:SetAttribute("LiftState", "Ready")
end

-- Looks for places where a lift can come up. Call it when the new arena stands. It takes a few seconds.
function Launch.survey(yard: Model)
	surveys += 1
	local mine = surveys
	sites = nil
	task.spawn(function()
		local ok, found = pcall(LiftSites.find, yard, lifts[1].half)
		if not ok then
			warn(`The search for lift places failed: {found}`)
		end
		if mine == surveys then
			-- Without places the launch fails and a new break builds another arena, so nobody waits forever.
			sites = if ok then found else {}
		end
	end)
end

-- Whether the search still runs. A launch has to wait for it: on a new server a quick player is ready before it is done.
function Launch.isSearching(): boolean
	return sites == nil
end

-- A place for each squad, all over the arena and about equally far apart.
local function choosePlaces(yard: Model, count: number): { CFrame }
	local found = sites
	assert(found, "Still looking for places for the lifts")
	assert(#found >= count, `Found only {#found} places for {count} lifts`)
	local middle = yard:GetPivot()
	local spots: { SpawnPlan.Spot } = {}
	for index, site in found do
		local offset = middle:PointToObjectSpace(site.Position)
		spots[index] = { x = offset.X, z = offset.Z }
	end
	local places: { CFrame } = {}
	for squad, index in SpawnPlan.spread(spots, count) do
		places[squad] = found[index]
	end
	return places
end

local function travel(trips: { Trip }, seconds: number, move: (Trip, number) -> ())
	-- One clock and one final update for the whole roster, even on slow frames.
	local elapsed = 0
	repeat
		elapsed += RunService.Heartbeat:Wait()
		local t = math.min(1, elapsed / seconds)
		local amount = t * t * (3 - 2 * t)
		for _, trip in trips do
			move(trip, amount)
		end
	until elapsed >= seconds
end

-- Moves each passenger who is still there to where `at` says.
local function place(trip: Trip, at: (Passenger) -> CFrame)
	for _, passenger in trip.passengers do
		if passenger.root.Parent and passenger.model.Parent then
			passenger.model:PivotTo(at(passenger))
		end
	end
end

-- Opens a hatch under each mech in the yard.
local function openHatches(trips: { Trip })
	for _, trip in trips do
		for _, passenger in trip.passengers do
			if passenger.stand then
				local model = passenger.model
				local middle = model:GetPivot():PointToObjectSpace(model:GetBoundingBox().Position)
				local at = passenger.stand * Vector3.new(middle.X, 0, middle.Z)
				passenger.hatch = Hatch.open(at - Vector3.yAxis * standHeight(model), hatchWidth(model))
			end
		end
	end
end

local function carry(trip: Trip, frame: CFrame)
	place(trip, function(passenger)
		return frame * passenger.offset
	end)
end

local function closeHatches(trips: { Trip })
	for _, trip in trips do
		for _, passenger in trip.passengers do
			if passenger.hatch then
				Hatch.close(passenger.hatch)
				passenger.hatch = nil
			end
		end
	end
end

-- `sweep` takes out whoever got into an airlock too late. It runs when the doors have shut, and once more when the
-- platforms are down, because a player's own device hears of the door a moment later.
function Launch.launch(yard: Model, squads: { Squad }, sweep: () -> ())
	assert(yard:GetAttribute("LiftState") == "Ready" and #squads > 0, "No launch ready")
	local down = Vector3.yAxis * depth(yard)
	assert(#squads <= #lifts, "The map has fewer lifts than squads")
	local places = choosePlaces(yard, #squads)
	-- Only the levels for squads have it.
	local spacing = yard:GetAttribute("LaneSpacing")
	local trips: { Trip } = {}
	local aboard: { [Model]: boolean } = {}
	local used: { [Model]: boolean } = {}
	for i, squad in squads do
		local lock = squad.airlock
		-- In the yard, a squad of bots can wait in a place that a squad of players has too.
		local isInYard = Launch.isInYard(lock)
		assert(
			lock.Parent == group(group(yard, "HangarRing"), "Airlocks")
				and (isInYard or not used[lock])
				and #squad.riders > 0,
			"Invalid airlock"
		)
		used[lock] = true
		local source = part(lock, "Platform")
		local floor = home(source).Position.Y + source.Size.Y / 2
		local platform = lifts[i].platform
		assert(platform.Size.X >= source.Size.X and platform.Size.Z >= source.Size.Z, "Undersized lift")
		local passengers: { Passenger } = {}
		-- Everyone gets the lane closest to where they stand, so nobody crosses over.
		table.sort(squad.riders, function(a: Rider, b: Rider)
			local frame = home(source)
			local left = frame:PointToObjectSpace(a.model:GetPivot().Position).X
			return left < frame:PointToObjectSpace(b.model:GetPivot().Position).X
		end)
		for lane, rider in squad.riders do
			local model = rider.model
			local root = model.PrimaryPart
			assert(root and not aboard[model], "Missing or duplicate mech")
			assert(isInYard or Launch.isAboard(lock, model), "Rider outside airlock")
			local start = model:GetPivot()
			local offset = home(source):ToObjectSpace(start)
			if isInYard then
				local height = platform.Size.Y / 2 + standHeight(model)
				offset = laneOf(model, height, lane, #squad.riders, if typeof(spacing) == "number" then spacing else 0)
			elseif typeof(spacing) == "number" then
				offset = laneOf(model, offset.Position.Y, lane, #squad.riders, spacing)
			end
			aboard[model] = true
			table.insert(passengers, {
				model = model,
				root = root,
				anchored = root.Anchored,
				offset = offset,
				start = start,
				stand = if isInYard then standAt(yard, model, floor) else nil,
			})
		end
		trips[i] = {
			leaves = leavesOf(lock),
			source = source,
			platform = platform,
			hatch = lifts[i].hatch,
			passengers = passengers,
		}
	end

	yard:SetAttribute("LiftState", "Launching")
	local ok, problem = pcall(function()
		for index, trip in trips do
			Lifts.place(yard, lifts[index], places[index])
			trip.platform.CFrame = home(trip.platform) - down
		end
		for index, trip in trips do
			for j, passenger in trip.passengers do
				passenger.root.Anchored = true
				local player = squads[index].riders[j].player
				if player and workspace.StreamingEnabled then
					task.spawn(function()
						local loaded, message = pcall(function()
							player:RequestStreamAroundAsync(home(trip.platform).Position, 8)
						end)
						if not loaded then
							warn("Spawn streaming request failed", message)
						end
					end)
				end
			end
		end
		local isInYard = Launch.isInYard(squads[1].airlock)
		openHatches(trips)
		travel(trips, if isInYard then SET_DOWN else SHUT, function(trip, t)
			if isInYard then
				place(trip, function(passenger)
					return passenger.start:Lerp(passenger.stand or passenger.start, t)
				end)
			else
				moveDoor(trip.leaves, t)
			end
		end)
		sweep()
		travel(trips, if isInYard then YARD_SINK else SINK, function(trip, t)
			if isInYard then
				place(trip, function(passenger)
					return (passenger.stand or passenger.start) - down * t
				end)
			else
				local frame = home(trip.source) - down * t
				moveWhole(trip.source, frame)
				carry(trip, frame)
			end
		end)
		task.wait(2)
		sweep()
		for _, trip in trips do
			carry(trip, home(trip.platform) - down)
		end
		closeHatches(trips)
		travel(trips, 1.5, function(trip, t)
			trip.hatch.CFrame = home(trip.hatch) * CFrame.new((trip.hatch.Size.X + 6) * t, -5 * math.min(1, t * 5), 0)
		end)
		for _, trip in trips do
			for _, passenger in trip.passengers do
				-- Mech looks have an arrival of their own while the lift comes up.
				passenger.model:SetAttribute("RisesTo", (home(trip.platform) * passenger.offset).Position)
			end
		end
		travel(trips, RISE, function(trip, t)
			local frame = home(trip.platform) - down * (1 - t)
			trip.platform.CFrame = frame
			carry(trip, frame)
		end)
	end)
	for _, trip in trips do
		if not ok then
			place(trip, function(passenger)
				return passenger.start
			end)
		end
		for _, passenger in trip.passengers do
			if passenger.root.Parent then
				passenger.root.AssemblyLinearVelocity = Vector3.zero
				passenger.root.AssemblyAngularVelocity = Vector3.zero
				-- Its target still points the way it faced in the airlock, and it would turn back as soon as it is free.
				local face = passenger.root:FindFirstChild("Face")
				if face and face:IsA("AlignOrientation") then
					face.CFrame = passenger.root.CFrame.Rotation
				end
				passenger.root.Anchored = passenger.anchored
			end
		end
	end
	if not ok then
		closeHatches(trips)
		yard:SetAttribute("LiftState", "Aborted")
		Launch.reset(yard)
		error(problem)
	end
	yard:SetAttribute("LiftState", "Raised")
	yard:SetAttribute("WeaponsEnabled", true)
end

return Launch
