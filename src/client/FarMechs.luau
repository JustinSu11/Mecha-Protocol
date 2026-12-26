--!strict
-- Keeps far mechs in sight on weak phones, with the boxes of `Shared.FarShape`. Looks only, on this player's device. On a better one
-- they are there too, but nobody sees them inside of the real pieces, and a script can't ask which graphics level is on.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EachChild = require(script.Parent:WaitForChild("EachChild"))
local ChassisBoxes = require(Shared:WaitForChild("ChassisBoxes"))
local FarShape = require(Shared:WaitForChild("FarShape"))
local LegSkin = require(Shared:WaitForChild("LegSkin"))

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

-- The biggest piece of a gun's model, or of the thigh, the shin and the foot of a leg. They move as the model does.
local function biggest(block: BasePart): { [string]: BasePart }
	local best: { [string]: BasePart }, most: { [string]: number } = {}, {}
	for _, item in block:GetDescendants() do
		if item:IsA("MeshPart") and item.Transparency < 0.5 then
			local piece = LegSkin.pieceOf(item.Name) or "Gun"
			local volume = item.Size.X * item.Size.Y * item.Size.Z
			if volume > (most[piece] or 0) then
				best[piece], most[piece] = item, volume
			end
		end
	end
	return if next(best) then best else { Gun = block }
end

local function build(mech: Instance, body: BasePart, far: Far)
	clear(far)
	far.isOld, far.builtAt = false, os.clock()
	local cells: { ChassisBoxes.Cube }, gear: { BasePart }, sizes: { Vector3 } = {}, {}, {}
	local pieces: { BasePart } = {}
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
			for _, piece in biggest(block) do
				table.insert(gear, block)
				table.insert(pieces, piece)
				table.insert(sizes, piece.Size)
			end
		end
	end
	local folder = Instance.new("Folder")
	folder.Name = "FarShape"
	for _, box in FarShape.body(cells) do
		boxOn(body, CFrame.new(box.middle), box.size, Color3.fromHex(box.look)).Parent = folder
	end
	for _, index in FarShape.gear(sizes) do
		local piece = pieces[index]
		local box = boxOn(piece, CFrame.identity, FarShape.inside(piece.Size), GEAR)
		box.Parent = folder
		local block = gear[index]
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
