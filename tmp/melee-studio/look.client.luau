--!strict
-- Client half of the look test. Workspace.MeleeShot puts the camera somewhere: a grade such as "Warlord" for a close
-- picture of its part, "Huge" or "Lopsided" for the whole of that mech, "row" for all twelve, or a number of studs from the middle of the row. Workspace.MeleeList = a mech's
-- name lists everything that still shows of it.
local RunService = game:GetService("RunService")
local FLOOR = 4000
local mechs = workspace:WaitForChild("Mechs")

local OTHERS: { [string]: string } = { Railgun = "ForbiddenRailgun", Seeker = "CataclysmSeeker" }
-- One bare beam that doesn't face the camera, between two attachments that are turned like the world: x along the beam, y up,
-- z toward the row's camera. It is 20 studs long and 6 wide, and there is no other beam near it. If it is as wide as the y
-- axis, "ProbeFront" shows a red band 6 studs high and "ProbeTop" only a line. If it is as wide as the z axis, the other way
-- round. A green ball marks its middle, 1 stud across.
local PROBE = Vector3.new(-250, FLOOR + 100, 0)
do
	local holder = Instance.new("Part")
	holder.Name, holder.Anchored, holder.CanCollide = "BeamProbe", true, false
	holder.Shape, holder.Size, holder.Position = Enum.PartType.Ball, Vector3.one, PROBE
	holder.Color, holder.Material = Color3.new(0, 1, 0), Enum.Material.Neon
	holder.Parent = workspace
	local ends: { Attachment } = {}
	for index, x in { -10, 10 } do
		local spot = Instance.new("Attachment")
		spot.CFrame = CFrame.new(x, 0, 0)
		spot.Parent = holder
		ends[index] = spot
	end
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = ends[1], ends[2]
	beam.Width0, beam.Width1, beam.FaceCamera = 6, 6, false
	beam.Color, beam.Transparency = ColorSequence.new(Color3.new(1, 0, 0)), NumberSequence.new(0)
	beam.LightInfluence, beam.Segments = 0, 10
	beam.Parent = holder
end

local function partOf(grade: string): BasePart?
	local mech = mechs:FindFirstChild("Look" .. grade)
	local part = mech and mech:FindFirstChild(OTHERS[grade] or grade .. "Cloak")
	return if part and part:IsA("BasePart") then part else nil
end

RunService:BindToRenderStep("MeleeShot", Enum.RenderPriority.Last.Value + 1, function()
	local shot = workspace:GetAttribute("MeleeShot")
	local camera = workspace.CurrentCamera
	if shot == nil or not camera then
		return
	end
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = 50
	local part = if typeof(shot) == "string" then partOf(shot) else nil
	local whole = if shot == "Huge"
			or shot == "Lopsided"
			or shot == "Gorilla"
		then mechs:FindFirstChild("Look" .. shot)
		elseif shot == "GorillaBack" then mechs:FindFirstChild("LookGorilla")
		else nil
	if whole and whole:IsA("Model") then
		local middle = whole:GetPivot().Position
		camera.CFrame = CFrame.lookAt(middle + Vector3.new(90, 50, if shot == "GorillaBack" then -230 else 230), middle)
	elseif shot == "ProbeFront" then
		camera.CFrame = CFrame.lookAt(PROBE + Vector3.new(0, 0, 30), PROBE)
	elseif shot == "ProbeTop" then
		camera.CFrame = CFrame.lookAt(PROBE + Vector3.new(0, 30, 0), PROBE, -Vector3.zAxis)
	elseif part then
		camera.CFrame = CFrame.lookAt(part.Position + Vector3.new(16, 8, 24), part.Position)
	elseif shot == "row" then
		camera.CFrame = CFrame.lookAt(Vector3.new(715, FLOOR + 260, 1050), Vector3.new(715, FLOOR + 30, 0))
	elseif typeof(shot) == "number" then
		camera.CFrame = CFrame.lookAt(Vector3.new(715, FLOOR + 90, shot), Vector3.new(715, FLOOR + 40, 0))
	end
end)

local function whereOf(thing: Instance): Vector3?
	local parent: Instance? = thing
	while parent and parent ~= workspace do
		if parent:IsA("Attachment") then
			return parent.WorldPosition
		elseif parent:IsA("BasePart") then
			return parent.Position
		end
		parent = parent.Parent
	end
	return nil
end

workspace:GetAttributeChangedSignal("MeleeList"):Connect(function()
	local name = workspace:GetAttribute("MeleeList")
	local mech = if typeof(name) == "string" then mechs:FindFirstChild(name) else nil
	if not mech or not mech:IsA("Model") then
		return
	end
	local box, size = mech:GetBoundingBox()
	local found: { [string]: number } = {}
	for _, thing in workspace:GetDescendants() do
		local shows = false
		if thing:IsA("BasePart") then
			shows = 1 - (1 - thing.Transparency) * (1 - thing.LocalTransparencyModifier) < 0.98
				and thing.Name ~= "MeleeFloor"
		elseif thing:IsA("ParticleEmitter") or thing:IsA("Beam") or thing:IsA("Trail") or thing:IsA("Light") then
			shows = (thing :: any).Enabled
		elseif thing:IsA("BillboardGui") or thing:IsA("Highlight") or thing:IsA("Decal") then
			shows = if thing:IsA("Decal") then thing.Transparency < 0.98 else (thing :: any).Enabled
		end
		local at = if shows then whereOf(thing) else nil
		if at then
			local offset = box:PointToObjectSpace(at)
			if
				math.abs(offset.X) < size.X / 2 + 15
				and math.abs(offset.Y) < size.Y / 2 + 25
				and math.abs(offset.Z) < size.Z / 2 + 15
			then
				local kind = `{thing.ClassName} {thing:GetFullName()}`
				found[kind] = (found[kind] or 0) + 1
			end
		end
	end
	local lines = 0
	for kind, count in found do
		lines += 1
		if lines <= 40 then
			print("MELEE shows", name, count, kind)
		end
	end
	print("MELEE shows", name, "cloaked", mech:GetAttribute("Cloaked"), lines, "kinds of things in all")
end)
