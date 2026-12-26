--!strict
-- Shows the mech look that a player wears on their mech, on every device. For Overgrown that is moss, flowers and vines on
-- the free sides of the body, and a few fireflies. Looks.luau says where they grow. For Blueprint it is a drawing: white
-- edges on the body and on every part, a fine grid, the body's sizes in studs, and a light that slowly climbs over it.
-- Drawing.luau says where its lines are. The server paints the mech.
-- The pieces hang on the blocks they belong to, so they break off, fade and cloak together with them.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BodyParts = require(Shared:WaitForChild("BodyParts"))
local Detail = require(Shared:WaitForChild("Detail"))
local MechSize = require(Shared:WaitForChild("MechSize"))
local Drawing = require(Shared:WaitForChild("Drawing"))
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
-- The color of a drawn line, and where the climbing light is.
local INK, LIT = Color3.fromRGB(158, 209, 255), Color3.new(1, 1, 1)
-- How long the light takes to climb over the whole mech, in seconds, and how far below and above it that starts and ends.
local CLIMB, CLIMB_MORE = 4.6, 10
-- A line only gets a new color once it changed by this much.
local LEAST_CHANGE = 0.04
-- How far flat signs stand off their side, in studs, so they never flicker.
local OFF = 0.12
-- The name of the fine grid on the cubes.
local GRID = "BlueprintGrid"
-- How much thicker a line gets where the climbing light is.
local SWELL = 0.7
-- The band of light on the walls: how many studs of a wall it covers, and how many studs before the end of a wall it
-- starts to go out.
local BAND, BAND_ENDS = 5, 2
-- The soft glow where the climbing light crosses a gun or a leg: its color, its size in studs, and how far it is moved
-- toward the camera so the part doesn't hide it.
local GLOW, GLOW_WIDE, GLOW_NEAR = Color3.fromRGB(143, 212, 255), 7, 6
local SOFT = "rbxasset://textures/particles/sparkles_main.dds"

type Strength = "Full" | "Light"
-- One copy of the piece with this name, for the block in this cell. `at` is where it is held, counted from the middle of
-- the mech. The key is the same as long as nothing about it changes. An edge of a part is held by one mesh of it instead,
-- `on`, at `onAt` from its middle, so it moves with a leg that steps or a gun that aims.
export type Item = {
	key: string,
	piece: string,
	cell: MechLayout.Cell,
	at: CFrame,
	scale: Vector3,
	on: BasePart?,
	onAt: CFrame?,
}
type Lit = { part: BasePart, size: Vector3, low: number, high: number, share: number }
-- The glow on one gun or leg, with its edges.
type Glow = { at: Attachment, light: ParticleEmitter, edges: { Item } }
-- The light on one wall. `low` and `high` are the ends of the wall counted from the block that holds it.
type Band = {
	beam: Beam,
	bottom: Attachment,
	top: Attachment,
	low: CFrame,
	high: CFrame,
	from: number,
	to: number,
	wide: number,
}
type Shown = {
	strength: Strength,
	parts: { [string]: BasePart },
	-- The lines that the climbing light passes, and since when it climbs.
	lines: { [string]: Lit },
	bands: { Band },
	glows: { Glow },
	time: number,
	flies: Part?,
	-- Whether the mech lost or got a block since the pieces were chosen.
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
	elseif plant.face ~= 1 then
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
	-- The parts that have a model of their own, such as guns and legs, and a cell of each.
	parts: { { block: BasePart, skin: Model, cell: MechLayout.Cell } },
}

-- Where the middle of a mech is now, and the middle of its body, which Walk bounces with every step. At rest both are the same.
type Middle = { root: CFrame, body: CFrame }
local function middleOf(root: BasePart): Middle
	local body = root:FindFirstChild("Body")
	return { root = root.CFrame, body = if body and body:IsA("BasePart") then body.CFrame else root.CFrame }
end

-- A block's place on the grid while the mech is at rest, counted from its middle.
local function onGrid(middle: Middle, block: BasePart): CFrame
	local now = (if BodyParts.bounces(block) then middle.body else middle.root):ToObjectSpace(block.CFrame)
	-- Cubes fill their cells. Other parts, such as a shield, don't, so the middle of those can be on any stud.
	local step = if Parts.block[block.Name] then CELL / 2 else 1
	local x, y, z = now.X, now.Y, now.Z
	local right, up = now.RightVector, now.UpVector
	local function straight(way: Vector3): Vector3
		return toVector(MechLayout.faceOut(MechLayout.faceAlong({ x = way.X, y = way.Y, z = way.Z })))
	end
	return CFrame.fromMatrix(
		Vector3.new(math.round(x / step), math.round(y / step), math.round(z / step)) * step,
		straight(right),
		straight(up)
	)
end

local function read(mech: Instance, middle: Middle): Body
	local body: Body = { cubes = {}, slopes = {}, taken = {}, blocks = {}, parts = {} }
	for _, block in mech:GetChildren() do
		if not block:IsA("BasePart") or not Parts.list[block.Name] then
			continue
		end
		local at = onGrid(middle, block)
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
		local skin = if Parts.block[block.Name] then nil else block:FindFirstChild("Skin")
		if skin and skin:IsA("Model") and cells[1] then
			table.insert(body.parts, { block = block, skin = skin, cell = cells[1] })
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

-- The plants of Overgrown, and the lit hearts of their flowers. From far away only the flowers at the front have those.
local function plantItems(body: Body, isFull: boolean): { Item }
	local items: { Item } = {}
	-- The hearts at the front count as one piece.
	local most = if isFull then Looks.MOST else Looks.MOST_LIGHT - 1
	for at, plant in Looks.plants(body.cubes, body.slopes, body.taken, most) do
		local place, scale = placeOf(plant)
		local isLit = isFull or (at == 1 and plant.piece == "Edge")
		for _, piece in if isLit then { plant.piece, `{plant.piece}Glow` } else { plant.piece :: string } do
			local key = `{piece} {plant.face} {MechLayout.cellKey(plant.cell)}`
			table.insert(items, { key = key, piece = piece, cell = plant.cell, at = place, scale = scale })
		end
	end
	return items
end

local function lineItem(line: Drawing.Line): Item
	local from, to = toVector(line.from), toVector(line.to)
	return {
		key = `{line.piece} {from} {to}`,
		piece = line.piece,
		cell = line.cell,
		at = MechLooks.along(from, to),
		scale = Vector3.new(1, 1, (to - from).Magnitude / CELL),
	}
end

-- Where a line lies from one point to another. The pieces for lines are made along Z.
function MechLooks.along(from: Vector3, to: Vector3): CFrame
	local way = to - from
	local up = if math.abs(way.Y) > 0.9 * way.Magnitude then Vector3.xAxis else Vector3.yAxis
	return if way.Magnitude < 0.01 then CFrame.new(from) else CFrame.lookAlong((from + to) / 2, way, up)
end

-- The edges of the guns, legs and other parts.
local function partItems(body: Body, middle: Middle, isFull: boolean): { Item }
	local items: { Item } = {}
	local most = if isFull then Drawing.MOST_PARTS else Drawing.MOST_PARTS_LIGHT
	for _, part in body.parts do
		local model = part.skin:GetAttribute("Model")
		local lines = if type(model) == "string" then Drawing.partLines(model, most // #body.parts) else {}
		for index, line in lines do
			local mesh = part.skin:FindFirstChild(`Body_{line.mesh}`, true)
			if not mesh or not mesh:IsA("BasePart") then
				continue
			end
			local from, to = toVector(line.from), toVector(line.to)
			local onAt = MechLooks.along(from, to)
			table.insert(items, {
				key = `{line.mesh} {index} {MechLayout.cellKey(part.cell)}`,
				piece = "Thin",
				cell = part.cell,
				at = middle.body:ToObjectSpace(mesh.CFrame) * onAt,
				scale = Vector3.new(1, 1, (to - from).Magnitude / CELL),
				on = mesh,
				onAt = onAt,
			})
		end
	end
	return items
end

-- The lines of Blueprint, and the measurements if the mech is close by.
local function drawingItems(body: Body, middle: Middle, isFull: boolean): { Item }
	local items: { Item } = {}
	for _, line in Drawing.lines(body.cubes, body.slopes, if isFull then Drawing.MOST else Drawing.MOST_LIGHT) do
		table.insert(items, lineItem(line))
	end
	for _, slope in body.slopes do
		local out = toVector(MechLayout.faceOut(slope.face))
		local up, normal = (Vector3.yAxis - out).Unit, (Vector3.yAxis + out).Unit
		table.insert(items, {
			key = `Slant {slope.face} {MechLayout.cellKey(slope.cell)}`,
			piece = "Slant",
			cell = slope.cell,
			at = CFrame.fromMatrix(toVector(MechLayout.cellMiddle(slope.cell)) + normal * OFF, up:Cross(normal), up),
			scale = Vector3.one,
		})
	end
	table.move(partItems(body, middle, isFull), 1, Drawing.MOST_PARTS, #items + 1, items)
	if not isFull then
		return items
	end
	local marks, lines = Drawing.measures(body.cubes, body.taken)
	for _, line in lines do
		table.insert(items, lineItem(line))
	end
	for _, mark in marks do
		local right, up = toVector(mark.right), toVector(mark.up)
		table.insert(items, {
			key = `{mark.piece} {toVector(mark.at)} {right}`,
			piece = mark.piece,
			cell = mark.cell,
			at = CFrame.fromMatrix(toVector(mark.at) + right:Cross(up) * OFF, right, up),
			scale = Vector3.one,
		})
	end
	return items
end

local function itemsOf(id: string, body: Body, middle: Middle, isFull: boolean): { Item }
	return if id == "Blueprint" then drawingItems(body, middle, isFull) else plantItems(body, isFull)
end

-- What a piece hangs on.
local function holderOf(body: Body, item: Item): BasePart?
	return item.on or body.blocks[MechLayout.cellKey(item.cell)]
end

-- Holds a piece on its block, or returns nothing if the piece isn't there.
local function hang(body: Body, middle: Middle, item: Item, templates: Instance, isFull: boolean): BasePart?
	local template = templates:FindFirstChild(item.piece)
	if not template or not template:IsA("BasePart") then
		return nil
	end
	local block = body.blocks[MechLayout.cellKey(item.cell)]
	local part = if item.on and item.onAt
		then join(template, item.on, item.onAt, item.scale)
		else join(template, block, onGrid(middle, block):Inverse() * item.at, item.scale)
	-- Light throws no shadow.
	part.CastShadow = isFull and template.Material ~= Enum.Material.Neon
	return part
end

-- Puts the fine grid on every cube that has none yet. It is a picture that repeats with every cube, so it needs no pieces.
local function addGrid(body: Body, templates: Instance)
	local template = templates:FindFirstChild("Grid")
	if not template or not template:IsA("Texture") then
		return
	end
	for _, cell in body.cubes do
		local block = body.blocks[MechLayout.cellKey(cell)]
		for _, face in if block:FindFirstChild(GRID) then {} else Enum.NormalId:GetEnumItems() do
			local grid = template:Clone()
			grid.Name = GRID
			grid.Face = face
			grid.StudsPerTileU, grid.StudsPerTileV = CELL, CELL
			grid.LocalTransparencyModifier = block.LocalTransparencyModifier
			grid.Parent = block
		end
	end
end

local function removeBands(bands: { Band })
	for _, band in bands do
		band.beam:Destroy()
		band.bottom:Destroy()
		band.top:Destroy()
	end
end

-- One band of light for each wall. They stay off until the light gets there.
local function addBands(body: Body, middle: Middle, templates: Instance): { Band }
	local template = templates:FindFirstChild("Band")
	local bands: { Band } = {}
	if not template or not template:IsA("Beam") then
		return bands
	end
	for _, wall in Drawing.walls(body.cubes, body.slopes, body.taken) do
		local block = body.blocks[MechLayout.cellKey(wall.cell)]
		local low, high, along = toVector(wall.low), toVector(wall.high), toVector(wall.right)
		local up = (high - low).Unit
		local turn = CFrame.fromMatrix(along:Cross(up) * OFF, along, up)
		local home = onGrid(middle, block):Inverse()
		local beam, bottom, top = template:Clone(), Instance.new("Attachment"), Instance.new("Attachment")
		beam.Name, bottom.Name, top.Name = "BlueprintBand", "BlueprintBottom", "BlueprintTop"
		beam.Attachment0, beam.Attachment1 = bottom, top
		beam.Enabled = false
		bottom.Parent, top.Parent, beam.Parent = block, block, block
		table.insert(bands, {
			beam = beam,
			bottom = bottom,
			top = top,
			low = home * (turn + low),
			high = home * (turn + high),
			from = low.Y,
			to = high.Y,
			wide = wall.wide,
		})
	end
	return bands
end

local function removeGlows(glows: { Glow })
	for _, glow in glows do
		glow.at:Destroy()
	end
end

-- One soft glow for each gun, leg or other part that has drawn edges.
local function addGlows(items: { Item }): { Glow }
	local glows: { Glow }, ofPart: { [Instance]: Glow } = {}, {}
	for _, item in items do
		local skin = if item.on then item.on:FindFirstAncestorWhichIsA("Model") else nil
		if not skin then
			continue
		end
		local glow = ofPart[skin]
		if not glow then
			local at, light = Instance.new("Attachment"), Instance.new("ParticleEmitter")
			at.Name = "BlueprintGlow"
			light.Texture, light.Color = SOFT, ColorSequence.new(GLOW)
			light.LightEmission, light.LightInfluence, light.ZOffset = 1, 0, GLOW_NEAR
			light.Size = NumberSequence.new(GLOW_WIDE)
			-- Short ones that fade in and out over each other, so it is one glow that starts and ends softly.
			light.Rate, light.Lifetime, light.Speed = 12, NumberRange.new(0.4), NumberRange.new(0)
			light.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(0.5, 0.75),
				NumberSequenceKeypoint.new(1, 1),
			})
			light.LockedToPart, light.Enabled = true, false
			light.Parent, at.Parent = at, item.on
			glow = { at = at, light = light, edges = {} }
			ofPart[skin] = glow
			table.insert(glows, glow)
		end
		table.insert(glow.edges, item)
	end
	return glows
end

-- Moves each glow to the middle of the edges that the climbing light crosses. Without `height` they are off.
local function glowAt(glows: { Glow }, height: number?)
	for _, glow in glows do
		local sum, count, on = Vector3.zero, 0, nil :: BasePart?
		for _, item in if height then glow.edges else {} do
			local onAt = item.onAt or CFrame.identity
			local rise, long = item.at.LookVector.Y, item.scale.Z * CELL
			-- How far along the edge the light crosses it, from its middle.
			local along = if math.abs(rise) > 0.05 then ((height or 0) - item.at.Y) / rise else math.huge
			if math.abs(along) <= long / 2 and (on == nil or on == item.on) then
				on = item.on
				sum += onAt.Position + onAt.LookVector * along
				count += 1
			end
		end
		glow.light.Enabled = count > 0
		if on and count > 0 then
			glow.at.Parent = on
			glow.at.Position = sum / count
		end
	end
end

-- Shows the band of light where the climbing light crosses each wall. Without `height` it is off.
local function shine(bands: { Band }, height: number?)
	for _, band in bands do
		local long = (band.high.Position - band.low.Position).Magnitude
		local share = if height then (height - band.from) / (band.to - band.from) else -1
		-- It goes out softly before the wall ends, so it never sticks out over it.
		local room = math.min(share, 1 - share) * long
		local isOn = room > 0
		band.beam.Enabled = isOn
		if isOn then
			-- The picture fades along the beam and not across it, so the beam runs up the wall and is as wide as the
			-- wall. Its width goes along the Y of its ends.
			local at = band.low:Lerp(band.high, share) * CFrame.Angles(0, 0, math.pi / 2)
			local half = math.min(BAND / 2, room)
			band.bottom.CFrame = at * CFrame.new(-half, 0, 0)
			band.top.CFrame = at * CFrame.new(half, 0, 0)
			band.beam.Width0, band.beam.Width1 = band.wide, band.wide
			band.beam.Transparency = NumberSequence.new(1 - math.min(1, room / BAND_ENDS))
		end
	end
end

local function removeGrid(mech: Instance)
	for _, block in mech:GetChildren() do
		for _, item in block:GetChildren() do
			if item.Name == GRID then
				item:Destroy()
			end
		end
	end
end

-- What each mech with a Blueprint look looked like when it was whole: the drawing it folds back into.
type Whole = { items: { Item }, root: BasePart }
local wholes: { [Model]: Whole } = setmetatable({}, { __mode = "k" }) :: any

-- Makes the pieces on a mech match what is left of it. Those that can stay aren't touched.
local function dressUp(mech: Model, root: BasePart, now: Shown, templates: Instance)
	local isFull, id = now.strength == "Full", templates.Name
	local middle = middleOf(root)
	local body = read(mech, middle)
	local wanted: { [string]: Item } = {}
	local items = itemsOf(id, body, middle, isFull)
	for _, item in items do
		wanted[item.key] = item
	end
	if id == "Blueprint" then
		wholes[mech] = wholes[mech] or { items = items, root = root }
		addGrid(body, templates)
		removeBands(now.bands)
		removeGlows(now.glows)
		now.bands = if isFull then addBands(body, middle, templates) else {}
		now.glows = if isFull then addGlows(items) else {}
	end
	for key, part in table.clone(now.parts) do
		local item = wanted[key]
		if not item or part.Parent ~= holderOf(body, item) then
			part:Destroy()
			now.parts[key], now.lines[key] = nil, nil
		end
	end
	for key, item in wanted do
		local part = if now.parts[key] then nil else hang(body, middle, item, templates, isFull)
		if part then
			now.parts[key] = part
			if item.piece == "Line" or item.piece == "Thin" then
				local reach = math.abs(item.at.LookVector.Y) * item.scale.Z * CELL / 2
				part.Color = INK
				now.lines[key] = {
					part = part,
					size = part.Size,
					low = item.at.Y - reach,
					high = item.at.Y + reach,
					share = 0,
				}
			end
		end
	end
	now.isOld = false
end

-- Moves the light over the drawing. Without `height` it is off.
local function light(lines: { [string]: Lit }, height: number?)
	for _, line in lines do
		local share = if height then Drawing.lit(line.low, line.high, height) else 0
		if math.abs(share - line.share) > LEAST_CHANGE or (share == 0 and line.share ~= 0) then
			line.share = share
			line.part.Color = INK:Lerp(LIT, share)
			line.part.Size = line.size * Vector3.new(1 + SWELL * share, 1 + SWELL * share, 1)
		end
	end
end

local function climb(mech: Model, now: Shown, passed: number)
	local low, high = mech:GetAttribute("BodyLow"), mech:GetAttribute("BodyHigh")
	if typeof(low) ~= "Vector3" or typeof(high) ~= "Vector3" then
		return
	end
	now.time += passed
	local from, to = low.Y - CLIMB_MORE, high.Y + CLIMB_MORE
	local height = from + (to - from) * (now.time % CLIMB) / CLIMB
	light(now.lines, height)
	shine(now.bands, height)
	glowAt(now.glows, height)
end

-- A cloak hides parts and pictures, not beams or particles, so whatever shines on a cloaked mech goes out here.
local function hush(now: Shown)
	light(now.lines)
	shine(now.bands)
	glowAt(now.glows)
	for _, glow in now.glows do
		glow.light:Clear()
	end
	if now.flies then
		now.flies:Destroy()
		now.flies = nil
	end
end

-- The lines of a drawing on a mech that is whole, counted from the middle of the mech, and where that is.
function MechLooks.drawing(mech: Model): ({ Item }, CFrame)
	local whole = wholes[mech]
	local root = if whole then whole.root else mech.PrimaryPart
	if not root then
		return {}, CFrame.identity
	end
	local middle = middleOf(root)
	local items = if whole then whole.items else itemsOf("Blueprint", read(mech, middle), middle, true)
	return items, root.CFrame
end

-- Dresses a mech that stands still in a window of the shop, and returns what it put on. The blocks are the children of
-- `mech`, counted from the middle of the world.
function MechLooks.dress(mech: Instance, templates: Instance, isFull: boolean): { Item }
	local middle: Middle = { root = CFrame.identity, body = CFrame.identity }
	local body = read(mech, middle)
	local items = itemsOf(templates.Name, body, middle, isFull)
	for _, item in items do
		local part = hang(body, middle, item, templates, isFull)
		if part then
			part.Anchored = true
			part.Color = if item.piece == "Line" or item.piece == "Thin" then INK else part.Color
		end
	end
	if templates.Name == "Blueprint" then
		addGrid(body, templates)
	end
	return items
end

local function remove(mech: Model)
	local now = shown[mech]
	if now then
		shown[mech] = nil
		for _, connection in now.connections do
			connection:Disconnect()
		end
		for _, part in now.parts do
			part:Destroy()
		end
		removeGrid(mech)
		removeBands(now.bands)
		removeGlows(now.glows)
		if now.flies then
			now.flies:Destroy()
		end
	end
end

local function add(mech: Model, strength: Strength): Shown
	local now: Shown = {
		strength = strength,
		parts = {},
		lines = {},
		bands = {},
		glows = {},
		time = 0,
		flies = nil,
		isOld = true,
		connections = {},
	}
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
		-- Plants and drawings stand still, so they also show for players who asked for less motion.
		local strength =
			Detail.wake(MechSize.looksAway(mech, distance), isPhone, false, now and now.strength) :: Strength?
		if now and now.strength ~= strength then
			remove(mech)
		end
		if strength then
			local current = shown[mech] or add(mech, strength)
			if current.isOld then
				dressUp(mech, root, current, templates)
			end
			local isLively = strength == "Full"
				and not GuiService.ReducedMotionEnabled
				and mech:GetAttribute("Cloaked") ~= true
			if templates.Name == "Blueprint" then
				if not isLively then
					light(current.lines)
					shine(current.bands)
					glowAt(current.glows)
				end
			elseif isLively and not current.flies then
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
		end
		-- A mech that just lost blocks can't wait, or its pieces would blink.
		for mech, now in shown do
			local root, templates = mech.PrimaryPart, MechLooks.piecesOf(mech)
			if now.isOld and root and templates then
				dressUp(mech, root, now, templates)
			end
			-- A cloak can't wait for the next look either.
			if mech:GetAttribute("Cloaked") == true then
				hush(now)
			elseif now.strength == "Full" and next(now.lines) and not GuiService.ReducedMotionEnabled then
				climb(mech, now, passed)
			end
		end
	end)
end

return MechLooks
