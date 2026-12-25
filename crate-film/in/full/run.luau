--!nocheck
-- Test only, in the Edit session of the hangar's local copy, after its setup.
--   local film = require(game.ReplicatedStorage.KingpinTest.run)
--   film.still(8.6)            one frozen moment (seconds of the film)
--   film.still(8.6, { yard = { sun = 3, exposure = 0.4 } })       the same with other light, for this call
--   film.play(0, 27.65)        plays that part: 1 second black, the film, 1 second black. Returns the frame rate when it's over
--   film.chart("sky" / "card" / "gui"), then film.unchart()
--   film.off()                 gives everything back
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local Players = game:GetService("Players")
local Player = require(script.Parent.player)
local make = require(script.Parent.make)
local study = require(script.Parent.study)
local run = {}
local now, tick_, curtain

local function frame()
	local trial = game:GetService("ReplicatedStorage"):FindFirstChild("HangarPlay")
	local yard = workspace:FindFirstChild("SoloYard")
	if trial and yard and yard:GetAttribute("HangarMiddle") then
		local Plan = require(trial.giant_plan)
		return Plan.axes(yard, 2) * CFrame.new(0, 0, Plan.ARENA - 560)
	end
	return CFrame.new(0, 0, 0)
end
local function ground()
	for _, part in workspace:GetDescendants() do
		if part:IsA("MeshPart") and part.Name:find("YardGround") then
			local look = part:FindFirstChildOfClass("SurfaceAppearance")
			if look then return look:Clone() end
		end
	end
	return nil
end
local function film()
	if not now then
		local gui = if RunService:IsRunning() then Players.LocalPlayer.PlayerGui else StarterGui
		local kit = make(frame(), ground(), gui)
		-- the arena is 16,000 studs away, unseen, and makes Studio hang; the film puts it back at the end
		local yard = workspace:FindFirstChild("SoloYard")
		local arena = yard and yard:FindFirstChild("Arena")
		if arena then arena.Parent = nil; run.arena = { arena, yard } end
		kit.yard = yard
		kit.half = 0.5 -- Studio draws a local picture of 2048 at 1024
		now = Player.new(kit)
		now.said = kit.said
		curtain = Instance.new("ScreenGui")
		curtain.Name, curtain.IgnoreGuiInset, curtain.DisplayOrder, curtain.Enabled = "KingpinCurtain", true, 2000, false
		local black = Instance.new("Frame")
		black.Size, black.BackgroundColor3, black.BorderSizePixel, black.Parent = UDim2.fromScale(1, 1), Color3.new(), 0, curtain
		curtain.Parent = gui
	end
	return now
end
function run.off()
	if tick_ then tick_:Disconnect(); tick_ = nil end
	if now then now.clear(); now = nil end
	if curtain then curtain:Destroy(); curtain = nil end
	if run.arena then run.arena[1].Parent = run.arena[2]; run.arena = nil end
end
-- other light to choose from
local OTHER = {
	B = { fall = { sun = 5, exposure = 0.6 }, yard = { sun = 3.5, exposure = 0.5, ambient = "2C3660", outdoor = "3A4A88" }, void = { sun = 4, exposure = 0.7, ambient = "2A2240", outdoor = "2A2240" }, show = { sun = 3, exposure = 0.5, ambient = "2C3660", outdoor = "3A4A88" } },
	C = { fall = { sun = 8, exposure = 1, ambient = "4A4A78", outdoor = "4A4A78" }, yard = { sun = 6, exposure = 0.9, spec = 1 }, void = { sun = 8, exposure = 1.2, ambient = "4A3A70", outdoor = "4A3A70" }, show = { sun = 6, exposure = 0.9, spec = 1 } },
}
-- a color chart as sky, as a card in the world and as a picture on the screen, to measure how Roblox changes the colors
function run.chart(kind)
	run.off()
	local Lighting = game:GetService("Lighting")
	local camera = workspace.CurrentCamera
	local file = "rbxasset://crate-film/chart.png"
	local parked, made = {}, {}
	for _, item in Lighting:GetChildren() do if item:IsA("Sky") or item:IsA("Atmosphere") or item:IsA("PostEffect") then table.insert(parked, item); item.Parent = nil end end
	local was = { Lighting.ClockTime, Lighting.ExposureCompensation, camera.CameraType, camera.FieldOfView, camera.CFrame }
	local sky = Instance.new("Sky")
	for _, side in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do sky["Skybox" .. side] = file end
	sky.StarCount, sky.CelestialBodiesShown, sky.Parent = 0, false, Lighting
	table.insert(made, sky)
	Lighting.ClockTime, Lighting.ExposureCompensation = 0, 0
	camera.CameraType, camera.FieldOfView, camera.CFrame = Enum.CameraType.Scriptable, 90, CFrame.new(0, 9000, 0)
	local parent
	if kind == "card" then
		local wall = Instance.new("Part")
		wall.Anchored, wall.Transparency, wall.Size, wall.CFrame = true, 1, Vector3.new(120, 120, 0.2), CFrame.new(0, 9000, -90)
		local face = Instance.new("SurfaceGui")
		face.Face, face.LightInfluence, face.Brightness, face.MaxDistance, face.SizingMode, face.CanvasSize, face.Parent = Enum.NormalId.Back, 0, 1, 1e6, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(1024, 1024), wall
		wall.Parent, parent = workspace, face
		table.insert(made, wall)
	elseif kind == "gui" then
		parent = Instance.new("ScreenGui")
		parent.IgnoreGuiInset, parent.Parent = true, StarterGui
		table.insert(made, parent)
	end
	if parent then
		local picture = Instance.new("ImageLabel")
		picture.AnchorPoint, picture.Position, picture.Size, picture.SizeConstraint = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(if kind == "gui" then 0.9 else 1, if kind == "gui" then 0.9 else 1), if kind == "gui" then Enum.SizeConstraint.RelativeYY else Enum.SizeConstraint.RelativeXY
		picture.BackgroundTransparency, picture.Image, picture.Parent = 1, file, parent
	end
	run.unchart = function()
		for _, it in made do it:Destroy() end
		for _, it in parked do it.Parent = Lighting end
		Lighting.ClockTime, Lighting.ExposureCompensation, camera.CameraType, camera.FieldOfView, camera.CFrame = table.unpack(was)
	end
	return `chart {kind} stands, call run.unchart() after the picture`
end
function run.still(T, other)
	if type(other) == "string" then other = OTHER[other] end
	local it = film()
	if tick_ then tick_:Disconnect(); tick_ = nil end
	local was = {}
	for name, values in other or {} do for key, value in values do was[{ name, key }] = it.looks[name][key]; it.looks[name][key] = value end end
	it.relight()
	it.draw(T); task.wait(0.2); it.draw(T)
	for at, value in was do it.looks[at[1]][at[2]] = value end
	return `{T} s stands. {it.said}. Camera {workspace.CurrentCamera.CFrame.Position}, view {workspace.CurrentCamera.ViewportSize}`
end
function run.play(from, to, other)
	local it = film()
	for name, values in OTHER[other] or {} do for key, value in values do it.looks[name][key] = value end end
	it.relight()
	-- every shot once, unseen, so that its pictures are loaded and stay
	Player.KEEP = true
	curtain.Enabled = true
	for _, shot in Player.SHOTS do if shot.at + shot.long > from and shot.at < to then it.draw(math.max(from, shot.at) + 0.01); task.wait(0.5) end end
	it.draw(from); task.wait(1.5)
	local start, count, worst, last = os.clock(), 0, 0, os.clock()
	curtain.Enabled = false
	local done = false
	tick_ = RunService.Heartbeat:Connect(function()
		local T = from + os.clock() - start
		if T >= to then done = true; return end
		it.draw(T)
		local gap = os.clock() - last
		last = os.clock()
		count += 1
		if count > 3 then worst = math.max(worst, gap) end
	end)
	while not done do task.wait(0.1) end
	tick_:Disconnect(); tick_ = nil
	Player.KEEP = false
	curtain.Enabled = true
	task.wait(1)
	curtain.Enabled = false
	return `FILM {from} to {to}: {math.round(count / (to - from))} pictures a second, slowest {math.round(worst * 1000)} ms, view {workspace.CurrentCamera.ViewportSize}`
end
-- every light alone, one after another, to work out the mix. Takes about 100 seconds, prints a line for each
function run.study(kind) -- kind "colors": the short one
	run.off()
	local it = film()
	if tick_ then tick_:Disconnect(); tick_ = nil end
	for index, one in (if kind == "colors" then study.colors() else study.list()) do
		local ok, said = pcall(study.show, it, one, index)
		print(if ok then said else `STUDY {index} failed: {said}`)
		task.wait(one.hold)
	end
	study.over(it)
	run.off()
	return "STUDY over"
end
-- what it costs to turn what the metal reflects, and to change it: the longest and the average frame
function run.turn()
	local it = film()
	it.relight(); it.draw(20.4); task.wait(1.5)
	local said = {}
	local function measure(name, seconds, each)
		local began, last, count, worst = os.clock(), os.clock(), 0, 0
		while os.clock() - began < seconds do
			each(os.clock() - began)
			RunService.Heartbeat:Wait()
			local now_ = os.clock(); count += 1; worst = math.max(worst, now_ - last); last = now_
		end
		table.insert(said, `{name}: {math.round(count / seconds)} frames a second, longest {math.round(worst * 1000)} ms`)
	end
	measure("still", 2, function() end)
	measure("turning", 3, function(t) it.mirrors.gun.SkyboxOrientation = Vector3.new(0, t * 60, 0) end)
	measure("changing twice", 2, function(t)
		local key = if t > 0.5 and t < 1.2 then "gold" else "gun"
		for name, sky in it.mirrors do local parent = if name == key then game:GetService("Lighting") else nil; if sky.Parent ~= parent then sky.Parent = parent end end
	end)
	it.relight()
	return table.concat(said, "; ") .. `. Yard: {#it.yardGlow} glowing looks, {#it.yardNeon} neon parts`
end
return run
