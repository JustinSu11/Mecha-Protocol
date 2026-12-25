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
local TvScale = require(Client:WaitForChild("TvScale"))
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
		TvScale.fit(gui) -- as CrateFilm does, else the pictures come out too small in a big window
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
-- the yard's lamps change over twelve frames
local function settle(it, T)
	for _ = 1, 14 do it.draw(T) end
end
local function still(T, plain)
	local it = film(plain)
	stop()
	settle(it, T); task.wait(0.3); it.draw(T)
	return `{T} s stands. {it.said}. Camera {workspace.CurrentCamera.CFrame.Position}, view {workspace.CurrentCamera.ViewportSize}`
end
function run.still(T) return still(T, false) end
function run.solid(T) return still(T, true) end
-- One frozen moment with the gun's own glow made stronger and a lamp between the gun and the camera, to find the right light
function run.tune(T, glow, key)
	local said = still(T, false)
	local folder = workspace:FindFirstChild("CrateFilm")
	for _, item in folder.Gun:GetDescendants() do
		if item:IsA("SurfaceAppearance") then pcall(function()
			local own = item:GetAttribute("Own") or item.EmissiveStrength
			item:SetAttribute("Own", own)
			item.EmissiveStrength = own * glow
		end) end
	end
	local old = folder:FindFirstChild("TuneLamp")
	if old then old:Destroy() end
	if key > 0 then
		-- the middle of the gun
		local sum, count = Vector3.zero, 0
		for _, item in folder.Gun:GetDescendants() do
			if item:IsA("BasePart") and (item.Position - workspace.CurrentCamera.CFrame.Position).Magnitude < 2000 then sum += item.Position; count += 1 end
		end
		local middle = sum / math.max(count, 1)
		local eye = workspace.CurrentCamera.CFrame.Position
		local holder = Instance.new("Part")
		holder.Name, holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CastShadow, holder.Transparency, holder.Size = "TuneLamp", true, false, false, false, 1, Vector3.one
		holder.Position = middle + (eye - middle).Unit * 38 + Vector3.new(0, 20, 0)
		local lamp = Instance.new("PointLight")
		lamp.Color, lamp.Range, lamp.Brightness, lamp.Shadows, lamp.Parent = Color3.fromHex("DCD6FF"), 100, key, false, holder
		holder.Parent = folder
	end
	return `{said}. Glow {glow}, lamp {key}`
end
-- The last picture with other strengths of the lamp at the gun and of the two in front of the letters, to find the right ones
function run.lamps(T, gun, fill)
	local lamps = KingpinLooks.LOOKS.show.lamps
	local own = { lamps[1].brightness, lamps[2].brightness, lamps[3].brightness }
	lamps[1].brightness, lamps[2].brightness, lamps[3].brightness = gun, fill, fill
	local said = still(T, false)
	lamps[1].brightness, lamps[2].brightness, lamps[3].brightness = own[1], own[2], own[3]
	return `{said}. Gun's lamp {gun}, the letters' lamps {fill}`
end
-- What makes a thing look as it does: changes one thing of the moment that stands, and gives it back at the next call
local undo = {}
local function set(item, key, value)
	local was = item[key]
	table.insert(undo, function() item[key] = was end)
	item[key] = value
end
local PROBES = {}
function PROBES.plain() end
function PROBES.backdrop(ring)
	for _, item in ring:GetDescendants() do if item:IsA("BasePart") and item.Name:find("YardFar") then set(item, "Transparency", 1) end end
end
function PROBES.glow(ring)
	for _, item in ring:GetDescendants() do
		if item:IsA("SurfaceAppearance") then set(item, "EmissiveStrength", 0) elseif item:IsA("BasePart") and item.Material == Enum.Material.Neon then set(item, "Color", Color3.new()) end
	end
end
function PROBES.lights()
	for _, item in workspace.SoloYard:GetDescendants() do if item:IsA("Light") then set(item, "Enabled", false) end end
end
function PROBES.sun() set(game:GetService("Lighting"), "Brightness", 0) end
function PROBES.mirror()
	set(game:GetService("Lighting"), "EnvironmentSpecularScale", 0)
	set(game:GetService("Lighting"), "EnvironmentDiffuseScale", 0)
end
function PROBES.precise(ring)
	for _, item in ring:GetDescendants() do if item:IsA("MeshPart") then pcall(set, item, "RenderFidelity", Enum.RenderFidelity.Precise) end end
end
function PROBES.lampshadows()
	for _, item in workspace.CrateFilm:GetDescendants() do if item:IsA("Light") then set(item, "Shadows", false) end end
end
function PROBES.noair()
	for _, item in workspace.CrateFilm:GetDescendants() do if item:IsA("SurfaceGui") and item.Parent.Parent.Name:find("^Haze") then set(item, "Enabled", false) end end
end
function run.probe(name)
	for i = #undo, 1, -1 do pcall(undo[i]) end
	undo = {}
	PROBES[name](workspace.SoloYard.HangarRing)
	return `probe {name}: {#undo} things changed`
end
-- What stands in the bay behind the letters
function run.bay()
	local place, all = frame(), {}
	for _, item in workspace.SoloYard:GetDescendants() do
		if item:IsA("BasePart") and item.Transparency < 1 then
			local at = place:PointToObjectSpace(item.Position)
			local mesh = item:FindFirstChildOfClass("SpecialMesh")
			if mesh or (math.abs(at.X) < 190 and at.Z > 500 and at.Z < 1300) then
				local look = item:FindFirstChildOfClass("SurfaceAppearance")
				local key = `{item.Name} {item.ClassName} {item.Material.Name} #{item.Color:ToHex()} fidelity {if item:IsA("MeshPart") then item.RenderFidelity.Name else "-"} glow {if look then `{look.EmissiveStrength} #{look.EmissiveTint:ToHex()} color #{look.Color:ToHex()}` else "-"} see-through {item.LocalTransparencyModifier}`
				local one = all[key] or { 0, at, item.Size }
				one[1] += 1
				all[key] = one
			end
		end
	end
	local lines = {}
	for key, one in all do table.insert(lines, `{one[1]} x {key} at {one[2]} size {one[3]}`) end
	table.sort(lines)
	return table.concat(lines, "\n")
end
function run.play(from, to)
	local it = film(false)
	stop()
	curtain.Enabled = true
	-- every shot once, unseen, so that its pictures are loaded
	for i, shot in KingpinShots.SHOTS do if shot.at + shot.long > from and shot.at < to then it.load(i); it.draw(math.max(from, shot.at) + 0.01); task.wait(0.5) end end
	settle(it, from); task.wait(1.5)
	local start, count, worst, last, slow, earlier = os.clock(), 0, 0, os.clock(), {}, 0
	-- What Roblox itself says each picture took on the processor and on the graphics card
	local Stats, drawn = game:GetService("Stats"), {}
	local memory, most, nextLook = {}, 0, 0
	local function look(T)
		local ok, textures, all = pcall(function() return Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsTexture), Stats:GetTotalMemoryUsageMb() end)
		if ok then most = math.max(most, textures); table.insert(memory, `{math.round(T)} s: {math.round(textures)} of {math.round(all)}`) end
	end
	look(-1)
	curtain.Enabled = false
	local done = false
	tick_ = RunService.Heartbeat:Connect(function()
		local T = from + os.clock() - start
		if T >= to then done = true; return end
		local before = os.clock()
		it.draw(T)
		local own = os.clock() - before
		local gap = os.clock() - last
		last = os.clock()
		count += 1
		if count > 3 then
			worst = math.max(worst, gap)
			if gap > 0.03 then table.insert(slow, `{math.round(T * 100) / 100} s: {math.round(gap * 1000)} (ours {math.round(own * 1000)}, the one before {math.round(earlier * 1000)})`) end
		end
		earlier = own
		if T >= nextLook then nextLook = T + 2; look(T) end
		table.insert(drawn, { T, Stats.RenderCPUFrameTime or 0, Stats.RenderGPUFrameTime or 0, Stats.FrameTime or 0 })
	end)
	while not done do task.wait(0.1) end
	stop()
	curtain.Enabled = true
	task.wait(1)
	curtain.Enabled = false
	look(to + 1)
	print(`MEMORY of all pictures and surfaces, in MB, of everything: {table.concat(memory, ", ")}. Most {math.round(most)}`)
	for column, name in { "processor", "graphics card", "whole picture" } do
		table.sort(drawn, function(a, b) return a[column + 1] > b[column + 1] end)
		local most = {}
		for i = 1, math.min(25, #drawn) do most[i] = `{math.round(drawn[i][1] * 100) / 100} s: {math.round(drawn[i][column + 1] * 100) / 100}` end
		print(`SLOWEST by {name}: {table.concat(most, ", ")}. In the middle {math.round(drawn[math.max(1, #drawn // 2)][column + 1] * 100) / 100}`)
	end
	return `FILM {from} to {to}: {math.round(count / (to - from))} pictures a second, slowest {math.round(worst * 1000)} ms, view {workspace.CurrentCamera.ViewportSize}. Over 30 ms: {table.concat(slow, ", ")}`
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
