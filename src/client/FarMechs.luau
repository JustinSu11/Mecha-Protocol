--!strict
-- Keeps far mechs in sight on weak phones, with the boxes of `Shared.FarShape`. Looks only, on this player's device. On a better one
-- they are there too, but nobody sees them inside of the real pieces, and a script can't ask which graphics level is on.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EachChild = require(script.Parent:WaitForChild("EachChild"))
local FarShape = require(Shared:WaitForChild("FarShape"))

local FarMechs = {}

-- The uploaded mesh of models/fx/far_box.py. Without one, nothing happens.
local MESH = ""
-- Seconds between two looks at the distances.
local TICK = 0.25

-- `boxes` has the box of each piece. They are out of date once the mech lost or got a block.
type Far = { boxes: { [Instance]: BasePart }, folder: Folder?, isOld: boolean }

local mechsFar: { [Instance]: Far } = {}

local function clear(far: Far)
	if far.folder then
		far.folder:Destroy()
		far.folder = nil
	end
	table.clear(far.boxes)
end

local function boxIn(piece: BasePart, size: Vector3): BasePart
	local box = Instance.new("Part")
	box.Name = "FarBox"
	box.Size = Vector3.one
	box.Color = piece.Color
	box.CastShadow, box.Massless = false, true
	box.CanCollide, box.CanTouch, box.CanQuery = false, false, false
	-- The mech keeps the part that it moves with.
	box.RootPriority = -127
	box.LocalTransparencyModifier = piece.LocalTransparencyModifier
	box.CFrame = piece.CFrame
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType, mesh.MeshId, mesh.Scale = Enum.MeshType.FileMesh, MESH, size / FarShape.CUBE
	mesh.Parent = box
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1 = piece, box
	weld.Parent = box
	return box
end

local function build(mech: Instance, far: Far)
	clear(far)
	far.isOld = false
	local parts: { BasePart }, pieces: { FarShape.Piece } = {}, {}
	for _, item in mech:GetDescendants() do
		if item:IsA("BasePart") and item.Transparency < 0.5 then
			table.insert(parts, item)
			table.insert(pieces, { size = item.Size, isMesh = item:IsA("MeshPart") })
		end
	end
	local folder = Instance.new("Folder")
	folder.Name = "FarShape"
	for _, index in FarShape.pick(pieces) do
		local box = boxIn(parts[index], FarShape.inside(pieces[index]))
		box.Parent = folder
		far.boxes[parts[index]] = box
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
		local far: Far = { boxes = {}, folder = nil, isOld = false }
		mechsFar[mech] = far
		-- Without its piece a box would fall to the ground.
		local leaving = mech.DescendantRemoving:Connect(function(item)
			local box = far.boxes[item]
			if box then
				far.boxes[item] = nil
				box:Destroy()
				far.isOld = true
			end
		end)
		local arriving = mech.ChildAdded:Connect(function(item)
			far.isOld = far.isOld or item:IsA("BasePart")
		end)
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
			local size = mech:GetAttribute("Size")
			if not camera or not root or mechsFar[mech] ~= far then
				continue
			end
			local distance = (root.Position - camera.CFrame.Position).Magnitude
			local isFar = FarShape.isFar(distance, if type(size) == "number" then size else 0, far.folder ~= nil)
			if isFar and (not far.folder or far.isOld) then
				build(mech, far)
				-- One mech a frame, because a big one has over a thousand pieces.
				task.wait()
			elseif not isFar and far.folder then
				clear(far)
			end
		end
	end
end

return FarMechs
