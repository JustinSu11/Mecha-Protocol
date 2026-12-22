--!strict
-- MEASUREMENT BRANCH ONLY, never merged. Walks 32 mechs close together through a list of setups, one after the other.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local LoadTestBuild = require(ReplicatedStorage.Shared.LoadTestBuild)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Collisions = require(script.Parent.Collisions)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)

local CrowdBench = {}

local COUNT, COLUMNS, GAP = 32, 8, 150
local PAD = CFrame.new(0, 3000, 0)
local SETTLE, SAMPLE = 14, 10

type Setup = { name: string, parts: number, joined: boolean, fight: boolean }
local SETUPS: { Setup } = {
	{ name = "empty", parts = 0, joined = true, fight = false },
	{ name = "400 as on dev", parts = 400, joined = false, fight = false },
	{ name = "400 joined", parts = 400, joined = true, fight = false },
	{ name = "400 as on dev, under fire", parts = 400, joined = false, fight = true },
	{ name = "400 joined, under fire", parts = 400, joined = true, fight = true },
	{ name = "200 as on dev", parts = 200, joined = false, fight = false },
}

-- Hits random spots of random mechs, `RATE` times a second, like a big fight.
local RATE = 40
local function shoot(mechs: { Model })
	local random = Random.new()
	local shooter, target = mechs[random:NextInteger(1, #mechs)], mechs[random:NextInteger(1, #mechs)]
	local root = target.PrimaryPart
	if shooter == target or not root or not target.Parent then
		return
	end
	local from = root.Position + random:NextUnitVector() * 200
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { target }
	local hit = workspace:Raycast(from, root.Position - from, params)
	if hit then
		MechHealth.hit(hit.Instance, hit.Position, 30, shooter, "Shot")
	end
end

-- Real shots and rams on one mech, with a line for each check.
local function check(folder: Folder)
	local function say(name: string, ok: boolean, more: string)
		print(`JOIN | {if ok then "ok" else "WRONG"} | {name} | {more}`)
	end
	local function make(name: string, at: CFrame): Model
		local mech = MechAssembly.create(LoadTestBuild(), at)
		mech.Name = name
		mech:SetAttribute("Armed", true)
		MechHealth.add(mech, LoadTestBuild(), function() end)
		Collisions.add(mech)
		mech.Parent = folder
		assert(mech.PrimaryPart, "No root").Anchored = true
		return mech
	end
	local shooter = make("ShooterA", PAD * CFrame.new(-600, 0, 0))
	local mech = make("TargetA", PAD * CFrame.new(600, 0, 0))
	task.wait(1)
	local root = assert(mech.PrimaryPart, "No root")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { mech }
	-- One ray through the body, all in one frame: every cube that breaks has to open the way to the next.
	local from = root.CFrame * Vector3.new(200, 25, -25)
	local along = root.CFrame:VectorToWorldSpace(Vector3.new(-400, 0, 0))
	local depths: { string } = {}
	local last, grows = -1, true
	for _ = 1, 6 do
		local hit = workspace:Raycast(from, along, params)
		if not hit then
			break
		end
		local depth = (hit.Position - from).Magnitude
		table.insert(depths, `{hit.Instance.Name} {string.format("%.1f", depth)}`)
		if depth <= last + 0.5 then
			grows = false
		end
		last = depth
		MechHealth.hit(hit.Instance, hit.Position, 10000, shooter, "Shot")
	end
	say("holes open in the same frame", grows and #depths == 6, table.concat(depths, ", "))
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Include
	overlap.FilterDescendantsInstances = { mech }
	local gone = #workspace:GetPartBoundsInBox(CFrame.new(from + along.Unit * (last - 5)), Vector3.one, overlap) == 0
	say("the broken cube no longer blocks", gone, "")
	local wrecks = 0
	for _, item in workspace:GetChildren() do
		if item.Name == "JunkCube" then
			wrecks += 1
		end
	end
	say("broken cubes lie loose", wrecks > 0, `{wrecks} cubes`)
	-- A real ram: this mech slides into the other one at 60 studs a second for two seconds.
	local rammer = make("RammerA", PAD * CFrame.new(300, 0, 300))
	local wall = make("WallA", PAD * CFrame.new(300, 0, 100))
	task.wait(1)
	local before = #wall:GetChildren()
	local hitsBefore = wall:GetAttribute("Hits")
	local ramRoot = assert(rammer.PrimaryPart, "No root")
	ramRoot.Anchored = false
	ramRoot:SetNetworkOwner(nil)
	local push = Instance.new("LinearVelocity")
	push.Attachment0 = ramRoot:FindFirstChildOfClass("Attachment")
	push.MaxForce = math.huge
	push.VectorVelocity = Vector3.new(0, 0, -60)
	push.Parent = ramRoot
	task.wait(4)
	say(
		"a ram touches shared cubes",
		wall:GetAttribute("Hits") ~= hitsBefore,
		`{tostring(wall:GetAttribute("Hits"))} hits, {before} then {#wall:GetChildren()} children, condition {MechHealth.condition(
			wall
		)}`
	)
	-- Blow one up, and look for leftovers once its wrecks should be gone.
	for index = 1, 400 do
		if not wall.Parent then
			break
		end
		MechHealth.hitPart(wall, index, 10000, shooter, "Shot")
	end
	say("it explodes", wall.Parent == nil, "")
	for _, other in { shooter, mech, rammer } do
		other:Destroy()
	end
	task.wait(8)
	local left = 0
	for _, item in workspace:GetChildren() do
		if item.Name == "JunkCube" then
			left += 1
		end
	end
	say("nothing stays behind", left == 0, `{left} cubes left`)
end

function CrowdBench.start(folder: Folder)
	local pad = Instance.new("Part")
	pad.Name = "CrowdPad"
	pad.Anchored = true
	pad.Size = Vector3.new(2000, 20, 2000)
	pad.CFrame = PAD * CFrame.new(0, -10, 0)
	pad.Parent = workspace
	local walkers: { Model } = {}
	local fighting, due = false, 0
	RunService.PreSimulation:Connect(function(seconds)
		due = if fighting then due + seconds * RATE else 0
		while due >= 1 do
			due -= 1
			shoot(walkers)
		end
		local angle = os.clock()
		for _, mech in walkers do
			if not mech.Parent then
				continue
			end
			MechDrive.step(mech, Vector3.new(math.cos(angle), 0, math.sin(angle)), seconds, false)
		end
	end)
	task.spawn(function()
		-- The player's mech comes along, so the crowd streams in.
		local own: Model? = nil
		while not own do
			task.wait(1)
			for _, mech in folder:GetChildren() do
				if tonumber(mech.Name) and mech:IsA("Model") then
					own = mech
				end
			end
		end
		task.wait(3)
		assert(own):PivotTo(PAD * CFrame.new(0, 80, 420))
		check(folder)
		for round = 1, 2 do
			for at = 1, #SETUPS do
				-- The second round goes backward, so a slow drift doesn't favor one setup.
				local now = SETUPS[if round == 1 then at else #SETUPS + 1 - at]
				workspace:SetAttribute("NoJoin", not now.joined)
				task.wait(1)
				local made: { Model } = {}
				if now.parts > 0 then
					local build = LoadTestBuild(now.parts)
					for index = 1, COUNT do
						local column, row = (index - 1) % COLUMNS, (index - 1) // COLUMNS
						local spot = CFrame.new((column - (COLUMNS - 1) / 2) * GAP, 0, (row - 1.5) * GAP)
						local mech = MechAssembly.create(build, PAD * spot)
						mech.Name = `Extra{index}`
						mech:SetAttribute("Armed", true)
						MechHealth.add(mech, build, function() end)
						Collisions.add(mech)
						mech.Parent = folder
						assert(mech.PrimaryPart):SetNetworkOwner(nil)
						table.insert(made, mech)
						task.wait()
					end
				end
				walkers = made
				fighting = now.fight
				task.wait(SETTLE)
				workspace:SetAttribute("CrowdMeasure", `{round} {now.name}`)
				task.wait(SAMPLE + 1)
				workspace:SetAttribute("CrowdMeasure", nil)
				walkers, fighting = {}, false
				for _, mech in made do
					mech:Destroy()
				end
				task.wait(2)
			end
		end
		workspace:SetAttribute("CrowdMeasure", "done")
	end)
end

return CrowdBench
