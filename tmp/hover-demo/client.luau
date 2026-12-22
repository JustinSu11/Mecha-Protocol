-- Demo only, never part of the game. Plays each scene once with a fixed camera and prints what it measured.
-- A magenta screen marks the start of a scene and a cyan one its end, so the recording can be cut without looking.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Client = script.Parent:WaitForChild("Client")
local LegSkin = require(Shared:WaitForChild("LegSkin"))
local MechDrive = require(Shared:WaitForChild("MechDrive"))
local Parts = require(Shared:WaitForChild("Parts"))
local Stage = require(ReplicatedStorage:WaitForChild("DemoStage"))
local Bursts = require(Client:WaitForChild("Bursts"))
local PilotReach = require(Client:WaitForChild("PilotReach"))

local player = Players.LocalPlayer
for _, name in { "Walk", "Hits", "AbilityEffects", "PartAuras", "PilotReach", "Turrets", "HoverDust" } do
	task.spawn(require(Client:WaitForChild(name)).start)
end
pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType.All, false)

local spawner = ReplicatedStorage:WaitForChild("DemoSpawn", 200)
local hitter, clearer = ReplicatedStorage:WaitForChild("DemoHit"), ReplicatedStorage:WaitForChild("DemoClear")

local gui = Instance.new("ScreenGui")
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = 1000
local card = Instance.new("Frame")
card.Size = UDim2.fromScale(1, 1)
card.BorderSizePixel = 0
card.Parent = gui
gui.Parent = player:WaitForChild("PlayerGui")
local BLACK, START, STOP = Color3.new(0, 0, 0), Color3.new(1, 0, 1), Color3.new(0, 1, 1)
card.BackgroundColor3 = BLACK

type Order = {
	go: Vector3?,
	face: Vector3?,
	jump: boolean?,
	sink: boolean?,
}
local orders: { [Model]: Order } = {}
RunService.PreSimulation:Connect(function(seconds)
	for mech, order in orders do
		if mech.Parent then
			local go = order.go or Vector3.zero
			MechDrive.step(mech, go, seconds, false, order.face, false, order.jump, order.sink)
		end
	end
end)
ReplicatedStorage:WaitForChild("Tips").OnClientEvent:Connect(function(way, share, light)
	local mech = workspace.Mechs:FindFirstChild(tostring(player.UserId))
	if mech then
		MechDrive.tip(mech, way, share, light)
	end
end)

local AHEAD = Vector3.new(0, 0, -1)
-- Puts a mech on the ground at `x` and `z` of the stage. It looks toward negative Z, or `turned` degrees left of that.
local function put(kind: string, name: string, x: number, z: number, isOld: boolean?, turned: number?): Model
	local height = -math.huge
	for dx = -24, 24, 12 do
		for dz = -24, 24, 12 do
			height = math.max(height, Stage.height(x + dx, z + dz))
		end
	end
	local at = CFrame.new(Stage.ORIGIN + Vector3.new(x, height + 1, z)) * CFrame.Angles(0, math.rad(turned or 0), 0)
	local mech = spawner:InvokeServer(kind, name, at, isOld == true)
	mech:WaitForChild("Root", 10)
	orders[mech] = { face = at.LookVector }
	return mech
end

local view: ((number) -> (Vector3, Vector3))? = nil
local began = 0
RunService:BindToRenderStep("DemoView", Enum.RenderPriority.Camera.Value + 5, function()
	local camera = workspace.CurrentCamera
	if _G.RealCamera then
		return
	end
	camera.CameraType = Enum.CameraType.Scriptable
	if view then
		local from, to = view(os.clock() - began)
		camera.CFrame = CFrame.lookAt(from, to)
	end
end)

local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Include
groundParams.FilterDescendantsInstances = { workspace.Terrain }
-- How far the lowest point of each foot is over the ground, in studs. A foot that rolls over its toes still stands.
local function solesOf(mech: Model): { number }
	local found = {}
	for _, block in mech:GetChildren() do
		local shape = LegSkin.SHAPES[Parts.jobs[block.Name]]
		local foot = block:FindFirstChild("Foot")
		if shape and foot then
			local least = math.huge
			for _, z in { -0.5, 0, 0.5 } do
				local at = foot.CFrame * Vector3.new(shape.tip.x, shape.tip.y, shape.tip.z + z * block.Size.Z)
				local hit = workspace:Raycast(at + Vector3.yAxis * 40, Vector3.yAxis * -90, groundParams)
				if hit then
					least = math.min(least, at.Y - hit.Position.Y)
				end
			end
			if least < math.huge then
				table.insert(found, math.round(least * 10) / 10)
			end
		end
	end
	return found
end

-- Runs one scene. `set` puts things in place and returns what happens each frame, which gets the seconds since the
-- start. Whatever it returns is printed at the end.
local function scene(name: string, lasts: number, fov: number, set: () -> ((number) -> (), (() -> string)?))
	card.BackgroundColor3 = BLACK
	card.Visible = true
	view = nil
	table.clear(orders)
	clearer:FireServer()
	task.wait(0.4)
	local ok, each, report = pcall(set)
	if not ok then
		print("DEMO", name, "FAILED", each)
		return
	end
	workspace.CurrentCamera.FieldOfView = fov
	began = os.clock()
	task.wait(2.2)
	print("DEMO START", name)
	card.BackgroundColor3 = START
	task.wait(0.25)
	card.Visible = false
	began = os.clock()
	local frames = 0
	while os.clock() - began < lasts do
		frames += 1
		local fine, problem = pcall(each, os.clock() - began)
		if not fine then
			print("DEMO", name, "ERROR", problem)
			break
		end
		RunService.PreRender:Wait()
	end
	card.BackgroundColor3 = STOP
	card.Visible = true
	print("DEMO END", name, math.round(frames / lasts), "fps", if report then report() else "")
	task.wait(0.25)
end

local function up(mech: Model): number
	return math.deg(math.acos(math.clamp(mech.PrimaryPart.CFrame.UpVector.Y, -1, 1)))
end
local O = Stage.ORIGIN
local ME = tostring(player.UserId)

-- How far the lowest foot is over the ground in each frame. While a mech walks, one foot should always stand on it.
local function sample(mech: Model, soles: { number })
	local all = solesOf(mech)
	if #all > 0 then
		table.insert(soles, math.min(table.unpack(all)))
	end
end
local function report(soles: { number }): string
	table.sort(soles)
	local over = 0
	for _, sole in soles do
		over += if sole > 1.5 then 1 else 0
	end
	return `lowest foot over ground: least {soles[1]}, middle {soles[#soles // 2 + 1]}, most {soles[#soles]}, over 1.5 in {math.round(
		over / math.max(#soles, 1) * 1000
	) / 10}% of {#soles} frames`
end
-- How far each block of a mech is over the ground, lowest first. `kind` picks one kind of part.
local function gaps(mech: Model, kind: string?): { number }
	local found = {}
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and block:IsA("BasePart") and (not kind or part.kind == kind) then
			local frame, half = block.CFrame, block.Size / 2
			local right = math.abs(frame.RightVector.Y)
			local down = if part.kind == "Movement" and Parts.jobs[block.Name] == "Wheel"
				then right * half.X + math.sqrt(1 - right * right) * half.Y
				else right * half.X + math.abs(frame.UpVector.Y) * half.Y + math.abs(frame.LookVector.Y) * half.Z
			local hit = workspace:Raycast(frame.Position + Vector3.yAxis * 40, Vector3.yAxis * -200, groundParams)
			if hit then
				table.insert(found, math.round((frame.Position.Y - down - hit.Position.Y) * 10) / 10)
			end
		end
	end
	table.sort(found)
	return found
end

-- How far the model of each wheel or track is over the ground: its lowest rim, at five spots along it.
local function rims(mech: Model): { number }
	local found = {}
	for _, block in mech:GetChildren() do
		local job = Parts.jobs[block.Name]
		if job == "Wheel" or job == "Track" then
			local axle = block:FindFirstChild("Axle") or block
			local least = math.huge
			for step = -2, 2 do
				local z = step / 2 * (if job == "Track" then 0.45 else 0.3)
				for x = -0.5, 0.5, 0.5 do
					local y = if job == "Track" then -0.5 else -math.sqrt(0.25 - z * z)
					local at = axle.CFrame * (Vector3.new(x, y, z) * block.Size)
					local hit = workspace:Raycast(at + Vector3.yAxis * 10, Vector3.yAxis * -90, groundParams)
					if hit then
						least = math.min(least, at.Y - hit.Position.Y)
					end
				end
			end
			table.insert(found, math.round(least * 100) / 100)
		end
	end
	return found
end
-- The same for its meshes while it stands: how far their lowest edge is over the ground.
local function meshes(mech: Model): { string }
	local found = {}
	for _, block in mech:GetChildren() do
		local job = Parts.jobs[block.Name]
		if job == "Wheel" or job == "Track" then
			local low, what = math.huge, "none"
			for _, item in block:GetDescendants() do
				if item:IsA("MeshPart") and item.Transparency < 1 then
					local f, s = item.CFrame, item.Size / 2
					local down = math.abs(f.RightVector.Y) * s.X
						+ math.abs(f.UpVector.Y) * s.Y
						+ math.abs(f.LookVector.Y) * s.Z
					if f.Y - down < low then
						low, what = f.Y - down, item.Name
					end
				end
			end
			local hit = workspace:Raycast(block.Position, Vector3.yAxis * -60, groundParams)
			table.insert(found, `{what} {math.round((low - (if hit then hit.Position.Y else 0)) * 100) / 100}`)
		end
	end
	return found
end
local function stand(kind: string, close: Vector3)
	return function()
		local mech = put(kind, "Stander", 0, 400)
		view = function()
			local at = mech.PrimaryPart.Position
			local low = Vector3.new(at.X, O.Y + 14, at.Z)
			return low + close, low
		end
		return function() end, function()
			local root = mech.PrimaryPart
			return `rims {table.concat(rims(mech), " ")} | meshes {table.concat(meshes(mech), ", ")} | feet {table.concat(
				solesOf(mech),
				" "
			)} | root over ground {root.Position.Y - O.Y - mech:GetAttribute("Height")}`
		end
	end
end
local function drive(kind: string, x: number, z: number, side: number)
	return function()
		local mech = put(kind, "Driver", x, z)
		local mid, all, fastest, slow, last = mech.PrimaryPart.Position, {}, 0, 0, 0
		local steepest = 0
		view = function()
			mid = mid:Lerp(mech.PrimaryPart.Position, 0.15)
			return mid + Vector3.new(side, 6, -side * 0.4), mid - Vector3.yAxis * 8
		end
		return function(clock)
			orders[mech].go = if clock > 0.6 then AHEAD else nil
			local speed = (mech.PrimaryPart.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude
			fastest = math.max(fastest, speed)
			steepest = math.max(steepest, up(mech))
			if clock > 2 then
				if speed < 0.5 * last then
					slow += 1
				end
				table.move(rims(mech), 1, 8, #all + 1, all)
			end
			last = speed
		end, function()
			table.sort(all)
			local function at(share: number): number
				return all[math.clamp(math.ceil(share * #all), 1, math.max(#all, 1))]
			end
			if #all == 0 then
				return `fastest {math.round(fastest)}, sudden stops {slow}`
			end
			return `rims over ground: least {at(0)}, 5% {at(0.05)}, middle {at(0.5)}, 95% {at(0.95)}, most {at(1)} of {#all}; fastest {math.round(
				fastest
			)}, sudden stops {slow}, leaned {math.round(steepest)}`
		end
	end
end

-- How far a foot on the ground moves in one frame while the speed wavers around 25 studs a second (PR 953).
local function waver(kind: string, isTapping: boolean)
	return function()
		local mech = put(kind, "Waverer", 0, 560)
		local mid, frames, worst, over, steps = mech.PrimaryPart.Position, 0, 0, 0, 0
		view = function()
			mid = mid:Lerp(mech.PrimaryPart.Position, 0.15)
			return mid + Vector3.new(120, 20, -50), mid - Vector3.yAxis * 12
		end
		local last: { [Instance]: Vector3 } = {}
		local slowest, quickest = math.huge, 0
		local isOn, ticks = true, 0
		RunService.PreSimulation:Connect(function()
			if not isOn or not mech.Parent then
				return
			end
			ticks += 1
			local top = mech:GetAttribute("Speed")
			local speed = if ticks < 120
				then 50
				elseif isTapping then (if ticks % 48 < 24 then 50 else 0)
				elseif ticks % 2 == 0 then 24
				else 26
			orders[mech].go = if ticks < 30 then nil else AHEAD * math.min(speed / top, 1)
			if ticks > 150 then
				frames += 1
				local now = (mech.PrimaryPart.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude
				slowest, quickest = math.min(slowest, now), math.max(quickest, now)
			end
			for _, block in mech:GetChildren() do
				local shape, foot = LegSkin.SHAPES[Parts.jobs[block.Name]], block:FindFirstChild("Foot")
				if not shape or not foot then
					continue
				end
				local at = foot.CFrame * Vector3.new(shape.tip.x, shape.tip.y, shape.tip.z)
				local hit = workspace:Raycast(at + Vector3.yAxis * 10, Vector3.yAxis * -60, groundParams)
				local stands = hit ~= nil and at.Y - hit.Position.Y < 0.3
				local before = last[block]
				if stands and before and ticks > 150 then
					local moved = ((at - before) * Vector3.new(1, 0, 1)).Magnitude
					worst = math.max(worst, moved)
					over += if moved > 1 then 1 else 0
				elseif before and not stands and ticks > 150 then
					steps += 1
				end
				last[block] = if stands then at else nil
			end
		end)
		return function() end, function()
			isOn = false
			return `speed {math.round(slowest)} to {math.round(quickest)}; worst move of a standing foot in one frame {math.round(
				worst * 100
			) / 100} studs, over 1 stud {over} times, {steps} steps in {frames} frames`
		end
	end
end
-- Circles on the hills, so it goes up, down and along the slope.
local function circle(kind: string, isReal: boolean?)
	return function()
		local each, report = drive(kind, 62, -160, 120)()
		local mech = next(orders)
		local root = mech.PrimaryPart
		-- All guns aim at one far spot, as when a pilot holds the crosshair on it.
		local spot = O + Vector3.new(400, 90, -900)
		mech:SetAttribute("AimAt", spot)
		local Barrel = require(Shared:WaitForChild("Barrel"))
		local off, count, sum, turns, jolt = 0, 0, 0, 0, 0
		local lastTurn, lastY, lastRise = workspace.CurrentCamera.CFrame.Rotation, nil, nil
		if isReal then
			_G.RealCamera = true
			workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
			local MechCamera = require(Client:WaitForChild("MechCamera"))
			MechCamera.follow(mech, root)
		end
		return function(clock)
			each(clock)
			local angle = math.max(clock - 1, 0) * 0.7
			local way = Vector3.new(-math.sin(angle), 0, -math.cos(angle))
			for _, order in orders do
				order.go, order.face = way, way
			end
			local camera = workspace.CurrentCamera.CFrame
			if clock > 2 then
				for _, block in mech:GetChildren() do
					local part, joint = Parts.list[block.Name], block:FindFirstChild("SkinJoint")
					-- A gun whose own mech is in the way rests, so it doesn't count.
					if part and part.gun and joint and joint.Part0 and Barrel.muzzle(mech, block, spot) then
						local aim = joint.Part0.CFrame * joint.C0
						local angle =
							math.deg(math.acos(math.clamp(aim.LookVector:Dot((spot - aim.Position).Unit), -1, 1)))
						off, sum, count = math.max(off, angle), sum + angle, count + 1
					end
				end
				turns = math.max(turns, math.deg(select(2, (camera.Rotation:ToObjectSpace(lastTurn)):ToAxisAngle())))
				local rise = if lastY then camera.Y - lastY else nil
				if rise and lastRise then
					jolt = math.max(jolt, math.abs(rise - lastRise))
				end
				lastRise = rise
			end
			lastTurn, lastY = camera.Rotation, camera.Y
		end, function()
			_G.RealCamera = nil
			local how = report()
			local eye = if isReal
				then `, camera turned at most {math.round(turns * 100) / 100} degrees in a frame, its climb changed at most {math.round(
					jolt * 100
				) / 100} studs in a frame`
				else ""
			return `{how}; guns off the target: middle {math.round(sum / math.max(count, 1) * 10) / 10}, most {math.round(
				off * 10
			) / 10} degrees, {count} readings{eye}`
		end
	end
end
local waiting = workspace:GetAttribute("DemoGo")
print("DEMO waiting for the ground")
task.wait(4)
while not workspace:GetAttribute("DemoGo") do
	task.wait(0.2)
end
-- How far the pistons are out of line: the largest gap between a strut's sleeve and piston, and the lowest rim.
local function struts(mech: Model): (number, number)
	local worst, count = 0, 0
	for _, block in mech:GetChildren() do
		for index = 1, 2 do
			local sleeve, piston = block:FindFirstChild(`Sleeve{index}`), block:FindFirstChild(`Piston{index}`)
			if sleeve and piston then
				count += 1
				local apart = (sleeve.Position - piston.Position).Magnitude
				worst = math.max(worst, apart - sleeve.Size.X * 2)
			end
		end
	end
	return worst, count
end
local function bare(isBare: boolean, set)
	return function()
		workspace:SetAttribute("NoStruts", isBare)
		local each, report = set()
		local mech, worst, count = next(orders), 0, 0
		return function(clock)
			each(clock)
			local gap, found = struts(mech)
			worst, count = math.max(worst, gap), math.max(count, found)
		end, function()
			return `{if report then report() else ""}; struts {count}, widest gap in one {math.round(worst * 100) / 100}`
		end
	end
end
-- One mech standing on the bumpy hill while the camera goes around it.
local function style(kind: string)
	return function()
		local mech = put(kind, "Stander", -62, -160)
		view = function(clock)
			local at = mech.PrimaryPart.Position - Vector3.yAxis * 12
			local angle = clock / 5 * 2 * math.pi
			return at + Vector3.new(math.sin(angle) * 95, 14, math.cos(angle) * 95), at
		end
		return function() end, function()
			return `rims {table.concat(rims(mech), " ")}`
		end
	end
end
local function dust(share: number, set)
	return function()
		workspace:SetAttribute("DemoDust", share)
		return set()
	end
end
-- Puffs in the air now, by what the emitters were asked for, isn't known to a script. So this reads their color.
local function dustColor(mech: Model): string
	local spot = mech.PrimaryPart:FindFirstChild("HoverDust")
	local puffs = spot and spot:FindFirstChild("Puffs")
	return if puffs
		then `dust color {puffs.Color.Keypoints[1].Value:ToHex()}, started at {spot.WorldPosition}`
		else "no dust"
end
local function hovers()
	local mech = put("hover", "Hoverer", 0, 400)
	view = function(clock)
		local at = Vector3.new(mech.PrimaryPart.Position.X, O.Y + 22, mech.PrimaryPart.Position.Z)
		local angle = clock / 6 * math.pi / 2 + 0.4
		return at + Vector3.new(math.sin(angle) * 130, 18, math.cos(angle) * 130), at
	end
	return function() end, function()
		return dustColor(mech)
	end
end
-- Up as far as its pads carry it, and down again.
local function rises()
	local mech = put("hover", "Riser", 0, 400)
	local highest = 0
	view = function()
		local at = Vector3.new(mech.PrimaryPart.Position.X, O.Y + 34, mech.PrimaryPart.Position.Z)
		return at + Vector3.new(150, 0, 60), at
	end
	return function(clock)
		orders[mech].jump, orders[mech].sink = clock > 1 and clock < 3.6, clock > 4.6
		highest = math.max(highest, mech.PrimaryPart.Position.Y - O.Y - mech:GetAttribute("Height"))
	end, function()
		return `highest {math.round(highest)} studs; {dustColor(mech)}`
	end
end
-- With a walker next to it, whose steps kick up the dust that it is compared with.
local function besideWalker()
	local mech, other = put("hover", "Hoverer", 45, 560), put("walker", "Walker", -45, 560)
	local mid = mech.PrimaryPart.Position
	view = function()
		mid = mid:Lerp((mech.PrimaryPart.Position + other.PrimaryPart.Position) / 2, 0.15)
		return Vector3.new(mid.X + 70, O.Y + 60, mid.Z + 190), Vector3.new(mid.X, O.Y + 30, mid.Z)
	end
	return function(clock)
		local go = if clock > 0.5 then AHEAD else nil
		orders[other].go = go
		orders[mech].go = go and go * other:GetAttribute("Speed") / mech:GetAttribute("Speed")
	end, function()
		return dustColor(mech)
	end
end
local function many()
	local all = {}
	for index = 0, 31 do
		table.insert(all, put("hover", `Many{index}`, (index % 8 - 3.5) * 75, 180 + index // 8 * 110))
	end
	view = function()
		return O + Vector3.new(0, 150, 640), O + Vector3.new(0, 10, 300)
	end
	local last, times = os.clock(), {}
	_G.DemoDust = 0
	return function(clock)
		local now = os.clock()
		table.insert(times, (now - last) * 1000)
		last = now
		local angle = clock * 1.2
		for index, mech in all do
			orders[mech].go = Vector3.new(math.sin(angle + index), 0, math.cos(angle + index))
		end
	end, function()
		local spent = _G.DemoDust or 0
		table.sort(times)
		local with = 0
		for _, mech in all do
			with += if mech.PrimaryPart:FindFirstChild("HoverDust") then 1 else 0
		end
		return `frames middle {math.round(times[#times // 2] * 10) / 10} ms, 95% {math.round(
			times[math.floor(#times * 0.95)] * 10
		) / 10} ms; dust code {math.round(spent / #times * 1e5) / 100} ms a frame; {with} mechs with dust`
	end
end
scene("stands", 6, 50, dust(1, hovers))
scene("drives before", 6, 50, dust(0, drive("hover", 0, 560, 150)))
scene("drives after", 6, 50, dust(1, drive("hover", 0, 560, 150)))
scene("drives less", 6, 50, dust(0.6, drive("hover", 0, 560, 150)))
scene("drives more", 6, 50, dust(1.5, drive("hover", 0, 560, 150)))
scene("hills", 6, 50, dust(1, circle("hover")))
scene("game camera", 6, 70, dust(1, circle("hover", true)))
scene("rises and sinks", 7, 50, dust(1, rises))
scene("beside a walker", 6, 50, dust(1, besideWalker))
scene("32 without dust", 6, 60, dust(0, many))
scene("32 with dust", 6, 60, dust(1, many))
print("DEMO DONE")
