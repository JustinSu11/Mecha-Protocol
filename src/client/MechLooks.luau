--!strict
-- Shows the mech look that a player wears on their mech, on every device. For Overgrown that is moss, flowers and vines on
-- the free sides of the body, and a few fireflies. Looks.luau says where they grow, and the server paints the mech.
-- The plants hang on the blocks they grow on, so they break off, fade and cloak together with them.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Detail = require(Shared:WaitForChild("Detail"))
local Looks = require(Shared:WaitForChild("Looks"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local Parts = require(Shared:WaitForChild("Parts"))

local MechLooks = {}

local CHECK_EVERY = 0.25
local CELL = MechLayout.CELL
-- The slanted side of a slope is longer than the top of a cube, so its moss is stretched by this much.
local SLANT = 1.12
-- Fireflies a second, and how far around the mech's body they fly, in studs.
local FLIES, FLIES_AROUND = 5, 24

type Strength = "Full" | "Light"
type Shown = {
	strength: Strength,
	-- The pieces of each plant, by what grows where.
	plants: { [string]: { BasePart } },
	flies: Part?,
	-- Whether the mech lost or got a block since the plants were chosen.
	isOld: boolean,
	connections: { RBXScriptConnection },
}
local shown: { [Model]: Shown } = {}

local function toVector(v: MechLayout.Vec): Vector3
	return Vector3.new(v.x, v.y, v.z)
end

-- Welds a copy of a piece to a block, with the piece's pivot at `at`, counted from the block.
local function join(template: BasePart, block: BasePart, at: CFrame, scale: Vector3): BasePart
	local part = template:Clone()
	local offset = template.PivotOffset
	part.Size = template.Size * scale
	offset = offset.Rotation + offset.Position * scale
	part.Anchored = false
	part.Massless = true
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.CFrame = block.CFrame * at * offset:Inverse()
	-- A block the player's own cloak or view makes see-through has plants that are just as see-through.
	part.LocalTransparencyModifier = block.LocalTransparencyModifier
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1, weld.C0, weld.C1 = block, part, at, offset
	weld.Parent = part
	part.Parent = block
	return part
end

-- Where a plant is held, counted from the middle of the mech.
local function placeOf(plant: Looks.Plant): (CFrame, Vector3)
	local middle = toVector(MechLayout.cellMiddle(plant.cell))
	local out = toVector(MechLayout.faceOut(plant.face))
	local up = Vector3.yAxis
	if plant.onSlope then
		-- It lies on the slanted side, which goes through the middle of the cell.
		local normal = (up + out).Unit
		return CFrame.fromMatrix(middle, normal:Cross(up - out).Unit, normal), Vector3.new(SLANT, 1, SLANT)
	elseif plant.piece == "Edge" or plant.piece == "Vine" then
		-- From the upper edge of the side, with its front away from the mech.
		return CFrame.lookAlong(middle + (out + up) * CELL / 2, out), Vector3.one
	end
	return CFrame.new(middle + up * CELL / 2) * CFrame.Angles(0, plant.turns * math.pi / 2, 0), Vector3.one
end

-- What a mech is made of now, in cells of its grid.
type Body = {
	cubes: { MechLayout.Cell },
	slopes: { Looks.Slope },
	taken: { [string]: boolean },
	blocks: { [string]: BasePart },
}

-- A block's place counted from the middle of the mech, on the grid: with every step the body bounces a bit.
local function onGrid(origin: CFrame, block: BasePart): CFrame
	local now = origin:ToObjectSpace(block.CFrame)
	local half = CELL / 2
	local x, y, z = now.X, now.Y, now.Z
	local right, up = now.RightVector, now.UpVector
	local function straight(way: Vector3): Vector3
		return toVector(MechLayout.faceOut(MechLayout.faceAlong({ x = way.X, y = way.Y, z = way.Z })))
	end
	return CFrame.fromMatrix(
		Vector3.new(math.round(x / half), math.round(y / half), math.round(z / half)) * half,
		straight(right),
		straight(up)
	)
end

local function read(mech: Instance, origin: CFrame): Body
	local body: Body = { cubes = {}, slopes = {}, taken = {}, blocks = {} }
	for _, block in mech:GetChildren() do
		if not block:IsA("BasePart") or not Parts.list[block.Name] then
			continue
		end
		local at = onGrid(origin, block)
		local size = at:VectorToWorldSpace(block.Size)
		local shape = if Parts.block[block.Name] then Parts.shape[block.Name] else nil
		local cells = Looks.cellsIn(
			{ x = at.X, y = at.Y, z = at.Z },
			{ x = math.abs(size.X) / 2, y = math.abs(size.Y) / 2, z = math.abs(size.Z) / 2 }
		)
		for _, cell in cells do
			local key = MechLayout.cellKey(cell)
			body.taken[key] = true
			body.blocks[key] = block
			if shape == "JunkCube" or shape == "JunkFrame" then
				table.insert(body.cubes, cell)
			end
		end
		-- A slope that stands upright falls to its front.
		if shape == "JunkSlope" and at.UpVector.Y > 0.9 and #cells == 1 then
			local front = at.LookVector
			local face = MechLayout.faceAlong({ x = front.X, y = front.Y, z = front.Z })
			table.insert(body.slopes, { cell = cells[1], face = face })
		end
	end
	return body
end

local function addFlies(mech: Model, root: BasePart): Part?
	local low, high = mech:GetAttribute("BodyLow"), mech:GetAttribute("BodyHigh")
	if typeof(low) ~= "Vector3" or typeof(high) ~= "Vector3" then
		return nil
	end
	local box = Instance.new("Part")
	box.Name = "Fireflies"
	box.Transparency = 1
	box.Massless = true
	box.CanCollide, box.CanTouch, box.CanQuery, box.CastShadow = false, false, false, false
	box.Size = high - low + Vector3.new(1, 0.5, 1) * FLIES_AROUND
	local at = CFrame.new((low + high) / 2)
	box.CFrame = root.CFrame * at
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1, weld.C0 = root, box, at
	weld.Parent = box
	local flies = Instance.new("ParticleEmitter")
	flies.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	flies.Color = ColorSequence.new(Color3.fromHex("#ffc65a"))
	flies.LightEmission, flies.LightInfluence = 1, 0
	flies.Rate = FLIES
	flies.Lifetime = NumberRange.new(3, 5)
	flies.Speed = NumberRange.new(1, 2.5)
	flies.SpreadAngle = Vector2.new(180, 180)
	flies.Size = NumberSequence.new(1.6)
	-- Each one glows up and goes out again.
	flies.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.3, 0.1),
		NumberSequenceKeypoint.new(0.6, 0.5),
		NumberSequenceKeypoint.new(1, 1),
	})
	flies.Shape = Enum.ParticleEmitterShape.Box
	flies.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	flies.Parent = box
	box.Parent = root
	return box
end

local function pull(pieces: { BasePart })
	for _, piece in pieces do
		piece:Destroy()
	end
end

-- Puts one plant on the block it grows on, with the lit hearts of its flowers if the mech is close by.
local function plantOn(
	body: Body,
	origin: CFrame,
	plant: Looks.Plant,
	templates: Instance,
	isFull: boolean
): { BasePart }
	local block = body.blocks[MechLayout.cellKey(plant.cell)]
	local place, scale = placeOf(plant)
	local at = onGrid(origin, block):Inverse() * place
	local pieces: { BasePart } = {}
	for _, name in if isFull then { plant.piece, `{plant.piece}Glow` } else { plant.piece :: string } do
		local template = templates:FindFirstChild(name)
		if template and template:IsA("BasePart") then
			local piece = join(template, block, at, scale)
			piece.CastShadow = isFull and #pieces == 0
			table.insert(pieces, piece)
		end
	end
	return pieces
end

-- Makes the plants on a mech match what is left of it. Plants that can stay aren't touched.
local function grow(mech: Model, root: BasePart, now: Shown, templates: Instance)
	local isFull = now.strength == "Full"
	local body = read(mech, root.CFrame)
	local wanted: { [string]: Looks.Plant } = {}
	for _, plant in Looks.plants(body.cubes, body.slopes, body.taken, if isFull then Looks.MOST else Looks.MOST_LIGHT) do
		wanted[`{plant.piece} {plant.face} {MechLayout.cellKey(plant.cell)}`] = plant
	end
	for key, pieces in table.clone(now.plants) do
		local plant = wanted[key]
		if not plant or pieces[1].Parent ~= body.blocks[MechLayout.cellKey(plant.cell)] then
			pull(pieces)
			now.plants[key] = nil
		end
	end
	for key, plant in wanted do
		if now.plants[key] then
			continue
		end
		local pieces = plantOn(body, root.CFrame, plant, templates, isFull)
		if #pieces > 0 then
			now.plants[key] = pieces
		end
	end
	now.isOld = false
end

-- Dresses a mech that stands still in a window of the shop. Its blocks are the children of `mech`, counted from the
-- middle of the world.
function MechLooks.dress(mech: Instance, templates: Instance, isFull: boolean)
	local body = read(mech, CFrame.identity)
	for _, plant in Looks.plants(body.cubes, body.slopes, body.taken, if isFull then Looks.MOST else Looks.MOST_LIGHT) do
		for _, piece in plantOn(body, CFrame.identity, plant, templates, isFull) do
			piece.Anchored = true
		end
	end
end

local function remove(mech: Model)
	local now = shown[mech]
	if now then
		shown[mech] = nil
		for _, connection in now.connections do
			connection:Disconnect()
		end
		for _, pieces in now.plants do
			pull(pieces)
		end
		if now.flies then
			now.flies:Destroy()
		end
	end
end

local function add(mech: Model, strength: Strength): Shown
	local now: Shown = { strength = strength, plants = {}, flies = nil, isOld = true, connections = {} }
	local function changed(item: Instance)
		if item:IsA("BasePart") then
			now.isOld = true
		end
	end
	now.connections = { mech.ChildAdded:Connect(changed), mech.ChildRemoved:Connect(changed) }
	shown[mech] = now
	return now
end

-- The pieces of a look, once they are uploaded.
function MechLooks.pieces(id: string): Instance?
	local models = ReplicatedStorage:FindFirstChild("LookModels")
	return models and models:FindFirstChild(id)
end

-- The pieces of the look a mech wears.
function MechLooks.piecesOf(mech: Model): Instance?
	local id = mech:GetAttribute(Looks.ATTRIBUTE)
	return if type(id) == "string" then MechLooks.pieces(id) else nil
end

local function refresh(mechs: Instance)
	local camera = workspace.CurrentCamera
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	for _, mech in if camera then mechs:GetChildren() else {} do
		local root = if mech:IsA("Model") then mech.PrimaryPart else nil
		local templates = if root then MechLooks.piecesOf(mech :: Model) else nil
		if not mech:IsA("Model") or not root or not templates then
			continue
		end
		local now = shown[mech]
		local distance = (root.CFrame.Position - camera.CFrame.Position).Magnitude
		-- Plants stand still, so they also show for players who asked for less motion.
		local strength = Detail.wake(distance, isPhone, false, now and now.strength) :: Strength?
		if now and now.strength ~= strength then
			remove(mech)
		end
		if strength then
			local current = shown[mech] or add(mech, strength)
			if current.isOld then
				grow(mech, root, current, templates)
			end
			local isLively = strength == "Full"
				and not GuiService.ReducedMotionEnabled
				and mech:GetAttribute("Cloaked") ~= true
			if isLively and not current.flies then
				current.flies = addFlies(mech, root)
			elseif not isLively and current.flies then
				current.flies:Destroy()
				current.flies = nil
			end
		end
	end
end

function MechLooks.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	mechs.ChildRemoved:Connect(function(mech)
		if mech:IsA("Model") then
			remove(mech)
		end
	end)
	local waited = 0
	RunService.Heartbeat:Connect(function(passed)
		waited += passed
		if waited >= CHECK_EVERY then
			waited = 0
			refresh(mechs)
			return
		end
		-- A mech that just lost blocks can't wait, or its plants would blink.
		for mech, now in shown do
			local root, templates = mech.PrimaryPart, MechLooks.piecesOf(mech)
			if now.isOld and root and templates then
				grow(mech, root, now, templates)
			end
		end
	end)
end

return MechLooks
