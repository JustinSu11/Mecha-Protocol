-- Test only, never part of the game. Moves the legs and shows the views for the pictures without the interface. Set the
-- attribute ArenaView of Workspace on the server: "over", "low", "giant", "gully", "road", "flats", "ring", "pit", "air",
-- a number from 1 to 10 for a wreck site, or "Bot5" to look over a bot's shoulder.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
if not workspace:GetAttribute("ArenaTrial") then
	return
end
for _, name in { "Walk", "Turrets", "Hits", "LightSkins", "SmallThings", "ArenaEdge" } do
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
-- The small things that this side has put up, by the folders of the wrecks they belong to.
local function smallParts()
	local list = {}
	for _, folder in workspace:GetChildren() do
		if folder:IsA("Folder") and string.match(folder.Name, "SmallThings$") then
			for _, part in folder:GetChildren() do
				table.insert(list, part)
			end
		end
	end
	return list
end
-- How far the player's side has the wrecks, in the view that shows now, and how many small things stand.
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
			print(
				`ARENATEST the player's side has {count} meshes, the farthest {math.round(farthest)} studs off, and {#smallParts()} parts of small things, {math.round(
					game:GetService("Stats"):GetTotalMemoryUsageMb()
				)} MB in all`
			)
		end
	end
end)
-- What a mech broke on its way through a wreck: ArenaCrushing is on while it walks.
local before = {}
workspace:GetAttributeChangedSignal("ArenaCrushing"):Connect(function()
	if workspace:GetAttribute("ArenaCrushing") then
		table.clear(before)
		for _, part in smallParts() do
			before[part] = { part.Size, part.CFrame }
		end
		return
	end
	local flat, fallen, names = 0, 0, {}
	for part, was in before do
		if part.Parent and part.Size.Y < was[1].Y * 0.5 then
			flat += 1
		elseif part.Parent and part.CFrame.UpVector:Dot(was[2].UpVector) < 0.5 then
			fallen += 1
		else
			continue
		end
		local name = string.match(part.Name, "^(.*)_") or part.Name
		names[name] = (names[name] or 0) + 1
	end
	local list = {}
	for name, count in names do
		table.insert(list, `{count} {name}`)
	end
	table.sort(list)
	print(`ARENATEST crushed: {flat} parts are flat, {fallen} fell over: {table.concat(list, ", ")}`)
end)
-- Speed: how long frames take in a view, with and without the wrecks or the mechs. The first second of each turn is not
-- counted, because things load then.
local StatsService = game:GetService("Stats")
workspace:GetAttributeChangedSignal("SpeedOf"):Connect(function()
	local what = workspace:GetAttribute("SpeedOf")
	local mode = what and string.split(what, ", ")[2]
	for _, part in workspace.SoloYard.Arena:GetDescendants() do
		if part:IsA("BasePart") then
			part.LocalTransparencyModifier = if mode == "no wrecks" then 1 else 0
		end
	end
	for _, part in smallParts() do
		part.LocalTransparencyModifier = if mode == "no wrecks" or mode == "no small things" then 1 else 0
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
