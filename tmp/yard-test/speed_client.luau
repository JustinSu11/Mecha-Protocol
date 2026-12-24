-- Test only, never part of the game. Draws the yard from fixed spots and prints how long each frame takes (speed_server.luau).
if not workspace:GetAttribute("YardSpeed") then
	return
end
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local measure = ReplicatedStorage:WaitForChild("YardTrial"):WaitForChild("YardMeasure", 600)

local SETTLE, MEASURE = 6, 8
local NUMBERS = {
	{ "cpu", "RenderCPUFrameTime" },
	{ "gpu", "RenderGPUFrameTime" },
	{ "draws", "SceneDrawcallCount" },
	{ "triangles", "SceneTriangleCount" },
	{ "shadow draws", "ShadowsDrawcallCount" },
	{ "shadow triangles", "ShadowsTriangleCount" },
}
local yard = workspace:WaitForChild("SoloYard")

-- The modeled pieces of the bays and the yard, out of the way on this device only.
local function isLook(item)
	return string.match(item.Name, "^Look%d+$") ~= nil or item.Name == "YardLook"
end
local taken = {}
local function setBare(isBare)
	if isBare then
		for _, item in yard.HangarRing:GetChildren() do
			if isLook(item) then
				table.insert(taken, item)
				item.Parent = nil
			end
		end
	else
		for _, item in taken do
			item.Parent = yard.HangarRing
		end
		taken = {}
	end
end

measure.OnClientInvoke = function(name, eye, isBare)
	local camera = workspace.CurrentCamera
	-- The game sets its own camera every frame.
	RunService:BindToRenderStep("YardSpeed", Enum.RenderPriority.Last.Value, function()
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = eye
	end)
	setBare(isBare)
	task.wait(SETTLE)
	local frames, sums, total = {}, {}, 0
	while total < MEASURE do
		local seconds = RunService.RenderStepped:Wait()
		table.insert(frames, seconds)
		total += seconds
		for _, number in NUMBERS do
			local ok, value = pcall(function()
				return Stats[number[2]]
			end)
			if ok then
				sums[number[1]] = (sums[number[1]] or 0) + value
			end
		end
	end
	table.sort(frames)
	local slow = frames[math.max(1, math.floor(#frames * 0.99))]
	local loaded, looks = 0, 0
	for _, mech in workspace.Mechs:GetChildren() do
		if mech.PrimaryPart then
			loaded += 1
		end
	end
	for _, item in yard.HangarRing:GetChildren() do
		if isLook(item) then
			looks += 1
		end
	end
	local text = `YARDSPEED {name}: ` .. string.format("%.1f fps, slowest 1%% %.1f", #frames / total, 1 / slow)
	for _, number in NUMBERS do
		if sums[number[1]] then
			text ..= string.format(", %s %.4g", number[1], sums[number[1]] / #frames)
		end
	end
	print(
		`{text}, memory {math.round(Stats:GetTotalMemoryUsageMb())} MB, {loaded} mechs and {looks} modeled bays loaded`
	)
	setBare(false)
	RunService:UnbindFromRenderStep("YardSpeed")
	camera.CameraType = Enum.CameraType.Custom
	return true
end
