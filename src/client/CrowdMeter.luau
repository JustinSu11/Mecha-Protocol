--!strict
-- MEASUREMENT BRANCH ONLY, never merged. Holds the camera still over the crowd and prints one line for each setup.
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")

local CrowdMeter = {}

local VIEW = CFrame.lookAt(Vector3.new(0, 3330, 850), Vector3.new(0, 3020, 0))
local SAMPLE = 10

function CrowdMeter.start()
	if workspace:GetAttribute("CrowdBench") ~= true then
		return
	end
	RunService:BindToRenderStep("CrowdView", Enum.RenderPriority.Last.Value, function()
		local camera = workspace.CurrentCamera
		if camera then
			camera.CFrame = VIEW
		end
	end)
	workspace:GetAttributeChangedSignal("CrowdMeasure"):Connect(function()
		local name = workspace:GetAttribute("CrowdMeasure")
		if typeof(name) ~= "string" then
			return
		elseif name == "done" then
			print("CROWD done")
			return
		end
		local frames: { number } = {}
		local cpu, gpu, physics, heartbeat, triangles, draws = 0, 0, 0, 0, 0, 0
		local started = os.clock()
		while os.clock() - started < SAMPLE do
			table.insert(frames, RunService.RenderStepped:Wait())
			cpu += Stats.RenderCPUFrameTime
			gpu += Stats.RenderGPUFrameTime
			physics += Stats.PhysicsStepTime
			heartbeat += Stats.HeartbeatTime
			triangles += Stats.SceneTriangleCount
			draws += Stats.SceneDrawcallCount
		end
		local parts, mechs, textures = 0, 0, 0
		local folder = workspace:FindFirstChild("Mechs")
		for _, mech in if folder then folder:GetChildren() else {} do
			mechs += 1
			for _, item in mech:GetDescendants() do
				parts += if item:IsA("BasePart") then 1 else 0
				textures += if item:IsA("Texture") then 1 else 0
			end
		end
		local count = #frames
		local whole = os.clock() - started
		table.sort(frames)
		local camera = workspace.CurrentCamera
		local view = if camera then camera.ViewportSize else Vector2.zero
		print(
			string.format(
				"CROWD | %s | fps %.1f | p95 %.1f ms | renderCPU %.4f | GPU %.4f | physics %.4f | heartbeat %.4f | tris %d | draws %d | mechs %d | parts %d | textures %d | view %dx%d",
				name,
				count / whole,
				frames[math.ceil(count * 0.95)] * 1000,
				cpu / count,
				gpu / count,
				physics / count,
				heartbeat / count,
				triangles // count,
				draws // count,
				mechs,
				parts,
				textures,
				view.X,
				view.Y
			)
		)
	end)
end

return CrowdMeter
