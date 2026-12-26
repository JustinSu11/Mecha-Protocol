--!strict
-- Keeps far mechs in sight on weak phones, with the boxes of `Shared.FarShape`. Looks only, on this player's device. On a better one
-- they are there too, but nobody sees them inside of the real pieces, and a script can't ask which graphics level is on.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EachChild = require(script.Parent:WaitForChild("EachChild"))
local ChassisBoxes = require(Shared:WaitForChild("ChassisBoxes"))
local FarShape = require(Shared:WaitForChild("FarShape"))
local LegSkin = require(Shared:WaitForChild("LegSkin"))
local Parts = require(Shared:WaitForChild("Parts"))

local FarMechs = {}

-- The uploaded mesh of models/fx/far_box.py. Without one, nothing happens.
local MESH = ""
-- Boxes in guns and legs are dark. Many legs are open frames that you can look into. A box in
-- the color of the leg stood out there (Studio, 2026-12-26), and a dark one passes for the machinery inside.
local GEAR = Color3.fromRGB(38, 40, 44)
-- Seconds between two looks at the distances.
local TICK = 0.25
-- Seconds until a mech gets new boxes again after it lost or got a block. Joining the blocks of a giant takes a phone a few frames.
local AGAIN = 2

-- A box in a gun or a leg: the piece it moves with, and where it sits on that.
type Inside = { block: BasePart, piece: BasePart, at: CFrame }
-- `gear` has the boxes of each gun or leg. The boxes are out of date once the mech lost or got a block.
type Far = { gear: { [Instance]: { BasePart } }, folder: Folder?, isOld: boolean, builtAt: number }

local mechsFar: { [Instance]: Far } = {}

local function clear(far: Far)
	if far.folder then
		far.folder:Destroy()
		far.folder = nil
	end
	table.clear(far.gear)
end

-- A box that moves along with `piece`.
local function boxOn(piece: BasePart, at: CFrame, size: Vector3, color: Color3): BasePart
	local box = Instance.new("Part")
	box.Name = "FarBox"
	box.Size = Vector3.one
	box.Color = color
	box.CastShadow, box.Massless = false, true
	box.CanCollide, box.CanTouch, box.CanQuery = false, false, false
	-- The mech keeps the part that it moves with.
	box.RootPriority = -127
	box.CFrame = piece.CFrame * at
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType, mesh.MeshId, mesh.Scale = Enum.MeshType.FileMesh, MESH, size / FarShape.CUBE
	mesh.Parent = box
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1, weld.C0 = piece, box, at
	weld.Parent = box
	return box
end

-- The biggest piece of a gun's model. It moves as the model does.
local function biggest(block: BasePart): BasePart
	local best, most = block, 0
	for _, item in block:GetDescendants() do
		if item:IsA("MeshPart") and item.Transparency < 0.5 then
			local volume = item.Size.X * item.Size.Y * item.Size.Z
			if volume > most then
				best, most = item, volume
			end
		end
	end
	return best
end

-- The boxes in a leg, from joint to joint, each with the part that carries its thigh, its shin or its foot. Nothing if it doesn't bend.
local function inLeg(block: BasePart): { { piece: BasePart, bone: FarShape.Bone } }
	local job, joint, knee = Parts.jobs[block.Name], block:FindFirstChild("SkinJoint"), block:GetAttribute("Knee")
	local found: { { piece: BasePart, bone: FarShape.Bone } } = {}
	if not LegSkin.JOBS[job] or not joint or not joint:IsA("Weld") or typeof(knee) ~= "number" then
		return found
	end
	local ankle = block:GetAttribute("Ankle")
	for name, bone in FarShape.bones(job, block.Size, knee, if typeof(ankle) == "number" then ankle else nil) do
		local piece: Instance? = if name == "Thigh" then joint.Part1 else block:FindFirstChild(name)
		if piece and piece:IsA("BasePart") then
			table.insert(found, { piece = piece, bone = bone })
		end
	end
	return found
end

local function build(mech: Instance, body: BasePart, far: Far)
	clear(far)
	far.isOld, far.builtAt = false, os.clock()
	local cells: { ChassisBoxes.Cube }, gear: { Inside }, sizes: { Vector3 } = {}, {}, {}
	for _, block in mech:GetChildren() do
		if not block:IsA("BasePart") then
			continue
		end
		local filled = nil
		if FarShape.isFull(block.Name) then
			local at = body.CFrame:ToObjectSpace(block.CFrame)
			local corner = at:VectorToWorldSpace(block.Size)
			local size = Vector3.new(math.abs(corner.X), math.abs(corner.Y), math.abs(corner.Z))
			filled = FarShape.cells(at.Position, size)
		end
		if filled then
			local look = block.Color:ToHex()
			for _, cell in filled do
				table.insert(cells, { cell = cell, look = look })
			end
		elseif FarShape.isGear(block.Name) or FarShape.isFull(block.Name) then
			local bones = inLeg(block)
			for _, one in bones do
				local from, to = one.bone.from, one.bone.to
				-- Along the bone. A way to look needs an upward line that isn't the same one.
				local up = if math.abs((to - from).Unit.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis
				table.insert(gear, { block = block, piece = one.piece, at = CFrame.lookAt((from + to) / 2, to, up) })
				table.insert(sizes, Vector3.new(one.bone.thick, one.bone.thick, (to - from).Magnitude))
			end
			if #bones == 0 then
				local piece = biggest(block)
				table.insert(gear, { block = block, piece = piece, at = CFrame.identity })
				table.insert(sizes, FarShape.inside(piece.Size))
			end
		end
	end
	local folder = Instance.new("Folder")
	folder.Name = "FarShape"
	for _, box in FarShape.body(cells) do
		boxOn(body, CFrame.new(box.middle), box.size, Color3.fromHex(box.look)).Parent = folder
	end
	for _, index in FarShape.gear(sizes) do
		local block = gear[index].block
		local box = boxOn(gear[index].piece, gear[index].at, sizes[index], GEAR)
		box.Parent = folder
		far.gear[block] = far.gear[block] or {}
		table.insert(far.gear[block], box)
	end
	folder.Parent = mech
	far.folder = folder
end

function FarMechs.start()
	if MESH == "" then
		return
	end
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	EachChild.watch(mechs, function(mech)
		local far: Far = { gear = {}, folder = nil, isOld = false, builtAt = 0 }
		mechsFar[mech] = far
		local function changed(item: Instance)
			far.isOld = far.isOld or item:IsA("BasePart")
			-- A gun that breaks off leaves without its box, which would fall down on its own.
			for _, box in far.gear[item] or {} do
				box:Destroy()
			end
			far.gear[item] = nil
		end
		local arriving, leaving = mech.ChildAdded:Connect(changed), mech.ChildRemoved:Connect(changed)
		return function()
			leaving:Disconnect()
			arriving:Disconnect()
			mechsFar[mech] = nil
			clear(far)
		end
	end)
	while true do
		task.wait(TICK)
		local camera = workspace.CurrentCamera
		for mech, far in table.clone(mechsFar) do
			local root = if mech:IsA("Model") then mech.PrimaryPart else nil
			local body = if root then root:FindFirstChild("Body") else nil
			local size = mech:GetAttribute("Size")
			if not camera or not root or not body or not body:IsA("BasePart") or mechsFar[mech] ~= far then
				continue
			end
			local distance = (root.Position - camera.CFrame.Position).Magnitude
			local isFar = FarShape.isFar(distance, if type(size) == "number" then size else 0, far.folder ~= nil)
			local isDue = far.isOld and os.clock() - far.builtAt > AGAIN
			if isFar and (not far.folder or isDue) then
				build(mech, body, far)
				-- One mech a frame, because a big one has over a thousand pieces.
				task.wait()
			elseif not isFar and far.folder then
				clear(far)
			end
		end
	end
end

return FarMechs
