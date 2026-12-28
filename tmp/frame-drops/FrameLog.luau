-- Times the client's scripts by module, for a test copy. In Play, on the client:
--   workspace:SetAttribute("FrameLogOff", "GroundCover,SmallThings")  leaves those out from now on
--   workspace:SetAttribute("FrameLogRun", "walk 1")                   measures 40 seconds under that name and prints a table
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local FrameLog = {}
local LONG, SECONDS, SHOWN = 22, 40, 9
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

if RunService:IsClient() then
	workspace.DescendantAdded:Connect(function()
		came += 1
	end)
	workspace.DescendantRemoving:Connect(function()
		went += 1
	end)
	workspace:GetAttributeChangedSignal("FrameLogOff"):Connect(function()
		table.clear(off)
		for _, name in string.split(tostring(workspace:GetAttribute("FrameLogOff") or ""), ",") do
			off[name] = true
		end
	end)
	workspace:GetAttributeChangedSignal("FrameLogRun"):Connect(function()
		local name = workspace:GetAttribute("FrameLogRun")
		if name then
			run = { name = tostring(name), ends = os.clock() + SECONDS, frames = {} }
		end
	end)
	-- The first step of a frame, so what the last one did is in by now.
	local last = os.clock()
	RunService:BindToRenderStep("FrameLog", -1000, function()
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
end
return FrameLog
