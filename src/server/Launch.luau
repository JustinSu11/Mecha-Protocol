--!strict
-- Carries ready squads from their airlocks to random spawn points in the arena.
-- docs/DESIGN.md lists the Studio parts this needs, under "Spawn points".
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local SpawnPlan = require(script.Parent.SpawnPlan)

local Launch = {}

export type Squad = { airlock: Instance, mechs: { Model }, players: { Player } }
type Rider = { mech: Model, root: BasePart, offset: CFrame }
type Ride = { platform: BasePart, raised: CFrame, riders: { Rider } }

-- Studs. Deeper than the tallest mech (120), so a sunk squad is out of sight.
local DEPTH = 160
-- Seconds. Together they make the 15-second launch.
local SINK_TIME = 5
local SHUFFLE_TIME = 4
local RISE_TIME = 6

local function part(parent: Instance, name: string): BasePart
	local item = parent:FindFirstChild(name)
	assert(item and item:IsA("BasePart") and item.Anchored, `Missing anchored part {parent:GetFullName()}.{name}`)
	return item
end

-- The map is authored with platforms raised. Remember that spot before the first move.
local function raisedAt(platform: BasePart): CFrame
	local saved = platform:GetAttribute("Raised")
	if typeof(saved) == "CFrame" then
		return saved
	end
	platform:SetAttribute("Raised", platform.CFrame)
	return platform.CFrame
end

local function setOpen(cover: BasePart, open: boolean)
	cover.Transparency = if open then 1 else 0
	cover.CanCollide = not open
	cover.CanQuery = not open
end

local function place(ride: Ride, depth: number)
	ride.platform.CFrame = ride.raised - Vector3.new(0, depth, 0)
	for _, rider in ride.riders do
		-- A mech can disappear mid-ride when its player leaves.
		if rider.mech:IsDescendantOf(workspace) then
			rider.mech:PivotTo(ride.platform.CFrame * rider.offset)
		end
	end
end

local function glide(rides: { Ride }, from: number, to: number, seconds: number)
	local elapsed = 0
	while elapsed < seconds do
		elapsed = math.min(elapsed + RunService.Heartbeat:Wait(), seconds)
		local alpha = TweenService:GetValue(elapsed / seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		for _, ride in rides do
			place(ride, from + (to - from) * alpha)
		end
	end
end

-- True when a position is over an airlock's platform, which is what makes a squad ready.
function Launch.isAboard(airlock: Instance, position: Vector3): boolean
	local platform = part(airlock, "Platform")
	local offset = platform.CFrame:PointToObjectSpace(position)
	return math.abs(offset.X) <= platform.Size.X / 2
		and math.abs(offset.Z) <= platform.Size.Z / 2
		and offset.Y >= 0
		and offset.Y <= DEPTH
end

-- Opens or shuts the door between an airlock and the hangar.
function Launch.setDoor(airlock: Instance, open: boolean)
	setOpen(part(airlock, "HangarDoor"), open)
end

-- Sinks every arena platform and closes its hatch. Call during the break, with the arena empty.
function Launch.stow(yard: Instance)
	local folder = yard:FindFirstChild("SpawnPoints")
	assert(folder, "Missing SoloYard.SpawnPoints")
	for _, point in folder:GetChildren() do
		local platform = part(point, "Platform")
		place({ platform = platform, raised = raisedAt(platform), riders = {} }, DEPTH)
		setOpen(part(point, "Hatch"), false)
	end
end

-- Runs the whole launch and returns once every squad is up and free to move.
-- The caller shuts the hangar doors first and turns weapons on afterwards.
function Launch.run(yard: Instance, squads: { Squad })
	-- Check the whole map before moving anyone, so a missing part can't strand a squad underground.
	Launch.stow(yard)
	local folder = yard:FindFirstChild("SpawnPoints")
	assert(folder, "Missing SoloYard.SpawnPoints")
	local points = folder:GetChildren()
	local positions: { SpawnPlan.Point } = {}
	for _, point in points do
		local raised = raisedAt(part(point, "Platform"))
		table.insert(positions, { x = raised.X, z = raised.Z })
	end
	local picks = SpawnPlan.pick(positions, #squads)

	local departures: { Ride } = {}
	local arrivals: { Ride } = {}
	for index, squad in squads do
		local platform = part(squad.airlock, "Platform")
		local target = part(points[picks[index]], "Platform")
		assert(
			target.Size.X >= platform.Size.X and target.Size.Z >= platform.Size.Z,
			`{target:GetFullName()} is smaller than the airlock platform`
		)
		local riders: { Rider } = {}
		for _, mech in squad.mechs do
			local root = mech.PrimaryPart
			assert(root, `{mech.Name} has no PrimaryPart`)
			table.insert(riders, {
				mech = mech,
				root = root,
				offset = platform.CFrame:ToObjectSpace(mech:GetPivot()),
			})
		end
		table.insert(departures, { platform = platform, raised = raisedAt(platform), riders = riders })
		table.insert(arrivals, { platform = target, raised = raisedAt(target), riders = riders })
	end

	for _, ride in departures do
		for _, rider in ride.riders do
			rider.root.Anchored = true
		end
	end
	glide(departures, 0, DEPTH, SINK_TIME)

	for index, ride in arrivals do
		place(ride, DEPTH)
		-- The riders have moved on, so the empty airlock platform goes back up for the next break.
		departures[index].platform.CFrame = departures[index].raised
		setOpen(part(points[picks[index]], "Hatch"), true)
		for _, player in squads[index].players do
			task.spawn(function()
				local ok, problem = pcall(function()
					player:RequestStreamAroundAsync(ride.raised.Position, SHUFFLE_TIME)
				end)
				if not ok then
					warn(`Could not load the arena early for a player: {problem}`)
				end
			end)
		end
	end
	task.wait(SHUFFLE_TIME)

	glide(arrivals, DEPTH, 0, RISE_TIME)
	for _, ride in arrivals do
		for _, rider in ride.riders do
			rider.root.Anchored = false
		end
	end
end

return Launch
