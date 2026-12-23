-- Test only. StarterPlayerScripts.ArmsFps in the local copy. Holds the camera still and prints the frame rate of each way.
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local CENTER = workspace:GetAttribute("ArmsFpsCenter") or Vector3.new(0, 0, 0)
local camera = workspace.CurrentCamera
local frames, now = {}, nil

RunService:BindToRenderStep("ArmsFps", Enum.RenderPriority.Last.Value, function(seconds)
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt(CENTER + Vector3.new(0, 260, 620), CENTER + Vector3.new(0, 40, 0))
	if now then
		table.insert(frames, seconds)
	end
end)

workspace:GetAttributeChangedSignal("ArmsFps"):Connect(function()
	local before = now
	now = workspace:GetAttribute("ArmsFps")
	if before and #frames > 0 then
		local total = 0
		for _, seconds in frames do
			total += seconds
		end
		table.sort(frames)
		local slow, count = 0, math.max(1, #frames // 100)
		for index = #frames - count + 1, #frames do
			slow += frames[index]
		end
		local ok, draws = pcall(function()
			return `{Stats.SceneDrawcallCount} draw calls, {Stats.SceneTriangleCount} triangles`
		end)
		print(`ARMSFPS {before}: {math.round(#frames / total * 10) / 10} FPS, slowest 1% {math.round(count / slow)} FPS, {ok and draws or "-"}`)
	end
	table.clear(frames)
	if now == nil or now == "done" then
		now = nil
	end
end)
