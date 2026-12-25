--!strict
-- For a local copy only. It prints a line that starts with FRAMES every 10 seconds: how many frames a second this screen
-- draws, how long its slowest frames take, and how much there is, so that what a match leaves behind shows. A line that
-- starts with HITCH names a single frame that took longer than a twentieth of a second, and where the camera was.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats") :: any
local state = ReplicatedStorage:WaitForChild("MatchState")
local mechs = workspace:WaitForChild("Mechs")
local frames: { number } = {}
local function where(): string
	local player = Players.LocalPlayer
	local mech = mechs:FindFirstChild(tostring(player.UserId))
	return if mech and mech:GetAttribute("InMatch") == true
		then "in the match"
		elseif player:GetAttribute("Watching") ~= nil then "watching"
		elseif mech and mech:GetAttribute("Piloted") == true then "in the mech"
		else "elsewhere"
end
local HITCH, MOST = 0.05, 200
local hitches, things = 0, Stats.InstanceCount
RunService.RenderStepped:Connect(function(seconds: number)
	table.insert(frames, seconds)
	local now = Stats.InstanceCount
	if seconds > HITCH and hitches < MOST then
		hitches += 1
		local at = workspace.CurrentCamera.CFrame.Position
		print(
			"HITCH",
			`{math.round(seconds * 1000)} ms, {state:GetAttribute("Phase")}, {where()},`,
			`camera {math.round(at.X)} {math.round(at.Y)} {math.round(at.Z)}, {now - things} more things than a frame before`
		)
	end
	things = now
end)
-- Roblox stops a device while the world around the player isn't loaded, and shows a box that says so. PAUSED lines name when.
local localPlayer = Players.LocalPlayer
local pausedAt = 0
localPlayer:GetPropertyChangedSignal("GameplayPaused"):Connect(function()
	if localPlayer.GameplayPaused then
		pausedAt = os.clock()
	end
	local humanoid = localPlayer.Character and localPlayer.Character:FindFirstChildOfClass("Humanoid")
	print(
		"PAUSED",
		if localPlayer.GameplayPaused then "starts" else `ends after {math.round((os.clock() - pausedAt) * 1000)} ms`,
		`{state:GetAttribute("Phase")}, {where()}, {if humanoid and humanoid.Health > 0 then "awake" else "dead"}`
	)
end)
-- What takes the time: the whole frame, drawing it on the processor and on the graphics card, scripts, and physics.
local COSTS = { "FrameTime", "RenderCPUFrameTime", "RenderGPUFrameTime", "HeartbeatTime", "PhysicsStepTime" }
local sums: { [string]: number }, added = {}, 0
RunService.Heartbeat:Connect(function()
	added += 1
	for _, name in COSTS do
		local ok, value = pcall(function()
			return Stats[name]
		end)
		sums[name] = (sums[name] or 0) + (if ok and type(value) == "number" then value else 0)
	end
end)
print("FRAMES ready")
while true do
	task.wait(10)
	local taken = frames
	frames = {}
	table.sort(taken)
	local sum = 0
	for _, seconds in taken do
		sum += seconds
	end
	print(
		"FRAMES",
		`{state:GetAttribute("Phase")}, {where()}: {math.round(#taken / math.max(sum, 0.001))} a second,`,
		`slowest 1% {math.round((taken[math.max(1, math.ceil(#taken * 0.99))] or 0) * 1000)} ms,`,
		`longest {math.round((taken[#taken] or 0) * 1000)} ms,`,
		`{#mechs:GetChildren()} mechs here, {Stats.InstanceCount} things, {math.round(Stats:GetTotalMemoryUsageMb())} MB,`,
		`{math.round(gcinfo() / 1024)} MB of scripts`
	)
	local costs = {}
	for _, name in COSTS do
		table.insert(costs, `{name} {math.round((sums[name] or 0) / math.max(added, 1) * 10000) / 10} ms`)
	end
	print("FRAMES cost:", table.concat(costs, ", "))
	sums, added = {}, 0
end
