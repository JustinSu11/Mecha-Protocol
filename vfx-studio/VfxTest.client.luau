--!strict
-- Test only, never merged. Freezes the new weapon effects at five ages, side by side, for one still each.
-- Set the attribute VfxShow on Workspace (client) to a weapon, "Colors", "Bots 1" (follows Bot1), or "" to clear.
-- A name that ends in " far" shows the light version that phones get.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Client = script.Parent:WaitForChild("Client")
local Bursts = require(Client:WaitForChild("Bursts")) :: any
local Tracers = require(Client:WaitForChild("Tracers")) :: any
local PartBlock = require(Shared:WaitForChild("PartBlock")) :: any
local ShotFx = require(Shared:WaitForChild("ShotFx")) :: any

local STAGE = CFrame.new(0, 4000, 14000)
local GAP = 78
local GUN_AGES, HIT_AGES, BLAST_AGES =
	{ 0.02, 0.05, 0.1, 0.25, 0.8 }, { 0.02, 0.07, 0.16, 0.45, 1.2 }, { 0.03, 0.12, 0.3, 0.8, 1.8 }
local SHOWS: { [string]: { gun: string?, hit: string, where: string } } = {
	Cannon = { gun = "JunkCannon", hit = "Slug", where = "block" },
	MachineGun = { gun = "JunkMachineGun", hit = "Hit", where = "block" },
	Scattergun = { gun = "JunkScattergun", hit = "Hit", where = "block" },
	Railgun = { gun = "JunkRailgun", hit = "Rail", where = "block" },
	Launcher = { gun = "JunkLauncher", hit = "Burst", where = "floor" },
	Mortar = { gun = "JunkMortar", hit = "Burst", where = "floor" },
	Flak = { gun = "JunkFlak", hit = "AirBurst", where = "air" },
	Missile = { gun = "JunkMissile", hit = "Missile", where = "block" },
	Fist = { hit = "Punch", where = "block" },
	Grind = { hit = "Grind", where = "block" },
	Wreck = { hit = "Wreck", where = "floor" },
}
local COLORS = { "JunkCannon", "WarlordCannon", "ColossusCannon", "GodCannon", "GodRailgun" }

local folder = Instance.new("Folder")
folder.Name = "VfxStage"
folder.Parent = workspace
local holding: { RBXScriptConnection } = {}
local frozen: { ParticleEmitter } = {}
local run = 0

local function box(size: Vector3, at: CFrame, color: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanQuery = false
	part.Size, part.CFrame, part.Color, part.Material = size, at, color, material
	part.Parent = folder
	return part
end

local function clear()
	for _, connection in holding do
		connection:Disconnect()
	end
	table.clear(holding)
	for _, emitter in frozen do
		local spot = emitter.Parent
		if spot then
			spot:Destroy()
		end
	end
	table.clear(frozen)
	folder:ClearAllChildren()
end

-- The effect as it looks at one age: without what starts later, and with emitters that stay.
local function until_(effect: any, age: number): any
	local layers = {}
	for _, layer in effect.layers do
		if layer.at <= age then
			table.insert(layers, layer)
		end
	end
	return { layers = layers, skipped = effect.skipped, kept = true }
end

local function emitters(): { [ParticleEmitter]: boolean }
	local found = {}
	for _, root in { workspace.Terrain :: Instance, folder } do
		for _, item in root:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				found[item] = true
			end
		end
	end
	return found
end

type Play = { age: number, start: () -> () }
local function freezeAll(plays: { Play }, name: string)
	local before = emitters()
	local longest = 0
	for _, play in plays do
		longest = math.max(longest, play.age)
	end
	local began: { [Play]: number } = {}
	local start = os.clock()
	for _, play in plays do
		task.delay(longest - play.age, function()
			began[play] = os.clock()
			play.start()
		end)
	end
	repeat
		RunService.Heartbeat:Wait()
	until os.clock() - start >= longest
	local now = os.clock()
	for emitter in emitters() do
		if not before[emitter] then
			emitter.TimeScale = 0
			table.insert(frozen, emitter)
		end
	end
	local lamps: { [PointLight]: number } = {}
	for _, item in workspace.Terrain:GetDescendants() do
		if item:IsA("PointLight") and item.Enabled then
			lamps[item] = item.Brightness
		end
	end
	table.insert(
		holding,
		RunService.PreRender:Connect(function()
			for lamp, brightness in lamps do
				lamp.Enabled = true
				lamp.Brightness = brightness
			end
		end)
	)
	for _, item in workspace:GetChildren() do
		if item.Name == "EffectRing" or item.Name == "EffectBall" then
			local copy = item:Clone()
			item:Destroy()
			copy.Parent = folder
		end
	end
	local ages = {}
	for _, play in plays do
		table.insert(ages, string.format("%.3f", now - (began[play] or now)))
	end
	print(`VFX READY {name}: real ages {table.concat(ages, " ")}`)
end

local function look(far: boolean)
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	local away = if far then 620 else 240
	camera.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(25)) * 240 / away))
	local at = STAGE * CFrame.lookAt(Vector3.new(0, 48, away), Vector3.new(0, 42, 0))
	table.insert(
		holding,
		RunService.PreRender:Connect(function()
			camera.CameraType = Enum.CameraType.Scriptable
			camera.CFrame = at
		end)
	)
end

local function stand(id: string, index: number, x: number): (BasePart, CFrame)
	-- The gun looks to the right, seen from the camera.
	local frame = STAGE * CFrame.new(x - 28, 78, 0) * CFrame.Angles(0, -math.pi / 2, 0)
	local gun = PartBlock.create(id, index, frame)
	gun.Anchored = true
	gun.Parent = folder
	return gun, frame * CFrame.new(0, 0, -gun.Size.Z / 2)
end

local function ground()
	box(Vector3.new(700, 4, 420), STAGE * CFrame.new(0, -2, -60), Color3.fromRGB(150, 112, 82), Enum.Material.Sand)
	-- Dark metal behind the left half, open sky behind the right half.
	box(Vector3.new(300, 160, 4), STAGE * CFrame.new(-160, 60, -50), Color3.fromRGB(58, 62, 70), Enum.Material.Metal)
end

local function hitAt(where: string, x: number): (CFrame, BasePart?, CFrame?)
	local floor = Bursts.facing((STAGE * CFrame.new(x, 0, 10)).Position, Vector3.yAxis)
	if where == "floor" then
		return floor, nil, floor
	elseif where == "air" then
		return CFrame.new((STAGE * CFrame.new(x, 30, 0)).Position) * CFrame.Angles(math.pi / 2, 0, 0), nil, nil
	end
	local block =
		box(Vector3.new(30, 30, 10), STAGE * CFrame.new(x, 18, 0), Color3.fromRGB(120, 124, 130), Enum.Material.Metal)
	return Bursts.facing((STAGE * CFrame.new(x, 20, 5)).Position, Vector3.zAxis), block, floor
end

local function stage(name: string, far: boolean)
	local show = SHOWS[name]
	ground()
	look(far)
	local plays: { Play } = {}
	for i = 1, 5 do
		local x = (i - 3) * GAP
		if show.gun then
			local gun, tip = stand(show.gun, i, x)
			local fx = Bursts.look(gun)
			if fx and fx.muzzle then
				local effect = until_(fx.muzzle, GUN_AGES[i])
				table.insert(plays, {
					age = GUN_AGES[i],
					start = function()
						Bursts.show(effect, tip, fx.strength, { on = gun })
					end,
				})
			else
				warn(`VFX PROBLEM: {show.gun} has no muzzle effect`)
			end
		end
		local ages = if show.where == "block" then HIT_AGES else BLAST_AGES
		local at, block, floor = hitAt(show.where, x)
		local effect = until_(ShotFx.hits[show.hit], ages[i])
		table.insert(plays, {
			age = ages[i],
			start = function()
				Bursts.show(effect, at, if show.hit == "Wreck" then 0.6 else 1, { on = block, floor = floor })
			end,
		})
	end
	task.wait(1)
	freezeAll(plays, name)
end

local function colors()
	ground()
	look(false)
	local plays: { Play } = {}
	for i, id in COLORS do
		local x = (i - 3) * GAP
		local gun, tip = stand(id, i, x)
		local fx = Bursts.look(gun)
		if not fx then
			warn(`VFX PROBLEM: {id} has no look`)
			continue
		end
		local muzzle = until_(fx.muzzle, 0.05)
		table.insert(plays, {
			age = 0.05,
			start = function()
				Bursts.show(muzzle, tip, fx.strength, { on = gun })
			end,
		})
		local at, block, floor = hitAt("block", x)
		for _, hit in fx.hits do
			local effect = until_(hit, 0.1)
			table.insert(plays, {
				age = 0.1,
				start = function()
					Bursts.show(effect, at, fx.strength, { on = block, floor = floor })
				end,
			})
			break
		end
	end
	task.wait(1)
	freezeAll(plays, "Colors")
end

-- Real shots that keep flying, with the hits behind them. Take a few stills at any moment.
local function bolts(mine: number)
	ground()
	look(false)
	local ids = { "JunkMachineGun", "JunkCannon", "JunkScattergun", "JunkFlak", "JunkLauncher" }
	local guns = {}
	for i, id in ids do
		local gun, tip = stand(id, i, -2 * GAP)
		gun.CFrame += Vector3.new(0, 34 - i * 22, i * 4)
		guns[i] = { gun = gun, from = tip.Position + Vector3.new(0, 34 - i * 22, i * 4) }
	end
	print("VFX READY Bolts: they fly 330 studs again and again")
	while run == mine do
		for _, item in guns do
			local to = item.from + Vector3.new(330, 0, 0)
			Tracers.show({ { from = item.from, to = to, gun = item.gun } })
			Bursts.flash(item.gun, CFrame.lookAlong(item.from, Vector3.xAxis))
		end
		task.wait(0.13)
	end
end

local function follow(name: string)
	local mechs = workspace:WaitForChild("Mechs")
	local camera = workspace.CurrentCamera
	camera.FieldOfView = 70
	table.insert(
		holding,
		RunService.PreRender:Connect(function()
			local mech = mechs:FindFirstChild(name)
			local root = mech and (mech :: Model).PrimaryPart
			if not root then
				return
			end
			local nearest, best = nil :: Vector3?, math.huge
			for _, other in mechs:GetChildren() do
				local spot = other:IsA("Model") and other.PrimaryPart
				if other ~= mech and spot and (spot.Position - root.Position).Magnitude < best then
					nearest, best = spot.Position, (spot.Position - root.Position).Magnitude
				end
			end
			local target = nearest or root.Position + root.CFrame.LookVector * 100
			local way = (target - root.Position) * Vector3.new(1, 0, 1)
			way = if way.Magnitude > 1 then way.Unit else Vector3.zAxis
			local side = way:Cross(Vector3.yAxis)
			camera.CameraType = Enum.CameraType.Scriptable
			camera.CFrame = CFrame.lookAt(
				root.Position - way * 190 + side * 70 + Vector3.yAxis * 80,
				target:Lerp(root.Position, 0.5)
			)
		end)
	)
	print(`VFX READY {name}: follows it until VfxShow changes`)
end

local function change()
	run += 1
	local mine = run
	clear()
	local wanted = workspace:GetAttribute("VfxShow")
	if typeof(wanted) ~= "string" or wanted == "" then
		return
	end
	local far = wanted:sub(-4) == " far"
	local name = if far then wanted:sub(1, -5) else wanted
	if name == "Colors" then
		colors()
	elseif name == "Bolts" then
		bolts(mine)
	elseif SHOWS[name] then
		stage(name, far)
	elseif name:sub(1, 3) == "Bot" then
		follow(name)
	else
		warn(`VFX PROBLEM: nothing is called {name}`)
	end
end
workspace:GetAttributeChangedSignal("VfxShow"):Connect(change)

-- What piles up, and how smooth it is.
local pictures, slowest = 0, 0
RunService.PreRender:Connect(function(seconds)
	pictures += 1
	slowest = math.max(slowest, seconds)
end)
while true do
	pictures, slowest = 0, 0
	task.wait(10)
	local spots, inUse = 0, 0
	for _, item in workspace.Terrain:GetChildren() do
		if item:IsA("Attachment") then
			spots += 1
			if item.Name == "Shot" then
				inUse += 1
			end
		end
	end
	print(
		string.format(
			"VFX STATS %.0f FPS, slowest picture %.0f ms, %d attachments on Terrain, %d of them shots",
			pictures / 10,
			slowest * 1000,
			spots,
			inUse
		)
	)
end
