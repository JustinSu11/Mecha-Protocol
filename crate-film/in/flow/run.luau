--!nocheck
-- Test only, in the Edit session of the hangar's local copy. It plays the game's own film (folder Client), with pictures from the disk.
--   local film = require(game.ReplicatedStorage.KingpinTest.run)
--   film.still(8.6)            one frozen moment (seconds of the film)
--   film.solid(8.6)            the same without any picture: only crate, ground, gun and yard
--   film.play(0, 27.65)        1 second black, the film, 1 second black. Returns the frame rate when it's over
--   film.study()               every light alone, about two minutes
--   film.off()                 gives everything back
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local Players = game:GetService("Players")
local Client = script.Parent:WaitForChild("Client")
local KingpinFilm = require(Client:WaitForChild("KingpinFilm"))
local KingpinLooks = require(Client:WaitForChild("KingpinLooks"))
local KingpinShots = require(Client:WaitForChild("KingpinShots"))
local make = require(script.Parent.make)
local study = require(script.Parent.study)
local run = {}
local now, isPlain, tick_, curtain, arena, gui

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
local function stop()
	if tick_ then tick_:Disconnect(); tick_ = nil end
end
function run.off()
	stop()
	if now then now.clear(); now = nil end
	if gui then gui:Destroy(); gui = nil end
	local left = workspace:FindFirstChild("CrateFilm")
	if left then left:Destroy() end
	if curtain then curtain:Destroy(); curtain = nil end
	if arena then arena[1].Parent = arena[2]; arena = nil end
end
local function film(plain)
	if now and isPlain ~= plain then run.off() end
	if not now then
		isPlain = plain
		local home = if RunService:IsRunning() then Players.LocalPlayer.PlayerGui else StarterGui
		gui = Instance.new("ScreenGui")
		gui.Name, gui.IgnoreGuiInset, gui.DisplayOrder, gui.ZIndexBehavior, gui.Parent = "KingpinGui", true, 1000, Enum.ZIndexBehavior.Global, home
		local kit = make(frame(), ground(), gui, plain)
		-- the arena is 16,000 studs away, unseen, and makes Studio hang; run.off() puts it back
		local yard = workspace:FindFirstChild("SoloYard")
		local far = yard and yard:FindFirstChild("Arena")
		if far then arena = { far, yard }; far.Parent = nil end
		now = KingpinFilm.new(kit)
		now.said, now.gui = kit.said, gui
		curtain = Instance.new("ScreenGui")
		curtain.Name, curtain.IgnoreGuiInset, curtain.DisplayOrder, curtain.Enabled = "KingpinCurtain", true, 2000, false
		local black = Instance.new("Frame")
		black.Size, black.BackgroundColor3, black.BorderSizePixel, black.Parent = UDim2.fromScale(1, 1), Color3.new(), 0, curtain
		curtain.Parent = home
	end
	return now
end
local function still(T, plain)
	local it = film(plain)
	stop()
	it.draw(T); task.wait(0.3); it.draw(T)
	return `{T} s stands. {it.said}. Camera {workspace.CurrentCamera.CFrame.Position}, view {workspace.CurrentCamera.ViewportSize}`
end
function run.still(T) return still(T, false) end
function run.solid(T) return still(T, true) end
function run.play(from, to)
	local it = film(false)
	stop()
	curtain.Enabled = true
	-- every shot once, unseen, so that its pictures are loaded
	for i, shot in KingpinShots.SHOTS do if shot.at + shot.long > from and shot.at < to then it.load(i); it.draw(math.max(from, shot.at) + 0.01); task.wait(0.5) end end
	it.draw(from); task.wait(1.5)
	local start, count, worst, last, slow = os.clock(), 0, 0, os.clock(), {}
	curtain.Enabled = false
	local done = false
	tick_ = RunService.Heartbeat:Connect(function()
		local T = from + os.clock() - start
		if T >= to then done = true; return end
		it.draw(T)
		local gap = os.clock() - last
		last = os.clock()
		count += 1
		if count > 3 then
			worst = math.max(worst, gap)
			if gap > 0.034 then table.insert(slow, `{math.round(T * 100) / 100} s: {math.round(gap * 1000)}`) end
		end
	end)
	while not done do task.wait(0.1) end
	stop()
	curtain.Enabled = true
	task.wait(1)
	curtain.Enabled = false
	return `FILM {from} to {to}: {math.round(count / (to - from))} pictures a second, slowest {math.round(worst * 1000)} ms, view {workspace.CurrentCamera.ViewportSize}. Over 34 ms: {table.concat(slow, ", ")}`
end
function run.study()
	local it = film(true)
	stop()
	for index, one in study.list() do
		local ok, said = pcall(study.show, it, KingpinLooks.LOOKS, one, index)
		print(if ok then said else `STUDY {index} failed: {said}`)
		task.wait(one.hold)
	end
	study.over(it, KingpinLooks.LOOKS)
	run.off()
	return "STUDY over"
end
return run
