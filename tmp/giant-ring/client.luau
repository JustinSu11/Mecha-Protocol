-- Test only, never part of the game. Draws the hangar from fixed spots and prints how long each frame takes.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local measured = ReplicatedStorage:WaitForChild("RingTrial"):WaitForChild("RingMeasure", 600)
local isNew = workspace:GetAttribute("RingTrial") == "new"

local SETTLE, MEASURE = 6, 10
-- From the middle of the player's dock: where the camera is, and what it looks at.
local V = Vector3.new
local VIEWS = if isNew
	then {
		{ "pilot", V(0, 190, 210), V(0, 60, -400) },
		{ "lane", V(-500, 160, -415), V(900, 120, -330) },
		{ "corner", V(-380, 360, -380), V(700, 40, 60) },
		{ "airlock", V(0, 150, -700), V(0, 150, 0) },
	}
	else {
		{ "pilot", V(0, 120, 90), V(0, 60, -400) },
		{ "lane", V(-500, 110, -192), V(900, 80, -120) },
		{ "corner", V(-300, 170, -170), V(700, 40, 40) },
		{ "airlock", V(0, 90, -330), V(0, 90, 0) },
	}
local NUMBERS = {
	cpu = "RenderCPUFrameTime",
	gpu = "RenderGPUFrameTime",
	draws = "SceneDrawcallCount",
	triangles = "SceneTriangleCount",
	shadowDraws = "ShadowsDrawcallCount",
	shadowTriangles = "ShadowsTriangleCount",
}

measured.OnClientInvoke = function(round, dock)
	local ground = dock:WaitForChild("MechSpot").CFrame
	local camera = workspace.CurrentCamera
	local before = camera.CameraType
	camera.CameraType = Enum.CameraType.Scriptable
	-- The game sets its own camera every frame.
	local view
	RunService:BindToRenderStep("RingView", Enum.RenderPriority.Last.Value, function()
		if view then
			camera.CFrame = ground * CFrame.lookAt(view[2], view[3])
		end
	end)
	for _, next in VIEWS do
		view = next
		task.wait(SETTLE)
		local frames, sums, samples = {}, {}, 0
		local began = os.clock()
		while os.clock() - began < MEASURE do
			table.insert(frames, RunService.RenderStepped:Wait())
			samples += 1
			for name, property in NUMBERS do
				local ok, value = pcall(function()
					return Stats[property]
				end)
				if ok then
					sums[name] = (sums[name] or 0) + value
				end
			end
		end
		table.sort(frames)
		local total = 0
		for _, seconds in frames do
			total += seconds
		end
		local slow = frames[math.max(1, math.floor(#frames * 0.99))]
		local text = `RINGTEST SPEED {if isNew then "new" else "old"} {round} {next[1]}: `
			.. string.format("%.1f fps, slowest 1%% %.1f", #frames / total, 1 / slow)
		for name in NUMBERS do
			if sums[name] then
				text ..= string.format(", %s %.4g", name, sums[name] / samples)
			end
		end
		print(text)
	end
	RunService:UnbindFromRenderStep("RingView")
	camera.CameraType = before
	return "done"
end
print(
	"RINGTEST quality",
	pcall(function()
		return UserSettings():GetService("UserGameSettings").SavedQualityLevel
	end)
)
