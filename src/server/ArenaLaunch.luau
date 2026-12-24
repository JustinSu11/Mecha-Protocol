--!strict
-- The match controller owns readiness and calls launch once with the locked-in roster.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local LiftSites = require(script.Parent.LiftSites)
local Lifts = require(script.Parent.Lifts)
local ReadyCheck = require(script.Parent.ReadyCheck)
local SpawnPlan = require(script.Parent.SpawnPlan)

-- How high above the platform a mech's pivot can be while it stands on it, in studs. A bigger mech's can be higher.
local HIGHEST = 147
-- Seconds the last part of the ride takes, up into the arena. The arrivals in src/client/LookShows.luau end within it.
local RISE = 4.5
-- Seconds an empty launch pad takes back up to the floor of the yard.
local RAISE = 4
-- How far a mech or pilot has to be below the floor to count as fallen into a pad's shaft, in studs.
local SUNK = 8

local Launch = {}
export type Rider = { model: Model, player: Player? }
export type Squad = { airlock: Model, riders: { Rider } }
-- Takes out whoever is over a used airlock and isn't going. `isThere` picks who, by default everyone over its floor.
export type Sweep = (isThere: ((Model, Model) -> boolean)?) -> ()
type Passenger = { model: Model, root: BasePart, anchored: boolean, offset: CFrame }
type Trip = {
	lock: Model,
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

-- A launch pad is an airlock without a door: it lies open in the hangar's yard.
function Launch.isPad(airlock: Model): boolean
	return airlock:FindFirstChild("HangarDoor") == nil
end

-- The leaves of an airlock's door. HangarDoor is the one that reaches the floor. A launch pad has none.
local function leavesOf(lock: Model): { BasePart }
	if Launch.isPad(lock) then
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

-- Where a mech rides on its platform. Squads stand side by side, `spacing` studs apart, facing forward.
local function laneOf(source: BasePart, model: Model, lane: number, lanes: number, spacing: number): CFrame
	local pivot = model:GetPivot()
	local box = model:GetBoundingBox()
	-- A mech's pivot doesn't have to be in its middle.
	local middle = pivot:PointToObjectSpace(box.Position)
	local height = home(source):PointToObjectSpace(pivot.Position).Y
	local across = (lane - (lanes + 1) / 2) * spacing
	return CFrame.new(across - middle.X, height, -middle.Z)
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
	if Launch.isPad(airlock) then
		return false
	end
	local door = part(airlock, "HangarDoor")
	local pos = home(door):PointToObjectSpace(model:GetPivot().Position)
	return ReadyCheck.isAtDoor(pos.X, pos.Z, door.Size.X, MechSize.beyond(model))
end

-- How far below the floor around a pad the lowest point of a mech or pilot is, in studs.
local function depthBelow(airlock: Model, model: Model): number
	local source = part(airlock, "Platform")
	local box, size = model:GetBoundingBox()
	local height = math.abs(box.RightVector.Y) * size.X
		+ math.abs(box.UpVector.Y) * size.Y
		+ math.abs(box.LookVector.Y) * size.Z
	return home(source).Position.Y + source.Size.Y / 2 - (box.Position.Y - height / 2)
end

-- Whether a mech or pilot has dropped into the shaft under a pad.
function Launch.isSunk(airlock: Model, model: Model): boolean
	return Launch.isOver(airlock, model) and depthBelow(airlock, model) > SUNK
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

local function travel(trips: { Trip }, seconds: number, move: (Trip, number) -> (), after: (() -> ())?)
	-- One clock and one final update for the whole roster, even on slow frames.
	local elapsed = 0
	repeat
		elapsed += RunService.Heartbeat:Wait()
		local t = math.min(1, elapsed / seconds)
		local amount = t * t * (3 - 2 * t)
		for _, trip in trips do
			move(trip, amount)
		end
		if after then
			after()
		end
	until elapsed >= seconds
end

local function carry(trip: Trip, frame: CFrame)
	for _, passenger in trip.passengers do
		if passenger.root.Parent and passenger.model.Parent then
			passenger.model:PivotTo(frame * passenger.offset)
		end
	end
end

-- Brings the empty pads back up, because the yard stays in use during the fight and must not have holes. Whoever falls
-- into a shaft on the way is taken out before the floor gets to them.
local function raise(pads: { Trip }, down: Vector3, sweep: Sweep)
	travel(pads, RAISE, function(trip, t)
		moveWhole(trip.source, home(trip.source) - down * (1 - t))
	end, function()
		sweep(Launch.isSunk)
		-- What no player pilots, such as the target of a first fight, is put back up on the floor.
		local mechs = workspace:FindFirstChild("Mechs")
		for _, mech in if mechs then mechs:GetChildren() else {} do
			if not mech:IsA("Model") or mech:GetAttribute("InMatch") == true then
				continue
			end
			for _, trip in pads do
				if Launch.isSunk(trip.lock, mech) then
					mech:PivotTo(mech:GetPivot() + Vector3.yAxis * depthBelow(trip.lock, mech))
					local root = mech.PrimaryPart
					if root then
						root.AssemblyLinearVelocity = Vector3.zero
					end
				end
			end
		end
	end)
end

-- `sweep` takes out whoever got into an airlock too late. It runs when the doors have shut, and once more when the
-- platforms are down, because a player's own device hears of the door a moment later. On pads it also runs while they
-- come back up.
function Launch.launch(yard: Model, squads: { Squad }, sweep: Sweep)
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
		assert(
			lock.Parent == group(group(yard, "HangarRing"), "Airlocks") and not used[lock] and #squad.riders > 0,
			"Invalid airlock"
		)
		used[lock] = true
		local source = part(lock, "Platform")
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
			assert(Launch.isAboard(lock, model), "Rider outside airlock")
			local offset = home(source):ToObjectSpace(model:GetPivot())
			if typeof(spacing) == "number" then
				offset = laneOf(source, model, lane, #squad.riders, spacing)
			end
			aboard[model] = true
			table.insert(passengers, { model = model, root = root, anchored = root.Anchored, offset = offset })
		end
		trips[i] = {
			lock = lock,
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
		travel(trips, 2, function(trip, t)
			moveDoor(trip.leaves, t)
		end)
		sweep()
		travel(trips, 5, function(trip, t)
			local frame = home(trip.source) - down * t
			moveWhole(trip.source, frame)
			carry(trip, frame)
		end)
		task.wait(2)
		sweep()
		for _, trip in trips do
			carry(trip, home(trip.platform) - down)
		end
		local pads: { Trip } = {}
		for _, trip in trips do
			if Launch.isPad(trip.lock) then
				table.insert(pads, trip)
			end
		end
		if #pads > 0 then
			-- Beside the riders' own ride, which doesn't wait for it.
			task.spawn(raise, pads, down, sweep)
		end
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
			carry(trip, home(trip.source))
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
		yard:SetAttribute("LiftState", "Aborted")
		Launch.reset(yard)
		error(problem)
	end
	yard:SetAttribute("LiftState", "Raised")
	yard:SetAttribute("WeaponsEnabled", true)
end

return Launch
