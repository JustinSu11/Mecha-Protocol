--!strict
-- Test only, never merged. Freezes the new weapon effects at five ages, side by side, for one still each.
-- Set the attribute VfxShow on Workspace (client) to a weapon, "Colors", "Bots 1" (follows Bot1), or "" to clear.
-- A name that ends in " far" shows the light version that phones get.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Client = script.Parent:WaitForChild("Client")
local Bursts = require(Client:WaitForChild("Bursts")) :: any
local Rails = require(Client:WaitForChild("Rails")) :: any
local Tracers = require(Client:WaitForChild("Tracers")) :: any
local Barrel = require(Shared:WaitForChild("Barrel")) :: any
local Parts = require(Shared:WaitForChild("Parts")) :: any
local PartBlock = require(Shared:WaitForChild("PartBlock")) :: any
local ShotFx = require(Shared:WaitForChild("ShotFx")) :: any
local Skies = require(Shared:WaitForChild("Skies")) :: any
local Vfx = require(Shared:WaitForChild("Vfx")) :: any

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
local lit: { PointLight } = {}
local run = 0
-- What stuck to a gun would vanish as soon as its emitters are free again, so they stay busy this long. The particles
-- count toward the limit of the game for as long, so the next stage waits for it.
local STAYS = 12
local HOLD = {
	layer = 1,
	kind = "Puffs",
	puff = "Glow",
	at = 0,
	lasts = STAYS,
	color = { 0, 0, 0 },
	from = 0,
	to = 0,
	count = 0,
	speed = 0,
	sticks = true,
	light = true,
}
local freeAt = 0

local function box(size: Vector3, at: CFrame, color: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanQuery = false
	part.Size, part.CFrame, part.Color, part.Material = size, at, color, material
	part.Parent = folder
	return part
end

-- The sky that the attribute VfxSky names, on this device only, the way ArenaRotation sets it.
local function setSky()
	local name = workspace:GetAttribute("VfxSky") or "Clear"
	local sky = Skies.list[name]
	if not sky then
		warn(`VFX PROBLEM: no sky is called {name}`)
		return
	end
	local function swap(effect: Instance, known: string)
		local old = Lighting:FindFirstChild(known)
		if old then
			old:Destroy()
		end
		effect.Name = known
		effect.Parent = Lighting
	end
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
	clouds.Cover, clouds.Density, clouds.Color = sky.clouds.cover, sky.clouds.density, sky.clouds.color
	clouds.Enabled = true
	clouds.Parent = workspace.Terrain
	local dome = Instance.new("Sky")
	dome.SkyboxBk, dome.SkyboxDn, dome.SkyboxFt = "", "", ""
	dome.SkyboxLf, dome.SkyboxRt, dome.SkyboxUp = "", "", ""
	swap(dome, "YardSky")
	local air = Instance.new("Atmosphere")
	air.Density, air.Haze, air.Glare = sky.air.density, sky.air.haze, sky.air.glare
	air.Color, air.Decay = sky.air.color, sky.air.decay
	swap(air, "YardAir")
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Contrast, grade.Saturation, grade.TintColor = sky.grade.contrast, sky.grade.saturation, sky.grade.tint
	swap(grade, "YardGrade")
	Lighting.ClockTime, Lighting.Brightness = sky.clock, sky.sun
	Lighting.Ambient, Lighting.OutdoorAmbient = sky.ambient, sky.outdoors
	Lighting.ExposureCompensation = Skies.EXPOSURE
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = Skies.DIFFUSE, Skies.SPECULAR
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
	for _, lamp in lit do
		local spot = lamp.Parent
		if spot then
			spot:Destroy()
		end
	end
	table.clear(lit)
	folder:ClearAllChildren()
end

-- The effect as it looks at one age: without what starts later, and with emitters that stay.
local function until_(effect: any, age: number): any
	local layers = { HOLD }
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
			table.insert(lit, item)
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
	freeAt = os.clock() + STAYS + 1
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

-- Where the shots of a gun leave it, found the way the game does it. It looks for the joint of a gun on a mech.
local function muzzle(gun: BasePart): CFrame
	local front = gun.CFrame * CFrame.new(0, 0, -gun.Size.Z / 2)
	local far = gun.CFrame * Vector3.new(0, 0, -300)
	if not gun:FindFirstChild("SkinJoint") then
		local joint = Instance.new("Weld")
		joint.Name = "SkinJoint"
		joint.Parent = gun
	end
	local mouth = Barrel.mouth(gun, far)
	if mouth then
		return CFrame.lookAlong(mouth, Barrel.pipe(gun, far))
	end
	return CFrame.lookAlong(Barrel.tip(gun, far, front.Position, os.clock()), front.LookVector)
end

local function stand(id: string, index: number, x: number): (BasePart, CFrame)
	-- The gun looks to the right, seen from the camera.
	local frame = STAGE * CFrame.new(x - 28, 78, 0) * CFrame.Angles(0, -math.pi / 2, 0)
	local gun = PartBlock.create(id, index, frame)
	gun.Anchored = true
	gun.Parent = folder
	return gun, muzzle(gun)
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
	local rails = {}
	for i, id in { "JunkRailgun", "GodRailgun" } do
		local gun, tip = stand(id, i, -2 * GAP)
		gun.CFrame += Vector3.new(0, 26 + i * 12, -20)
		rails[i] = { gun = gun, from = tip.Position + Vector3.new(0, 26 + i * 12, -20) }
	end
	print("VFX READY Bolts: they fly 330 studs again and again")
	local turn = 0
	while run == mine do
		turn += 1
		if turn % 3 == 1 then
			for _, item in rails do
				Rails.fire(item.gun, item.from, item.from + Vector3.new(330, 0, 0))
				Bursts.flash(item.gun, CFrame.lookAlong(item.from, Vector3.xAxis))
			end
		end
		for _, item in guns do
			local to = item.from + Vector3.new(330, 0, 0)
			Tracers.show({ { from = item.from, to = to, gun = item.gun } })
			Bursts.flash(item.gun, CFrame.lookAlong(item.from, Vector3.xAxis))
		end
		task.wait(0.13)
	end
end

-- The wave of an EMP, again and again, in front of the sky.
local function emp(mine: number)
	box(Vector3.new(1200, 4, 900), STAGE * CFrame.new(0, -2, 0), Color3.fromRGB(150, 112, 82), Enum.Material.Sand)
	local camera = workspace.CurrentCamera
	camera.FieldOfView = 70
	local at = STAGE * CFrame.lookAt(Vector3.new(0, 60, 420), Vector3.new(0, 110, 0))
	table.insert(
		holding,
		RunService.PreRender:Connect(function()
			camera.CameraType = Enum.CameraType.Scriptable
			camera.CFrame = at
		end)
	)
	box(Vector3.new(30, 100, 30), STAGE * CFrame.new(0, 50, 0), Color3.fromRGB(96, 100, 108), Enum.Material.Metal)
	local middle = Bursts.facing((STAGE * CFrame.new(0, 50, 0)).Position, Vector3.yAxis)
	local floor = Bursts.facing(STAGE.Position, Vector3.yAxis)
	print("VFX READY Emp: one every 8 seconds, 8 times slower than in the game")
	-- Eight times slower than in the game, so that a still can catch it at any size.
	local slow = table.clone(Vfx.effects.Emp)
	slow.layers = {}
	for index, layer in Vfx.effects.Emp.layers do
		local copy = table.clone(layer)
		copy.at, copy.lasts = layer.at * 8, layer.lasts * 8
		-- Slower in every way, or its smoke would climb over the dome.
		copy.speed = layer.speed and layer.speed / 8
		copy.fall = layer.fall and layer.fall / 64
		slow.layers[index] = copy
	end
	while run == mine do
		Bursts.show(slow, middle, 1, { floor = floor })
		print("VFX EMP starts, full size in 4 seconds")
		task.wait(8)
	end
end

-- Two mechs of 330 studs, full of guns, that hit each other without a break, as a spectator sees them. Every gun fires as
-- often as in the game.
local VOLLEY = { "JunkMachineGun", "JunkCannon", "JunkScattergun", "JunkMachineGun", "JunkFlak", "WarlordCannon" }
local function volley(mine: number, count: number)
	box(Vector3.new(1200, 4, 900), STAGE * CFrame.new(0, -2, 0), Color3.fromRGB(150, 112, 82), Enum.Material.Sand)
	local camera = workspace.CurrentCamera
	camera.FieldOfView = 70
	local at = STAGE * CFrame.lookAt(Vector3.new(60, 170, 420), Vector3.new(0, 90, 0))
	table.insert(
		holding,
		RunService.PreRender:Connect(function()
			camera.CameraType = Enum.CameraType.Scriptable
			camera.CFrame = at
		end)
	)
	local shots = 0
	for _, side in { -1, 1 } do
		local wall = box(
			Vector3.new(60, 200, 200),
			STAGE * CFrame.new(side * 260, 100, 0),
			Color3.fromRGB(96, 100, 108),
			Enum.Material.Metal
		)
		for index = 1, count do
			local id = VOLLEY[(index - 1) % #VOLLEY + 1]
			local column, row = (index - 1) % 6, (index - 1) // 6
			local spot = STAGE * CFrame.new(side * 222, 24 + row * 26, -80 + column * 32)
			local gun = PartBlock.create(id, index, spot * CFrame.Angles(0, side * math.pi / 2, 0))
			gun.Anchored = true
			gun.Parent = folder
			local tip = muzzle(gun)
			local stats = Parts.list[id].gun
			task.spawn(function()
				task.wait(math.random() * stats.cooldown)
				while run == mine do
					local far = STAGE
						* Vector3.new(-side * 230, 60 + math.random(-45, 90), math.random(-90, 90)) :: Vector3
					local distance = (far - tip.Position).Magnitude
					local look, name, scale = Bursts.look(gun), ShotFx.hit(id, false)
					Bursts.flash(gun, CFrame.lookAlong(tip.Position, far - tip.Position))
					for pellet = 1, math.min(stats.pellets or 1, 6) do
						local to = far + Vector3.new(0, math.random(-12, 12), math.random(-12, 12)) * (pellet - 1) / 3
						Tracers.show({ { from = tip.Position, to = to, gun = gun } })
						task.delay(ShotFx.flight(id, distance), function()
							if run == mine then
								local face = Bursts.facing(to, STAGE:VectorToWorldSpace(Vector3.xAxis * side))
								Bursts.show(look.hits[name], face, scale, { on = wall })
							end
						end)
						shots += 1
					end
					task.wait(stats.cooldown)
				end
			end)
		end
	end
	print(`VFX READY Volley {count}: {count} guns on each side`)
	while run == mine do
		shots = 0
		task.wait(5)
		print(`VFX VOLLEY {shots / 5} shots a second`)
	end
end

-- What the effects cost: two walls with `each` guns that shoot at each other close to the camera without a break, for 12
-- seconds with no effects, with the new ones and with the ones that the game has today, three times over. The mechs in
-- the arena walk on meanwhile. All stays the same, because two playtests differ by more than the effects do.
type Way = { name: string, flash: (gun: BasePart, at: CFrame) -> (), fly: (shot: any) -> (), hit: (any) -> () }
local function load(mine: number, each: number)
	local mechs = workspace:WaitForChild("Mechs")
	local old = script.Parent:FindFirstChild("ClientOld")
	local OldBursts, OldTracers, OldVfx
	if old then
		OldBursts, OldTracers = (require :: any)(old.Bursts), (require :: any)(old.Tracers)
		OldVfx = (require :: any)(ReplicatedStorage.SharedOld.Vfx)
	else
		warn("VFX PROBLEM: this place has no old effects")
	end
	local ways: { Way } = {
		{ name = "none", flash = function() end, fly = function() end, hit = function() end },
		{
			name = "new",
			flash = Bursts.flash,
			fly = function(shot)
				Tracers.show({ shot })
			end,
			hit = function(shot)
				local look, name, scale = Bursts.look(shot.gun), ShotFx.hit(shot.gun.Name, false)
				Bursts.show(look.hits[name], Bursts.facing(shot.to, shot.normal), scale, { on = shot.on })
			end,
		},
		{
			name = "old",
			flash = function(gun, at)
				OldBursts.play("Muzzle", at, OldVfx.muzzle(Parts.list[gun.Name].gun))
			end,
			fly = function(shot)
				OldTracers.show({ shot })
			end,
			hit = function(shot)
				local name, scale = OldVfx.hit(Parts.list[shot.gun.Name].gun, false)
				OldBursts.on(name, shot.to, shot.normal, scale)
			end,
		},
	}
	box(Vector3.new(1200, 4, 900), STAGE * CFrame.new(0, -2, 0), Color3.fromRGB(150, 112, 82), Enum.Material.Sand)
	local camera = workspace.CurrentCamera
	camera.FieldOfView = 70
	-- Close enough that everything shows in full: the game shows the light version from 500 studs.
	local at = STAGE * CFrame.lookAt(Vector3.new(40, 120, 300), Vector3.new(0, 80, 0))
	local now, spent, seconds = ways[1], 0, {}
	local farthest, hits = 0, 0
	local function timed(run: (...any) -> (), ...: any)
		local start = os.clock()
		run(...)
		spent += os.clock() - start
	end
	table.insert(
		holding,
		RunService.PreRender:Connect(function(passed)
			camera.CameraType = Enum.CameraType.Scriptable
			camera.CFrame = at
			table.insert(seconds, passed)
		end)
	)
	-- What the engine itself says about a frame, also while the frame rate is at its limit.
	local Stats = game:GetService("Stats") :: any
	local costs = { "RenderCPUFrameTime", "RenderGPUFrameTime", "FrameTime", "SceneDrawcallCount" }
	local sums: { [string]: number } = {}
	table.insert(
		holding,
		RunService.Heartbeat:Connect(function()
			for _, name in costs do
				sums[name] = (sums[name] or 0) + Stats[name]
			end
			sums.count = (sums.count or 0) + 1
		end)
	)
	for _, side in { -1, 1 } do
		local wall = box(
			Vector3.new(60, 200, 200),
			STAGE * CFrame.new(side * 260, 100, 0),
			Color3.fromRGB(96, 100, 108),
			Enum.Material.Metal
		)
		for index = 1, each do
			local id = VOLLEY[(index - 1) % #VOLLEY + 1]
			local column, row = (index - 1) % 6, (index - 1) // 6
			local spot = STAGE * CFrame.new(side * 222, 24 + row * 26, -80 + column * 32)
			local gun = PartBlock.create(id, index, spot * CFrame.Angles(0, side * math.pi / 2, 0))
			gun.Anchored = true
			gun.Parent = folder
			local tip = muzzle(gun)
			local stats = Parts.list[id].gun
			farthest = math.max(farthest, (tip.Position - at.Position).Magnitude)
			task.spawn(function()
				task.wait(math.random() * stats.cooldown)
				while run == mine do
					local goal = STAGE
						* Vector3.new(-side * 230, 60 + math.random(-45, 90), math.random(-90, 90)) :: Vector3
					local way = goal - tip.Position
					timed(now.flash, gun, CFrame.lookAlong(tip.Position, way))
					for pellet = 1, math.min(stats.pellets or 1, 6) do
						local to = goal + Vector3.new(0, math.random(-12, 12), math.random(-12, 12)) * (pellet - 1) / 3
						local normal = STAGE:VectorToWorldSpace(Vector3.xAxis * side)
						local shot = { gun = gun, from = tip.Position, to = to, normal = normal, on = wall }
						timed(now.fly, shot)
						task.delay(ShotFx.flight(id, way.Magnitude), function()
							if run == mine then
								hits += 1
								timed(now.hit, shot)
							end
						end)
					end
					task.wait(stats.cooldown)
				end
			end)
		end
	end
	print(`VFX READY Load {each}: {each} guns on each side, the farthest {math.round(farthest)} studs away, 2 minutes`)
	for round = 1, 3 do
		for step = 1, #ways do
			-- A new order in each round, so that whatever gets slower over time doesn't count against one of them.
			now = ways[(step + round) % #ways + 1]
			task.wait(3)
			if run ~= mine then
				return
			end
			spent, hits = 0, 0
			table.clear(seconds)
			table.clear(sums)
			print(`VFX LOAD now {now.name}`)
			task.wait(12)
			table.sort(seconds)
			local total = 0
			for _, one in seconds do
				total += one
			end
			local parts = {}
			for _, name in costs do
				table.insert(parts, string.format("%s %.5f", name, (sums[name] or 0) / math.max(sums.count or 1, 1)))
			end
			print(
				string.format(
					"VFX LOAD round %d, %s effects: %.2f ms a picture (%.1f FPS), slowest 1%% %.1f ms, %.2f ms of it to start effects, %.0f hits a second, %s",
					round,
					now.name,
					total * 1000 / #seconds,
					#seconds / total,
					seconds[math.ceil(#seconds * 0.99)] * 1000,
					spent * 1000 / #seconds,
					hits / 12,
					table.concat(parts, ", ")
				)
			)
		end
	end
	now = ways[1]
	print("VFX LOAD done")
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
	local wanted: any = workspace:GetAttribute("VfxShow")
	if typeof(wanted) ~= "string" or wanted == "" then
		return
	end
	-- The next one starts when the particles of the last one no longer count.
	task.wait(math.max(0, freeAt - os.clock()))
	if run ~= mine then
		return
	end
	setSky()
	Bursts.pretendPhone = wanted:sub(-6) == " phone"
	wanted = if Bursts.pretendPhone then wanted:sub(1, -7) else wanted
	local far = wanted:sub(-4) == " far"
	local name = if far then wanted:sub(1, -5) else wanted
	if name == "Colors" then
		colors()
	elseif name == "Bolts" then
		bolts(mine)
	elseif name == "Emp" then
		emp(mine)
	elseif name:sub(1, 6) == "Volley" then
		volley(mine, tonumber(name:sub(8)) or 24)
	elseif name:sub(1, 4) == "Load" then
		load(mine, tonumber(name:sub(6)) or 4)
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
