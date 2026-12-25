-- For a local copy only. Why do fights slow down once the arena closes? Runs on the CLIENT, in the first minute of a fight, while you stand still.
-- It draws the closing edge the way src/client/ArenaEdge.luau does, piece by piece, five seconds each, and prints lines that start with EDGE:
-- what a frame takes, and what the script itself takes each time. At the end it plays the real edge, by setting what the server publishes.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local state = ReplicatedStorage:WaitForChild("MatchState")
local arena = workspace:WaitForChild("SoloYard"):WaitForChild("Arena")
local mark = arena:GetAttribute("Middle")
local middle = if typeof(mark) == "Vector3" then mark else arena.Parent:GetPivot().Position
local only = RaycastParams.new()
only.FilterType = Enum.RaycastFilterType.Include
only.FilterDescendantsInstances = { workspace.Terrain }

local radius = 3000
local folder = Instance.new("Folder")
folder.Name = "EdgeCost"
folder.Parent = workspace
local function many(count: number, see: number): { Part }
	local parts = {}
	for at = 1, count do
		local made = Instance.new("Part")
		made.Anchored, made.CanCollide, made.CanQuery, made.CanTouch, made.CastShadow = true, false, false, false, false
		made.Material, made.Transparency = Enum.Material.Neon, see
		made.Parent = folder
		parts[at] = made
	end
	return parts
end
local function spot(turn: number): Vector3
	return middle + Vector3.new(math.cos(turn), 0, math.sin(turn)) * radius
end
local function casts(count: number, above: number, below: number)
	for at = 1, count do
		workspace:Raycast(
			spot(at / count * 2 * math.pi) + Vector3.yAxis * above,
			Vector3.yAxis * -(above + below),
			only
		)
	end
end
local function place(parts: { Part }, size: Vector3?, bulk: boolean)
	local frames = table.create(#parts)
	for at, item in parts do
		if size then
			item.Size = size + Vector3.new(radius % 7, radius % 5, 0)
		end
		frames[at] = CFrame.new(spot(at / #parts * 2 * math.pi))
	end
	if bulk then
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

local function phase(name: string, work: () -> ())
	local frames: { number }, spent, runs, waited = {}, 0, 0, 0
	local connection = RunService.Heartbeat:Connect(function(seconds: number)
		table.insert(frames, seconds)
		waited += seconds
		if waited >= 0.1 then
			waited = 0
			radius -= 5
			local start = os.clock()
			work()
			spent += os.clock() - start
			runs += 1
		end
	end)
	task.wait(5)
	connection:Disconnect()
	table.sort(frames)
	local sum = 0
	for _, seconds in frames do
		sum += seconds
	end
	print(
		`EDGE {name}: {math.round(#frames / sum)} a second, slowest 5% {math.round(
			frames[math.ceil(#frames * 0.95)] * 1000
		)} ms,`,
		`script {math.round(spent / math.max(runs, 1) * 10000) / 10} ms each time`
	)
	task.wait(1)
end

phase("nothing", function() end)
phase("320 casts of 3000 studs", function()
	casts(320, 2000, 1000)
end)
phase("320 casts of 600 studs", function()
	casts(320, 300, 300)
end)
local walls = many(64, 0.7)
phase("64 walls, moved", function()
	place(walls, nil, true)
end)
phase("64 walls, resized", function()
	place(walls, Vector3.new(290, 700, 1), false)
end)
phase("64 walls, both", function()
	place(walls, Vector3.new(290, 700, 1), true)
end)
folder:ClearAllChildren()
local lines = many(184, 0)
phase("184 lines, moved", function()
	place(lines, nil, true)
end)
phase("184 lines, resized", function()
	place(lines, Vector3.new(7, 5, 60), false)
end)
phase("184 lines, both", function()
	place(lines, Vector3.new(7, 5, 60), true)
end)
folder:Destroy()
for _, wide in { 3000, 1200 } do
	state:SetAttribute("CloseMiddle", middle)
	state:SetAttribute("CloseStart", wide)
	state:SetAttribute("CloseFinal", 700)
	state:SetAttribute("CloseMovesAt", workspace:GetServerTimeNow() + 7)
	task.wait(1)
	phase(`the real edge from {wide} studs, still`, function() end)
	task.wait(1)
	phase(`the real edge from {wide} studs, closing`, function() end)
end
for _, name in { "CloseMiddle", "CloseStart", "CloseFinal", "CloseMovesAt" } do
	state:SetAttribute(name, nil)
end
print("EDGE done")
