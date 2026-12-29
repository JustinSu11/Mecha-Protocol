-- Times the client's scripts by module, for a test copy, and plays the test by itself once somebody pressed
-- FIGHT: it walks the mech with the old and the new GroundCover in turns. Each run prints a table that starts with FRAMELOG.
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local FrameLog = {}
local LONG, SHOWN = 22, 9
local frame, off = 0, {}
local now: { [string]: number } = {}
local resumed: { [thread]: { at: number, frame: number } } = {}
setmetatable(resumed :: any, { __mode = "k" })

local function add(name: string, seconds: number)
	now[name] = (now[name] or 0) + seconds * 1000
end

function FrameLog.wrap(name: string, run: any): any
	if type(run) ~= "function" then
		return run
	end
	return function(...)
		if off[name] then
			return
		end
		local at, started = frame, os.clock()
		run(...)
		-- One that waited in between says nothing about this frame.
		if frame == at then
			add(name, os.clock() - started)
		end
	end
end

function FrameLog.wait(name: string, seconds: number?): number
	local me = coroutine.running()
	local last = resumed[me]
	if last and last.frame == frame then
		add(name, os.clock() - last.at)
	end
	local passed = task.wait(seconds)
	while off[name] do
		passed += task.wait(0.25)
	end
	resumed[me] = { at = os.clock(), frame = frame }
	return passed
end

type Frame = { ms: number, by: { [string]: number }, came: number, went: number, memory: number, gpu: number, render: number }
local run: { name: string, ends: number, frames: { Frame } }? = nil
local came, went = 0, 0

local function report(name: string, frames: { Frame })
	local times, long, short = {}, {}, {}
	for _, one in frames do
		table.insert(times, one.ms)
		table.insert(if one.ms > LONG then long else short, one)
	end
	table.sort(times)
	local total = 0
	for _, ms in times do
		total += ms
	end
	local worst = 0
	local tail = math.max(1, #times // 100)
	for index = #times - tail + 1, #times do
		worst += times[index] / tail
	end
	local lines = {
		string.format(
			"FRAMELOG %s: %.1f FPS, slowest 1%% %.1f FPS, longest %.0f ms, %d of %d frames over %d ms",
			name, 1000 * #times / total, 1000 / worst, times[#times], #long, #times, LONG
		),
	}
	local function mean(list: { Frame }, read: (Frame) -> number): number
		local sum = 0
		for _, one in list do
			sum += read(one)
		end
		return sum / math.max(#list, 1)
	end
	local names, rows = {}, {}
	for _, one in frames do
		for module in one.by do
			names[module] = true
		end
	end
	for module in names do
		local function read(one: Frame): number
			return one.by[module] or 0
		end
		local most = 0
		for _, one in frames do
			most = math.max(most, read(one))
		end
		table.insert(rows, { module, mean(long, read), mean(short, read), most })
	end
	table.sort(rows, function(a, b)
		return a[2] - a[3] > b[2] - b[3]
	end)
	table.insert(lines, "  ms in long frames | in the others | most in one")
	for index = 1, math.min(SHOWN, #rows) do
		table.insert(lines, string.format("  %-16s %6.2f %6.2f %6.1f", table.unpack(rows[index])))
	end
	for _, field in { "came", "went", "gpu", "render" } do
		local function read(one: any): number
			return one[field]
		end
		table.insert(lines, string.format("  %-16s %6.1f %6.1f", field, mean(long, read), mean(short, read)))
	end
	-- When the long ones came, for a beat.
	local at, whens = 0, {}
	for _, one in frames do
		at += one.ms / 1000
		if one.ms > LONG and #whens < 40 then
			table.insert(whens, string.format("%.1f", at))
		end
	end
	table.insert(lines, "  long at second " .. table.concat(whens, " "))
	print(table.concat(lines, "\n"))
end

-- Where the test walks the mech, or nothing while the keys count.
local walks: Vector3? = nil
function FrameLog.way(own: Vector3): Vector3
	return walks or own
end

local function measure(name: string, seconds: number, without: string)
	table.clear(off)
	for _, module in string.split(without, ",") do
		off[module] = true
	end
	-- What was half done when it was switched is over by then.
	task.wait(3)
	run = { name = name, ends = os.clock() + seconds, frames = {} }
	while run do
		task.wait(0.2)
	end
end

-- Walks from corner to corner of a ring around the arena's middle, and on to the next one where something is in the way.
local function walk(mech: Model, middle: Vector3)
	local corner, best, since = 0, math.huge, os.clock()
	while mech.Parent and mech.PrimaryPart do
		local at = (mech.PrimaryPart :: BasePart).Position
		local goal = middle + CFrame.Angles(0, math.rad(75 * corner), 0) * Vector3.new(0, 0, 4500)
		local away = Vector3.new(goal.X - at.X, 0, goal.Z - at.Z)
		if away.Magnitude < best - 40 then
			best, since = away.Magnitude, os.clock()
		elseif away.Magnitude < 300 or os.clock() - since > 3 then
			corner, best, since = corner + 1, math.huge, os.clock()
		end
		walks = away.Unit
		task.wait(0.2)
	end
	walks = nil
end

-- With `old`, GroundCover works as it did until 2026-12-28.
FrameLog.old = false
function FrameLog.atOnce(new: number): number
	return if FrameLog.old then math.huge else new
end
function FrameLog.lookTime(new: number): number
	return if FrameLog.old then 1 else new
end

local function drive()
	local player = game:GetService("Players").LocalPlayer
	while not player.Character do
		task.wait(1)
	end
	task.wait(25)
	print("FRAMELOG ready, press FIGHT")
	local mechs = workspace:WaitForChild("Mechs")
	local mech: Model? = nil
	while not mech do
		task.wait(0.5)
		local own = mechs:FindFirstChild(tostring(player.UserId))
		local root = own and own:IsA("Model") and own.PrimaryPart
		if own and root and own:GetAttribute("InMatch") == true and own:GetAttribute("Armed") == true and not root.Anchored then
			mech = own :: Model
		end
	end
	task.wait(5)
	local yard = workspace:FindFirstChild("SoloYard")
	local arena = yard and yard:FindFirstChild("Arena")
	local marked = arena and arena:GetAttribute("Middle")
	local own = mech :: Model
	local middle = if typeof(marked) == "Vector3" then marked else (own.PrimaryPart :: BasePart).Position
	measure("stands (baseline)", 15, "")
	task.spawn(walk, own, middle)
	local walked, last = 0, (own.PrimaryPart :: BasePart).Position
	RunService.Heartbeat:Connect(function()
		local root = own.PrimaryPart
		if root then
			walked += (root.Position - last).Magnitude
			last = root.Position
		end
	end)
	for index, how in { "new", "old", "old", "new", "new", "old", "off" } do
		if not own.Parent or not own.PrimaryPart then
			print("FRAMELOG the mech is gone")
			break
		end
		FrameLog.old = how == "old"
		local from = walked
		measure(`{index}. walks, GroundCover {how}`, 25, if how == "off" then "GroundCover" else "")
		local cover = workspace:FindFirstChild("GroundCover")
		print("FRAMELOG walked", math.round(walked - from), "studs,", if cover then #cover:GetChildren() else 0, "patches stand")
	end
	table.clear(off)
	print("FRAMELOG all done")
end

if RunService:IsClient() then
	workspace.DescendantAdded:Connect(function()
		came += 1
	end)
	workspace.DescendantRemoving:Connect(function()
		went += 1
	end)
	-- The first step of a frame, so what the last one did is in by now.
	local last = os.clock()
	RunService:BindToRenderStep("FrameLog", 0, function()
		local at = os.clock()
		local ms = (at - last) * 1000
		last = at
		local current = run
		if current then
			table.insert(current.frames, {
				ms = ms,
				by = now,
				came = came,
				went = went,
				memory = Stats:GetTotalMemoryUsageMb(),
				gpu = (Stats :: any).RenderGPUFrameTime * 1000,
				render = (Stats :: any).RenderCPUFrameTime * 1000,
			})
			if at > current.ends then
				run = nil
				task.spawn(report, current.name, current.frames)
			end
		end
		now, came, went = {}, 0, 0
		frame += 1
	end)
	task.spawn(drive)
end
return FrameLog
