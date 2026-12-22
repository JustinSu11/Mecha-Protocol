-- Demo only, never part of the game. Builds the stage and puts mechs and pilots on it when the client asks.
local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Server = game:GetService("ServerScriptService").Server
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local BotBuilds = require(Server.BotBuilds)
local MechAssembly = require(Server.MechAssembly)
local MechHealth = require(Server.MechHealth)
local Stage = require(ReplicatedStorage.DemoStage)

local mechs = Instance.new("Folder")
mechs.Name = "Mechs"
mechs.Parent = workspace
local pilots = Instance.new("Folder")
pilots.Name = "Pilots"
pilots.Parent = workspace

-- The newest approved models, made from the meshes that are already uploaded.
local models = ReplicatedStorage:FindFirstChild("PartModels") or Instance.new("Folder")
models.Name = "PartModels"
models.Parent = ReplicatedStorage
local function modelOf(spec)
	local model = Instance.new("Model")
	model.Name = spec.name
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.one
	root.Transparency = 1
	root.Anchored = true
	root.CFrame = CFrame.identity
	root.Parent = model
	model.PrimaryPart = root
	for _, mesh in spec.meshes do
		local part = AssetService:CreateMeshPartAsync(Content.fromAssetId(mesh.asset))
		local channel = string.match(mesh.c, "^%a+") :: string
		part.Name = `Body_{mesh.c}`
		part.Size = part.MeshSize
		part.CFrame = CFrame.new(mesh.p[1], mesh.p[2], mesh.p[3])
		part.Color = Color3.fromHex(mesh.color)
		part.Material = if mesh.m == "Neon" then Enum.Material.Neon else Enum.Material.Metal
		part.Anchored = true
		local folder = model:FindFirstChild(channel) or Instance.new("Folder")
		folder.Name = channel
		folder.Parent = model
		part.Parent = folder
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = root, part
		weld.Parent = part
	end
	return model
end
local waiting = 0
for _, job in ServerStorage.DemoJobs:GetChildren() do
	waiting += 1
	task.spawn(function()
		local ok, made = pcall(function()
			return modelOf(HttpService:JSONDecode(job.Value).part)
		end)
		if ok then
			local old = models:FindFirstChild(job.Name)
			if old then
				old:Destroy()
			end
			made.Parent = models
		else
			warn("DEMO model failed", job.Name, made)
		end
		waiting -= 1
	end)
end

-- The ground, in smooth terrain like the arena's.
local STEP, CHUNK = 4, 64
local LOW, HIGH = Stage.LOW, Stage.HIGH
for x = LOW.X, HIGH.X - 1, CHUNK do
	for z = LOW.Z, HIGH.Z - 1, CHUNK do
		local from = Stage.ORIGIN + Vector3.new(x, LOW.Y, z)
		local size = Vector3.new(CHUNK, HIGH.Y - LOW.Y, CHUNK)
		local nx, ny, nz = size.X / STEP, size.Y / STEP, size.Z / STEP
		local materials, amounts = table.create(nx), table.create(nx)
		for i = 1, nx do
			materials[i], amounts[i] = table.create(ny), table.create(ny)
			for j = 1, ny do
				materials[i][j], amounts[i][j] = table.create(nz), table.create(nz)
			end
			for k = 1, nz do
				local px, pz = x + (i - 0.5) * STEP, z + (k - 0.5) * STEP
				local top = Stage.height(px, pz)
				local steep = math.abs(Stage.height(px + 2, pz) - top) + math.abs(Stage.height(px, pz + 2) - top)
				local material = if steep > 0.9 then Enum.Material.Rock else Enum.Material.Ground
				for j = 1, ny do
					local amount = math.clamp((top - (LOW.Y + (j - 1) * STEP)) / STEP, 0, 1)
					amounts[i][j][k] = amount
					materials[i][j][k] = if amount > 0 then material else Enum.Material.Air
				end
			end
		end
		workspace.Terrain:WriteVoxels(Region3.new(from, from + size), STEP, materials, amounts)
	end
	task.wait()
end

-- Two of the same small heap for pilots, one step higher under the left foot, and a control to press.
local function block(name: string, size: Vector3, at: CFrame, color: Color3)
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.CFrame = at
	part.Color = color
	part.Material = Enum.Material.CorrodedMetal
	part.Parent = workspace
	return part
end
for side = -1, 1, 2 do
	local at = CFrame.new(Stage.PILOTS + Vector3.new(side * Stage.PILOT_GAP, 0, 0))
	local rust, steel = Color3.fromRGB(110, 80, 62), Color3.fromRGB(70, 72, 76)
	block("Heap", Vector3.new(7, 1, 6), at * CFrame.new(0, 0.5, 0), steel)
	block("Heap", Vector3.new(1.6, 0.8, 2.4), at * CFrame.new(-0.9, 1.4, 0) * CFrame.Angles(0, 0.2, 0), rust)
	block("Heap", Vector3.new(1.7, 0.6, 2.2), at * CFrame.new(0.9, 1.05, 0) * CFrame.Angles(math.rad(14), 0, 0), rust)
	block("Post", Vector3.new(0.7, 4.6, 0.7), at * CFrame.new(3, 3.3, -1.3), steel)
	local button =
		block("Control", Vector3.new(0.3, 0.5, 0.5), at * CFrame.new(2.5, 5, -1.3), Color3.fromRGB(255, 150, 40))
	button.Material = Enum.Material.Neon
	button:SetAttribute("Side", side)
end

local function pilotAt(side: number)
	local look = ServerStorage.DemoPilots:GetChildren()[1]:Clone()
	local root, humanoid = look.HumanoidRootPart, look:FindFirstChildOfClass("Humanoid")
	if not humanoid:FindFirstChildOfClass("Animator") then
		Instance.new("Animator").Parent = humanoid
	end
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	root.Anchored = true
	-- The camera looks from the front, so what has a higher X is on the left.
	look.Name = if side > 0 then "Now" else "Kinematics"
	-- The game's code only looks after pilots in the Pilots folder, so the other one stays as it is today.
	look.Parent = if side > 0 then workspace else pilots
	local floor = Stage.PILOTS + Vector3.new(side * Stage.PILOT_GAP, 1.8, 0)
	look:PivotTo(CFrame.new(floor + Vector3.yAxis * (humanoid.HipHeight + root.Size.Y / 2)) * CFrame.Angles(0, 0, 0))
end
pilotAt(-1)
pilotAt(1)

local function graded(build, grade: string)
	local new = {}
	for index, placed in build do
		local copy = table.clone(placed)
		local better = string.gsub(placed.id, "^Junk", grade)
		copy.id = if ServerStorage.DemoJobs:FindFirstChild(better) then better else placed.id
		if placed.id == "JunkCannon" then
			copy.id = "SiegeRailgun"
		end
		new[index] = copy
	end
	return new
end
-- Piles Scrap Cubes on a build until it weighs more than it can carry.
local function loaded(build, count: number)
	local new = table.clone(build)
	local each, owner = MechLayout.cells(new)
	local queue = {}
	for index, placed in new do
		if MechLayout.holds(placed.id) then
			table.move(each[index], 1, #each[index], #queue + 1, queue)
		end
	end
	local at, added = 1, 0
	while queue[at] and added < count do
		local c = queue[at]
		for face = 1, 6 do
			local out = MechLayout.faceOut(face)
			local cell = { x = c.x + out.x, y = c.y + out.y, z = c.z + out.z }
			local key = MechLayout.cellKey(cell)
			local fits = cell.y >= 1 and cell.y <= 5 and math.abs(cell.x) <= 3 and math.abs(cell.z) <= 4
			if added < count and fits and not owner[key] then
				table.insert(new, { id = "JunkCube", cell = cell, face = face })
				owner[key] = #new
				table.insert(queue, cell)
				added += 1
			end
		end
		at += 1
	end
	return (MechLayout.tidy(new))
end
-- Four legs, one pair in front and one behind, with two railguns on top.
local quad = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
	{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
	{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
	{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
	{ id = "SiegeQuadLeg", parent = 2, cell = { x = 1, y = -1, z = -3 }, face = 4 },
	{ id = "SiegeQuadLeg", parent = 2, cell = { x = -2, y = -1, z = -4 }, face = 3 },
	{ id = "SiegeQuadLeg", parent = 3, cell = { x = 1, y = -1, z = 3 }, face = 4 },
	{ id = "SiegeQuadLeg", parent = 3, cell = { x = -2, y = -1, z = 2 }, face = 3 },
	{ id = "SiegeRailgun", parent = 4, cell = { x = 0, y = 3, z = 0 }, face = 1 },
	{ id = "SiegeRailgun", parent = 4, cell = { x = -1, y = 3, z = 0 }, face = 1 },
}
assert(#MechLayout.problems(quad) == 0, table.concat(MechLayout.problems(quad), ", "))
local BUILDS = {
	walker = graded(BotBuilds.list[2], "Siege"),
	quad = quad,
	spider = graded(BotBuilds.list[5], "Siege"),
	car = BotBuilds.list[3],
	tank = BotBuilds.list[4],
	hover = BotBuilds.list[6],
}
-- Every wheel and track style: four wheels on a car, two tracks on a tank. A style without a model shows its block.
local Parts = require(ReplicatedStorage.Shared.Parts)
local styles = { Wheel = {}, Track = {} }
for id, job in Parts.jobs do
	if styles[job] and models:FindFirstChild(id) then
		table.insert(styles[job], id)
	end
end
for job, ids in styles do
	table.sort(ids)
	print("DEMO styles", job, table.concat(ids, " "))
	local each = if job == "Wheel" then 4 else 2
	for show = 1, 6 do
		local build, used = {}, 0
		for index, placed in if job == "Wheel" then BotBuilds.list[3] else BotBuilds.list[4] do
			local copy = table.clone(placed)
			if Parts.jobs[placed.id] == job then
				copy.id = ids[((show - 1) * each + used) % #ids + 1]
				used += 1
			end
			build[index] = copy
		end
		BUILDS[job .. show] = build
	end
end
-- The car's own guns have no model in this place, and a gun without one can't turn.
for name, build in BUILDS do
	BUILDS[name] = BotBuilds.painted(build, BotBuilds.COATS[if name == "heavyHover" then 2 else 1])
end

local spawner = Instance.new("RemoteFunction")
spawner.Name = "DemoSpawn"
spawner.OnServerInvoke = function(player: Player, kind: string, name: string, at: CFrame, isOld: boolean)
	local build = BUILDS[kind]
	local mech = MechAssembly.create(build, at)
	mech.Name = name
	mech:SetAttribute("Armed", true)
	mech:SetAttribute("FlatFeet", isOld or nil)
	MechHealth.add(mech, build, function() end)
	for _, item in mech:GetDescendants() do
		if item:IsA("BasePart") and item.CollisionGroup == "Default" and item.Parent == mech then
			item.CollisionGroup = "Mechs"
		end
	end
	mech.Parent = mechs
	mech.PrimaryPart:SetNetworkOwner(player)
	return mech
end
local hitter = Instance.new("RemoteEvent")
hitter.Name = "DemoHit"
-- `share` of each part's health at once, as a volley that covers the whole mech would take. Over 1 breaks its railgun off
-- and then its CPU, which leaves too little of the mech, so it blows apart.
hitter.OnServerEvent:Connect(function(_, mech: Model, attacker: Model, share: number)
	local Parts = require(ReplicatedStorage.Shared.Parts)
	if share > 1 then
		MechHealth.hitPart(mech, 9, 1e4, attacker, "Shot")
		MechHealth.hitPart(mech, 1, 1e4, attacker, "Shot")
		return
	end
	for _, block in mech:GetChildren() do
		local index = block:GetAttribute("Index")
		local part = Parts.list[block.Name]
		if part and typeof(index) == "number" then
			MechHealth.hitPart(mech, index, part.health * share, attacker, "Shot")
		end
	end
end)
local shooter = Instance.new("RemoteEvent")
shooter.Name = "DemoShoot"
local nextPart = 0
shooter.OnServerEvent:Connect(function(_, mech: Model, attacker: Model, id: string)
	local gun = require(ReplicatedStorage.Shared.Parts).list[id].gun
	local shove = require(ReplicatedStorage.Shared.Shove).of(id)
	-- One part after another, so nothing breaks off early.
	for _ = 1, 20 do
		-- Never its CPU, and a tenth of the damage, so it lasts for the whole scene. The push doesn't go by damage.
		nextPart = nextPart % 13 + 1
		if MechHealth.hitPart(mech, nextPart + 1, gun.damage / 10, attacker, "Shot", shove) > 0 then
			return
		end
	end
end)
local clearer = Instance.new("RemoteEvent")
clearer.Name = "DemoClear"
clearer.OnServerEvent:Connect(function()
	mechs:ClearAllChildren()
end)
game:GetService("Players").PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(function(character)
		character:WaitForChild("HumanoidRootPart").Anchored = true
		character:PivotTo(CFrame.new(Stage.ORIGIN + Vector3.new(0, 60, HIGH.Z - 40)))
	end)
end)
local began = os.clock()
while waiting > 0 and os.clock() - began < 90 do
	task.wait(0.2)
end
print("DEMO models left to load", waiting)
if not models:FindFirstChild("JunkScattergun") then
	local gun = models:FindFirstChild("SiegeRailgun"):Clone()
	gun.Name = "JunkScattergun"
	gun.Parent = models
end
for _, remote in { spawner, hitter, shooter, clearer } do
	remote.Parent = ReplicatedStorage
end
