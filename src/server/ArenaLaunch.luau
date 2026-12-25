--!strict
-- The match controller owns readiness and calls launch once with the locked-in roster.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Arenas = require(ReplicatedStorage.Shared.Arenas)
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local BlastWalls = require(script.Parent.BlastWalls)
local LiftSites = require(script.Parent.LiftSites)
local Lifts = require(script.Parent.Lifts)
local ReadyCheck = require(script.Parent.ReadyCheck)
local SpawnPlan = require(script.Parent.SpawnPlan)

-- How high above the platform a mech's pivot can be while it stands on it, in studs. A bigger mech's can be higher.
local HIGHEST = 147
-- Seconds the lid over a lift takes to slide open, and how far under the lowered platform it then waits, in studs. The floor of the
-- shaft is a little deeper.
local OPEN, LID_UNDER = 1.5, 15
-- Seconds the last part of the ride takes, up into the arena. The arrivals in src/client/LookShows.luau end within it.
local RISE = 4.5
-- Seconds the doors of the airlocks take to shut, and the platforms to go down.
local SHUT, SINK = 2, 5
-- Seconds the loading screen gets to cover the view before the mechs move to their lifts, and how long it then stays: until the
-- arena is there on every player's device, but never so short that it only flashes or so long that one slow device holds up all.
local COVER, LOAD_LEAST, LOAD_MOST = 1, 3, 8
-- Seconds over which the lifts of a map with a yard get dug into the arena, behind the loading screen, each with its mechs. Digging
-- one takes about 60 ms with the shafts for the biggest mechs, so all 16 at once stopped the game for a second.
local ARRIVE = 2

local Launch = {}
export type Rider = { model: Model, player: Player? }
export type Squad = { airlock: Model, riders: { Rider } }
type Passenger = {
	model: Model,
	root: BasePart,
	anchored: boolean,
	offset: CFrame,
	start: CFrame,
	-- Whether it isn't in the world yet when the launch starts. A mech that left the world since then stays out.
	isNew: boolean,
}
type Trip = {
	airlock: Model,
	source: BasePart,
	platform: BasePart,
	hatch: BasePart,
	passengers: { Passenger },
	walls: BlastWalls.Ring?,
}

local lifts: { Lifts.Lift } = {}
-- Where a lift can come up in the arena as it is now, or nothing while the search still runs.
local sites: { CFrame }? = nil
local surveys = 0
-- Seconds until the lifts are up, once a loading screen has gone away. Otherwise nothing.
local ride: number? = nil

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
-- airlocks: mechs go to their lift from wherever they are in the hangar. These places only show new players where to go.
function Launch.isInYard(airlock: Model): boolean
	return airlock:FindFirstChild("HangarDoor") == nil
end

-- `shut` goes from 0, with the way out free, to 1. A place in the yard has no door.
local function moveDoor(airlock: Model, shut: number)
	if not Launch.isInYard(airlock) then
		local door = part(airlock, "HangarDoor")
		moveWhole(door, home(door) - Vector3.yAxis * door.Size.Y * shut)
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

-- How far a mech's pivot is above the ground when it stands on it, as MechAssembly puts it there.
local function standHeight(model: Model): number
	local height = model:GetAttribute("Height")
	assert(typeof(height) == "number", `{model.Name} has no height`)
	return height + 2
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

function Launch.isRunning(yard: Model): boolean
	local state = yard:GetAttribute("LiftState")
	return state == "Loading" or state == "Launching"
end

-- Seconds until the lifts are up. Nothing while a loading screen covers the way to them, because nobody knows then how long the
-- slowest device takes, and nothing in a hangar whose platforms go down, where the ride always takes as long as the match clock says.
function Launch.timeLeft(): number?
	return ride
end

-- Called only in an empty arena, after the previous roster has been returned.
function Launch.reset(yard: Model)
	assert(not Launch.isRunning(yard), "Launch in progress")
	yard:SetAttribute("WeaponsEnabled", false)
	if #lifts == 0 then
		lifts = Lifts.take(yard)
	end
	for _, lift in lifts do
		if lift.hole then
			-- Putting the ground back takes a moment too, so each lift gets its own frame.
			task.wait()
		end
		Lifts.remove(lift)
	end
	for _, lock in group(group(yard, "HangarRing"), "Airlocks"):GetChildren() do
		local source = part(lock, "Platform")
		moveWhole(source, home(source))
		moveDoor(lock :: Model, 0)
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
	local middle = Arenas.frame(yard)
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
		local passed = RunService.Heartbeat:Wait()
		elapsed += passed
		local left = ride
		ride = if left then math.max(left - passed, 0) else nil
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

local function carry(trip: Trip, frame: CFrame)
	place(trip, function(passenger)
		return frame * passenger.offset
	end)
end

-- Bots of a map with a yard aren't in the world yet. They come in on their lifts, behind the loading screen.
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
				isNew = model.Parent == nil,
			})
		end
		trips[i] = {
			airlock = lock,
			source = source,
			platform = platform,
			hatch = lifts[i].hatch,
			passengers = passengers,
			walls = nil,
		}
	end

	local isInYard = Launch.isInYard(squads[1].airlock)
	yard:SetAttribute("LiftState", if isInYard then "Loading" else "Launching")
	local ok, problem = pcall(function()
		local function dig(index: number, trip: Trip)
			Lifts.place(yard, lifts[index], places[index])
			trip.platform.CFrame = home(trip.platform) - down
			local tallest = 0
			for _, passenger in trip.passengers do
				tallest = math.max(tallest, passenger.model:GetExtentsSize().Y)
			end
			trip.walls = BlastWalls.build(lifts[index].model, places[index], lifts[index].half, tallest)
		end
		-- An open lid waits here. Beside its shaft, it is only just under the ground. Devices draw far ground coarser, and it showed
		-- through.
		local function stow(trip: Trip)
			trip.hatch.CFrame = home(trip.hatch) - down - Vector3.yAxis * LID_UNDER
		end
		if not isInYard then
			for index, trip in trips do
				dig(index, trip)
			end
		end
		-- How many players' devices still load the ground around their lift.
		local loading = 0
		for index, trip in trips do
			for j, passenger in trip.passengers do
				passenger.root.Anchored = true
				local player = squads[index].riders[j].player
				if player and workspace.StreamingEnabled then
					loading += 1
					task.spawn(function()
						local loaded, message = pcall(function()
							player:RequestStreamAroundAsync(places[index].Position, LOAD_MOST)
						end)
						loading -= 1
						if not loaded then
							warn("Spawn streaming request failed", message)
						end
					end)
				end
			end
		end
		if isInYard then
			-- Justin chose this on 2026-12-24: nothing opens in the hangar. The players get a loading screen, and when it goes
			-- away they are on the lift that brings them up. Each device shows it while the state is "Loading".
			task.wait(COVER)
			local mechs = workspace:FindFirstChild("Mechs")
			assert(mechs, "Missing the Mechs folder")
			local waited = 0
			for index, trip in trips do
				dig(index, trip)
				-- The pilot of a mech as high as the shaft has their camera right under the lid, so it is open before anyone looks.
				-- The walls are up by then too.
				stow(trip)
				if trip.walls then
					BlastWalls.move(trip.walls, 1)
				end
				carry(trip, trip.platform.CFrame)
				for _, passenger in trip.passengers do
					if passenger.isNew then
						passenger.model:PivotTo(trip.platform.CFrame * passenger.offset)
						passenger.model.Parent = mechs
					end
				end
				waited += task.wait(ARRIVE / #trips)
			end
			while waited < LOAD_LEAST or (loading > 0 and waited < LOAD_MOST) do
				waited += task.wait()
			end
			ride = RISE
			yard:SetAttribute("LiftState", "Launching")
		else
			travel(trips, SHUT, function(trip, t)
				moveDoor(trip.airlock, t)
			end)
			sweep()
			travel(trips, SINK, function(trip, t)
				local frame = home(trip.source) - down * t
				moveWhole(trip.source, frame)
				carry(trip, frame)
			end)
			task.wait(2)
			sweep()
			for _, trip in trips do
				carry(trip, home(trip.platform) - down)
			end
			travel(trips, OPEN, function(trip, t)
				trip.hatch.CFrame = home(trip.hatch)
					* CFrame.new((trip.hatch.Size.X + 6) * t, -5 * math.min(1, t * 5), 0)
				if trip.walls then
					BlastWalls.move(trip.walls, t)
				end
			end)
			for _, trip in trips do
				stow(trip)
			end
		end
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
	ride = nil
	local walls: { BlastWalls.Ring } = {}
	for _, trip in trips do
		if trip.walls then
			table.insert(walls, trip.walls)
		end
	end
	if not ok then
		BlastWalls.clear(walls)
		yard:SetAttribute("LiftState", "Aborted")
		Launch.reset(yard)
		error(problem)
	end
	BlastWalls.drop(walls)
	yard:SetAttribute("LiftState", "Raised")
	yard:SetAttribute("WeaponsEnabled", true)
end

return Launch
