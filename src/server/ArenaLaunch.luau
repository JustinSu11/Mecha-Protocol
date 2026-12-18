--!strict
-- The match controller owns readiness and calls launch once with the locked-in roster.
local RunService = game:GetService("RunService")
local SpawnPlan = require(script.Parent.SpawnPlan)

local Launch = {}
export type Rider = { model: Model, player: Player? }
export type Squad = { airlock: Model, riders: { Rider } }
type Passenger = { model: Model, root: BasePart, anchored: boolean, offset: CFrame }
type Trip = {
	door: BasePart,
	source: BasePart,
	platform: BasePart,
	hatch: BasePart,
	passengers: { Passenger },
}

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

local function deck(p: BasePart, goal: CFrame)
	-- A ready lift has tread plates attached directly beneath it in the model.
	local delta = goal * home(p):Inverse()
	for _, detail in p:GetChildren() do
		if detail:IsA("BasePart") then
			detail.CFrame = delta * home(detail)
		end
	end
	p.CFrame = goal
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

-- The ready check uses this too, so a squad that counts as ready always passes the launch checks.
function Launch.isAboard(airlock: Model, model: Model): boolean
	local source = part(airlock, "Platform")
	local pos = home(source):PointToObjectSpace(model:GetPivot().Position)
	return math.abs(pos.X) <= source.Size.X / 2 and math.abs(pos.Z) <= source.Size.Z / 2 and pos.Y >= 0 and pos.Y <= 147
end

-- Called only in an empty arena, after the previous roster has been returned.
function Launch.reset(yard: Model)
	assert(yard:GetAttribute("LiftState") ~= "Launching", "Launch in progress")
	local down = Vector3.yAxis * depth(yard)
	yard:SetAttribute("WeaponsEnabled", false)
	for _, point in group(yard, "SpawnPoints"):GetChildren() do
		local platform = part(point, "Platform")
		local hatch = part(point, "Hatch")
		platform.CFrame = home(platform) - down
		hatch.CFrame = home(hatch)
	end
	for _, lock in group(group(yard, "HangarRing"), "Airlocks"):GetChildren() do
		local source = part(lock, "Platform")
		local door = part(lock, "HangarDoor")
		deck(source, home(source))
		door.CFrame = home(door)
	end
	yard:SetAttribute("LiftState", "Ready")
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

local function carry(trip: Trip, frame: CFrame)
	for _, passenger in trip.passengers do
		if passenger.root.Parent and passenger.model.Parent then
			passenger.model:PivotTo(frame * passenger.offset)
		end
	end
end

function Launch.launch(yard: Model, squads: { Squad })
	assert(yard:GetAttribute("LiftState") == "Ready" and #squads > 0, "No launch ready")
	local down = Vector3.yAxis * depth(yard)
	local points = group(yard, "SpawnPoints"):GetChildren()
	table.sort(points, function(a: Instance, b: Instance)
		return a.Name < b.Name
	end)
	local order = SpawnPlan.choose(#points, #squads)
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
		local point = points[order[i]]
		local platform = part(point, "Platform")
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
			door = part(lock, "HangarDoor"),
			source = source,
			platform = platform,
			hatch = part(point, "Hatch"),
			passengers = passengers,
		}
	end

	yard:SetAttribute("LiftState", "Launching")
	local ok, problem = pcall(function()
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
			trip.door.CFrame = home(trip.door) - Vector3.yAxis * trip.door.Size.Y * t
		end)
		travel(trips, 5, function(trip, t)
			local frame = home(trip.source) - down * t
			deck(trip.source, frame)
			carry(trip, frame)
		end)
		task.wait(2)
		for _, trip in trips do
			carry(trip, home(trip.platform) - down)
		end
		travel(trips, 1.5, function(trip, t)
			trip.hatch.CFrame = home(trip.hatch) * CFrame.new((trip.hatch.Size.X + 6) * t, -5 * math.min(1, t * 5), 0)
		end)
		travel(trips, 4.5, function(trip, t)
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
