-- Test only, never part of the game. Moves the legs and shows the views for the pictures without the interface. Set the
-- attribute ArenaView of Workspace on the server: "over", "low", "giant", "gully", "road", "flats", "ring", "pit", "air",
-- a number from 1 to 10 for a wreck site, or "Bot5" to look over a bot's shoulder.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
if not workspace:GetAttribute("ArenaTrial") then
	return
end
for _, name in { "Walk", "Turrets", "Hits", "LightSkins" } do
	task.spawn(function()
		local ok, problem = pcall(function()
			require(script.Parent:WaitForChild("Client"):WaitForChild(name)).start()
		end)
		if not ok then
			print("ARENATEST the client can't start", name, problem)
		end
	end)
end
RunService:BindToRenderStep("ArenaView", Enum.RenderPriority.Last.Value + 10, function()
	local from, at = workspace:GetAttribute("ViewFrom"), workspace:GetAttribute("ViewAt")
	if not from then
		return
	end
	for _, screen in Players.LocalPlayer.PlayerGui:GetChildren() do
		if screen:IsA("ScreenGui") then
			screen.Enabled = false
		end
	end
	local camera = workspace.CurrentCamera
	local size = camera.ViewportSize
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView =
		math.deg(2 * math.atan(math.tan(math.rad(workspace:GetAttribute("ViewWide") / 2)) * size.Y / size.X))
	camera.CFrame = CFrame.lookAt(from, at)
	camera.Focus = CFrame.new(at)
end)
-- How far the player's side has the wrecks and the ground, in the view that shows now.
task.spawn(function()
	while task.wait(5) do
		local from = workspace:GetAttribute("ViewFrom")
		if from then
			local count, farthest = 0, 0
			for _, part in workspace.SoloYard.Arena:GetDescendants() do
				if part:IsA("MeshPart") then
					count += 1
					farthest = math.max(farthest, (part.Position - from).Magnitude)
				end
			end
			print(`ARENATEST the player's side has {count} meshes, the farthest {math.round(farthest)} studs off`)
		end
	end
end)
-- Pictures and meshes that were made in memory don't reach the player's side, and the wrecks show a checkerboard there.
-- So this side makes them once more and puts a copy in the place of each one.
task.spawn(function()
	local box = game:GetService("ReplicatedStorage"):WaitForChild("ArenaLooks", 30)
	if not box then
		return
	end
	local ok, made = pcall(function()
		return require(box.Make)()
	end)
	if not ok then
		print("ARENATEST the player's side can't make the wrecks", made)
		return
	end
	local shown = Instance.new("Folder")
	shown.Name = "ShownWrecks"
	shown.Parent = workspace
	local count = 0
	local function show(part)
		local source = part:IsA("MeshPart") and made.meshes[part.Name]
		if not source then
			return
		end
		local copy = source:Clone()
		copy.Name = part.Name
		copy.Anchored = true
		copy.CanCollide, copy.CanTouch, copy.CanQuery = false, false, false
		copy.Material, copy.Color = part.Material, part.Color
		copy.Size, copy.CFrame = part.Size, part.CFrame
		local paint = made.paints[part.Name]
		if paint then
			made.looks[paint]:Clone().Parent = copy
		end
		part.Transparency = 1
		part.CastShadow = false
		copy.Parent = shown
		part.Destroying:Once(function()
			copy:Destroy()
		end)
		count += 1
	end
	local arena = workspace.SoloYard.Arena
	arena.DescendantAdded:Connect(show)
	for _, part in arena:GetDescendants() do
		show(part)
	end
	print(`ARENATEST the player's side shows {count} meshes of the wrecks`)
	-- Far wrecks take a smaller copy of their pictures, like the game does with uploaded ones.
	local Look = require(box.Look)
	local last
	while task.wait(1) do
		local now = workspace.CurrentCamera.CFrame.Position
		if not last or (now - last).Magnitude > 60 or count ~= #shown:GetChildren() then
			last, count = now, #shown:GetChildren()
			Look.sharp(shown, made)
		end
	end
end)
-- Speed: how long frames take in a view, with and without the wrecks or the mechs. The first second of each turn is not
-- counted, because things load then.
local StatsService = game:GetService("Stats")
workspace:GetAttributeChangedSignal("SpeedOf"):Connect(function()
	local what = workspace:GetAttribute("SpeedOf")
	local wrecks = workspace:FindFirstChild("ShownWrecks")
		or game:GetService("ReplicatedStorage"):FindFirstChild("ShownWrecks")
	local mode = what and string.split(what, ", ")[2]
	if wrecks then
		wrecks.Parent = if mode == "no wrecks" then game:GetService("ReplicatedStorage") else workspace
	end
	for _, mech in workspace.Mechs:GetDescendants() do
		if mech:IsA("BasePart") then
			mech.LocalTransparencyModifier = if mode == "no mechs" then 1 else 0
		end
	end
	if not what then
		return
	end
	task.wait(1)
	local frames, cpu, gpu = {}, 0, 0
	local ends = os.clock() + 3.8
	while os.clock() < ends and workspace:GetAttribute("SpeedOf") == what do
		table.insert(frames, RunService.RenderStepped:Wait())
		cpu += StatsService.RenderCPUFrameTime
		gpu += StatsService.RenderGPUFrameTime
	end
	table.sort(frames)
	local sum = 0
	for _, seconds in frames do
		sum += seconds
	end
	local function ms(value)
		return math.round(value * 10000) / 10
	end
	print(
		`ARENATEST SPEED {what}: {math.round(#frames / sum)} FPS, frame {ms(sum / #frames)} ms, slowest 1% {ms(
			frames[math.max(1, math.ceil(#frames * 0.99))]
		)} ms, render CPU {math.round(cpu / #frames * 10) / 10}, GPU {math.round(gpu / #frames * 10) / 10}, {StatsService.SceneDrawcallCount} draws, {math.round(
			StatsService.SceneTriangleCount / 1000
		)}k triangles, quality {UserSettings():GetService("UserGameSettings").SavedQualityLevel.Name}`
	)
end)
