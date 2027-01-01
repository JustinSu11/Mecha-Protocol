--!strict
-- The builder's workshop floor: the mech being built, the see-through part about to be added, the marks that guide
-- the player, and the camera that flies around it all. It only exists on this player's device.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Auras = require(Shared:WaitForChild("Auras"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local BuilderLayout = require(Shared:WaitForChild("BuilderLayout"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local MechSize = require(Shared:WaitForChild("MechSize"))
local Paint = require(Shared:WaitForChild("Paint"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local PartAuras = require(script.Parent:WaitForChild("PartAuras"))
local ShowpiecePlayer = require(script.Parent:WaitForChild("ShowpiecePlayer"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local BuilderStage = {}

-- High above the map, where nothing else is.
local ORIGIN = Vector3.new(0, 9000, 0)
-- Phones stop drawing a big mech from as far away as it takes to see all of it. There everything on the stage is this
-- much smaller and the camera that much closer, which looks the same. Only the stage knows: it gets and gives full studs.
local SCALE = if UserInputService.TouchEnabled then 1 / 8 else 1
local BORROWED = Color3.fromRGB(150, 150, 155)
-- Parts that nothing joins to the rest of the mech.
local LOOSE = Color3.fromRGB(230, 60, 45)
local SNAP = Color3.fromRGB(90, 230, 255)
-- What the biggest mech sticks out to each side past the 120 studs that these distances were chosen for.
local MORE = MechSize.past(MechLayout.MAX_SIZE)
-- An even number of squares, so a line runs through the middle.
local FLOOR = 480 + MORE // 10 * 20
-- A plain bay around the stage hides the sky, so a mech stands out against the same gray whatever the weather is. The
-- camera never gets as far out as its walls. Roblox cuts a part off at 2,048 studs, so a larger bay has gaps at its edges.
-- On phones the stage is smaller, so the bay can be larger there, and a big mech needs the camera farther out.
local BAY, WALL = if SCALE < 1 then 8192 else 2048, 4
local BAY_COLOR = Color3.fromRGB(128, 136, 150)
-- The floor's lines are this far apart, in studs: one grid cell, the size of a cube.
local SQUARE = MechLayout.CELL
local NEAREST, FURTHEST = 60, 520 + 2 * MORE
-- How far the camera's target may wander from the middle of the grid, in studs.
local ROAM = 160 + MORE
-- How fast the camera flies while it looks through the crosshair, in studs a second.
local FLY_SPEED = 140
-- How close to the floor the player's eyes can get, in studs.
local LOWEST_EYE = 1.5

-- What the pointer is on: a placed part, or the mark of a free snap. `point` is where, measured from the middle of the grid.
-- `normal` is which way the side that was hit faces.
export type Hit = { index: number?, parent: number?, snap: number?, point: MechLayout.Vec, normal: MechLayout.Vec }
-- A part shown before it is added. It turns red when it can't go there.
export type Ghost = { spot: MechLayout.Spot, ok: boolean }
export type Mark = { parent: number, snap: number, point: MechLayout.Vec }
export type Stage = {
	show: (
		build: BuildRules.Build,
		spots: { MechLayout.Spot },
		borrowed: { [number]: boolean },
		loose: { [number]: boolean }
	) -> (),
	mark: (marks: { Mark }) -> (),
	ghosts: (id: string?, ghosts: { Ghost }) -> (),
	glow: (indices: { number }, color: Color3) -> (),
	mirror: (shown: boolean, x: number) -> (),
	leaveRoom: (under: number) -> (),
	cast: (at: Vector2) -> Hit?,
	turn: (x: number, y: number) -> (),
	zoom: (steps: number) -> (),
	reach: () -> number,
	setReach: (distance: number) -> (),
	fly: (right: number, up: number, forward: number, seconds: number) -> (),
	look: (on: boolean) -> (),
	center: () -> (),
	frame: (free: BuilderLayout.Rect) -> (),
	hold: () -> (),
	save: () -> View,
	restore: (view: View) -> (),
	destroy: () -> (),
}

-- A placed part on the stage. `tried` is whether it was offered an aura when it was made.
type Placed = { block: BasePart, tried: boolean, hasAura: boolean }
-- Where the camera is, to come back to it. `eye` is set while it looks through the crosshair.
export type View = { yaw: number, pitch: number, distance: number, focus: Vector3, eye: Vector3? }

-- `turn` is which way it was turned when it was made.
type Shown = {
	id: string,
	turn: CFrame,
	block: BasePart,
	pieces: { BasePart },
	offsets: { CFrame },
	colors: { Color3 },
	ok: boolean,
}

local function toVector(v: MechLayout.Vec): Vector3
	return Vector3.new(v.x, v.y, v.z)
end

-- Everything but its aura that a placed part's look comes from. Its place in the build is not part of it, because
-- that moves when another part is added or taken off.
local function lookOf(part: BuildRules.Placed, spot: MechLayout.Spot, state: string): string
	local words = { part.id, state, tostring(part.finish), table.concat(part.paint or {}, " ") }
	for _, v in { spot.position, spot.right, spot.up, spot.back } do
		table.insert(words, `{v.x} {v.y} {v.z}`)
	end
	return table.concat(words, ",")
end

-- Where something this far from the middle of the grid is on the stage.
local function onStage(from: Vector3): Vector3
	return ORIGIN + from * SCALE
end

local function frameOf(spot: MechLayout.Spot): CFrame
	local frame = PartBlock.frame(spot)
	return frame.Rotation + onStage(frame.Position)
end

-- Makes a part at the stage's size. It shrinks around its own middle, so it stays at `frame`. `burns` puts its aura on it.
-- Also returns whether it has one.
local function makeBlock(
	id: string,
	index: number,
	frame: CFrame,
	coat: Paint.Coat?,
	finish: number?,
	burns: boolean?
): (BasePart, boolean)
	local block = PartBlock.create(id, index, frame, coat, finish)
	local isLight = SCALE ~= 1 or GuiService.ReducedMotionEnabled
	local hasAura = burns == true and (ShowpiecePlayer.dress(block, isLight) or PartAuras.dress(block, isLight))
	if SCALE ~= 1 then
		local holder = Instance.new("Model")
		block.Parent = holder
		holder.PrimaryPart = block
		holder:ScaleTo(SCALE)
		block.Parent = nil
		holder:Destroy()
	end
	return block, hasAura
end

local function piecesOf(block: BasePart): { BasePart }
	local pieces = { block }
	for _, item in block:GetDescendants() do
		if item:IsA("BasePart") then
			table.insert(pieces, item)
		end
	end
	return pieces
end

-- A dark floor with a grid, so the mech has something to stand on and sizes are easy to judge.
local function makeFloor(parent: Instance): BasePart
	local floor = Instance.new("Part")
	floor.Name = "Floor"
	floor.Size = Vector3.new(FLOOR, 1, FLOOR) * SCALE
	floor.Anchored = true
	floor.CanCollide = false
	floor.CanQuery = false
	floor.CanTouch = false
	floor.Material = Enum.Material.Metal
	floor.Color = Color3.fromRGB(34, 36, 40)
	local grid = Instance.new("SurfaceGui")
	grid.Face = Enum.NormalId.Top
	grid.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	grid.CanvasSize = Vector2.new(FLOOR * 2, FLOOR * 2)
	grid.LightInfluence = 0
	grid.Parent = floor
	local lines = FLOOR // SQUARE
	for line = 0, lines do
		-- The lines through the middle are the mech's center, and the one the mirror uses.
		local isMiddle = line == lines // 2
		for _, isAcross in { true, false } do
			local mark = Instance.new("Frame")
			mark.BorderSizePixel = 0
			mark.BackgroundColor3 = if isMiddle then Ui.colors.head else Ui.colors.line
			mark.BackgroundTransparency = if isMiddle then 0.2 else 0.55
			mark.AnchorPoint = Vector2.new(0.5, 0.5)
			local thickness = if isMiddle then 4 else 2
			mark.Size = if isAcross then UDim2.new(1, 0, 0, thickness) else UDim2.new(0, thickness, 1, 0)
			mark.Position = if isAcross then UDim2.fromScale(0.5, line / lines) else UDim2.fromScale(line / lines, 0.5)
			mark.Parent = grid
		end
	end
	floor.Parent = parent
	return floor
end

-- The walls, floor and ceiling around the stage. They let the light through, because they cast no shadow.
local function makeBay(parent: Instance)
	for _, way in { Vector3.xAxis, Vector3.yAxis, Vector3.zAxis } do
		for _, side in { -1, 1 } do
			local plate = Instance.new("Part")
			plate.Name = "Bay"
			plate.Size = (Vector3.one * BAY - way * (BAY - WALL)) * SCALE
			plate.Position = onStage(way * side * BAY / 2)
			plate.Anchored = true
			plate.CanCollide = false
			plate.CanQuery = false
			plate.CanTouch = false
			plate.CastShadow = false
			plate.Material = Enum.Material.SmoothPlastic
			plate.Color = BAY_COLOR
			plate.Parent = parent
		end
	end
end

-- The camera starts behind the mech, on its right side or with `fromLeft` on its left.
function BuilderStage.new(camera: Camera, fromLeft: boolean): Stage
	local root = Instance.new("Model")
	root.Name = "BuilderStage"
	-- Only the placed parts and the snap marks can be pointed at.
	local blocks = Instance.new("Folder")
	blocks.Name = "Parts"
	blocks.Parent = root
	local marks = Instance.new("Folder")
	marks.Name = "Snaps"
	marks.Parent = root
	local extras = Instance.new("Folder")
	extras.Name = "Guides"
	extras.Parent = root
	local floor = makeFloor(extras)
	makeBay(extras)
	local wall = Instance.new("Part")
	wall.Name = "Mirror"
	wall.Anchored = true
	wall.CanCollide = false
	wall.CanQuery = false
	wall.CanTouch = false
	wall.CastShadow = false
	wall.Material = Enum.Material.Neon
	wall.Color = Ui.colors.head
	wall.Transparency = 0.86
	root.Parent = workspace

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { blocks, marks }

	local placed: { BasePart } = {}
	-- The blocks on the stage by their look, so that a change only makes the parts that look new.
	local made: { [string]: { Placed } } = {}
	-- Parts that were offered an aura and have none, so it makes no difference whether they are offered one again.
	local plain: { [string]: boolean } = {}
	local shownBuild: BuildRules.Build? = nil
	local low, high = Vector3.zero, Vector3.zero
	-- The underside of the lowest block that holds others, and how much room the floor leaves below it, in studs.
	local base, under = 0, 0
	local mirrorShown = false
	local mirrorX = 0
	local shownGhosts: { Shown } = {}
	local glows: { Highlight } = {}

	local yaw, pitch, distance = math.rad(if fromLeft then -55 else 35), math.rad(-15), 220
	local focus = Vector3.zero
	local room: BuilderLayout.Rect = { x = 0, y = 0, w = camera.ViewportSize.X, h = camera.ViewportSize.Y }
	-- Until the player moves the camera, it steps back when the mech outgrows the view. `framed` is the size it fits.
	local follows, framed = true, 0

	-- Phones draw more than `ViewportSize` says, so this measures where things really end up on the screen.
	local function seen(): BuilderLayout.Frame
		local middle = camera:WorldToScreenPoint(camera.CFrame * Vector3.new(0, 0, -100))
		local above = camera:WorldToScreenPoint(camera.CFrame * Vector3.new(0, 50, -100))
		return BuilderLayout.frame(room, middle.X, middle.Y, math.max(2 * (middle.Y - above.Y), 1))
	end

	-- The view when the camera was last placed. After a phone is turned, this still says how the mech filled it before.
	local view = seen()

	-- Where the camera is while it looks through the crosshair, measured from the middle of the grid. Missing while it circles the mech.
	local eye: Vector3? = nil
	-- Where `aim` last put the camera.
	local aimed = camera.CFrame

	-- How high the floor is. It lies under the mech, and lower while the player holds a part that goes under it.
	local function ground(): number
		return math.min(low.Y, base - under)
	end

	-- Circling the mech, the camera also goes under it, to build from below. From there the floor would hide everything.
	local function clearFloor()
		local top = onStage(Vector3.new(0, ground(), 0)).Y
		floor.Transparency = if camera.CFrame.Position.Y < top then 1 else 0
	end

	local function aim()
		local at = eye
		if at then
			-- Robocraft's garage: the camera is the builder's own eyes, and it turns where the mouse goes.
			camera.CFrame = CFrame.new(onStage(at)) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)
			camera.Focus = camera.CFrame
			aimed = camera.CFrame
			clearFloor()
			return
		end
		local frame = seen()
		view = frame
		local studs = distance / frame.focal
		-- Moving the camera left puts the mech on the right of the screen.
		-- Phones also leave out things far from the focus.
		camera.Focus = CFrame.new(onStage(focus))
		camera.CFrame = camera.Focus
			* CFrame.Angles(0, yaw, 0)
			* CFrame.Angles(pitch, 0, 0)
			* CFrame.new(Vector3.new(-frame.right * studs, frame.down * studs, distance) * SCALE)
		aimed = camera.CFrame
		clearFloor()
	end

	-- From how far the whole mech fits between the panels, whichever way it is turned.
	local function fitting(frame: BuilderLayout.Frame): number
		local size = high - low
		local needed = BuilderLayout.distance(size.Magnitude / 2, frame)
		return math.max(math.max(size.X, size.Y, size.Z) * 1.7 + 50, needed, NEAREST)
	end

	-- A big mech on a small phone may need more than the usual limit. The camera never goes through the walls of the bay.
	local function within(wanted: number): number
		local frame = seen()
		local furthest = math.max(FURTHEST, fitting(frame))
		local aside = Vector3.new(frame.right / frame.focal, frame.down / frame.focal, 1).Magnitude
		local limit = math.min(furthest, (BAY / 2 - 10 - focus.Magnitude) / aside)
		-- A player who flew far out and then opened the part list looks at a point near the walls. The view stays then.
		return if limit < NEAREST then distance else math.clamp(wanted, NEAREST, limit)
	end

	local function placeGuides()
		local bottom = ground()
		floor.CFrame = CFrame.new(onStage(Vector3.new(0, bottom - 0.5, 0)))
		clearFloor()
		local tall, long = high.Y - bottom + 40, math.max(high.Z, -low.Z) * 2 + 60
		wall.Size = Vector3.new(0.4, tall, long) * SCALE
		wall.CFrame = CFrame.new(onStage(Vector3.new(mirrorX, bottom + tall / 2, 0)))
		wall.Parent = if mirrorShown then extras else nil
		-- Taking off the lowest part brings the floor up, past a player who looks at the mech from below.
		if eye and eye.Y < bottom + LOWEST_EYE then
			eye = Vector3.new(eye.X, bottom + LOWEST_EYE, eye.Z)
			aim()
		end
	end

	local stage = {} :: Stage

	-- Draws the mech. Parts the player doesn't own, from a copied build, are gray and see-through. Loose ones are red.
	function stage.show(
		build: BuildRules.Build,
		spots: { MechLayout.Spot },
		borrowed: { [number]: boolean },
		loose: { [number]: boolean }
	)
		-- This runs for the same build too, because a gray part turns into the player's own when they get it.
		local old = made
		made = {}
		table.clear(placed)
		-- As many auras as the mech shows in a fight, so the player sees the color they pick for the effects.
		local left = if SCALE == 1 then Auras.MOST_ON_MECH else Auras.MOST_ON_MECH_LIGHT
		for index, spot in spots do
			local part = build[index]
			local burns = left > 0 and not borrowed[index] and not loose[index] and not plain[part.id]
			local state = if loose[index] then "loose" elseif borrowed[index] then "borrowed" else ""
			local look = lookOf(part, spot, state)
			local shown: Placed? = nil
			for at, have in old[look] or {} do
				if if burns then have.tried else not have.hasAura then
					shown = table.remove(old[look], at)
					break
				end
			end
			if shown then
				shown.block:SetAttribute("Index", index)
			else
				local block, hasAura = makeBlock(part.id, index, frameOf(spot), part.paint, part.finish, burns)
				block.Anchored = true
				block.CanCollide = false
				if state ~= "" then
					local color = if loose[index] then LOOSE else BORROWED
					for _, piece in piecesOf(block) do
						if piece.Transparency < 1 then
							piece.Color, piece.Material, piece.Transparency = color, Enum.Material.SmoothPlastic, 0.6
						end
					end
				end
				block.Parent = blocks
				shown = { block = block, tried = burns, hasAura = hasAura }
				if burns and not hasAura then
					plain[part.id] = true
				end
			end
			local kept = shown :: Placed
			left -= if kept.hasAura then 1 else 0
			placed[index] = kept.block
			made[look] = made[look] or {}
			table.insert(made[look], kept)
		end
		for _, gone in old do
			for _, shown in gone do
				shown.block:Destroy()
			end
		end
		if build == shownBuild then
			return
		end
		shownBuild = build
		local from, to = MechLayout.bounds(build, spots)
		low, high = toVector(from), toVector(to)
		base = math.huge
		for index, spot in spots do
			if MechLayout.holds(build[index].id) then
				base = math.min(base, (MechLayout.bounds({ build[index] }, { spot })).y)
			end
		end
		placeGuides()
		local furthest = (low - focus):Abs():Max((high - focus):Abs())
		if follows and furthest.Magnitude > framed + 0.5 then
			stage.center()
		end
	end

	-- Shows a small light on every free snap, so the player sees where parts can go.
	function stage.mark(wanted: { Mark })
		marks:ClearAllChildren()
		for _, mark in wanted do
			local ball = Instance.new("Part")
			ball.Shape = Enum.PartType.Ball
			ball.Size = Vector3.one * 4 * SCALE
			ball.Position = onStage(toVector(mark.point))
			ball.Anchored = true
			ball.CanCollide = false
			ball.CanTouch = false
			ball.CastShadow = false
			ball.Material = Enum.Material.Neon
			ball.Color = SNAP
			ball.Transparency = 0.25
			ball:SetAttribute("Parent", mark.parent)
			ball:SetAttribute("Snap", mark.snap)
			ball.Parent = marks
		end
	end

	local function makeGhost(id: string, frame: CFrame): Shown
		local block = makeBlock(id, 0, frame)
		local pieces = piecesOf(block)
		local offsets: { CFrame } = {}
		local colors: { Color3 } = {}
		-- Every piece is moved by hand, so the ghost follows the pointer without waiting for physics.
		for _, item in block:GetDescendants() do
			if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
				item:Destroy()
			end
		end
		for at, piece in pieces do
			offsets[at] = block.CFrame:ToObjectSpace(piece.CFrame)
			colors[at] = piece.Color
			piece.Anchored = true
			piece.CanCollide = false
			piece.CanQuery = false
			piece.CanTouch = false
			piece.CastShadow = false
			if piece.Transparency < 1 then
				piece.Transparency = 0.45
			end
		end
		local outline = Instance.new("Highlight")
		outline.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
		outline.FillTransparency = 0.75
		outline.Parent = block
		return {
			id = id,
			turn = frame.Rotation,
			block = block,
			pieces = pieces,
			offsets = offsets,
			colors = colors,
			ok = true,
		}
	end

	local function tintGhost(ghost: Shown, ok: boolean)
		ghost.ok = ok
		local outline = ghost.block:FindFirstChildOfClass("Highlight")
		if outline then
			outline.FillColor = if ok then Ui.colors.good else Ui.colors.bad
			outline.OutlineColor = if ok then Ui.colors.good else Ui.colors.bad
		end
		for at, piece in ghost.pieces do
			piece.Color = if ok then ghost.colors[at] else Ui.colors.bad
		end
	end

	-- Shows the part about to be added, and its mirror image if there is one. No ID hides them.
	function stage.ghosts(id: string?, wanted: { Ghost })
		for at = #shownGhosts, 1, -1 do
			local ghost = shownGhosts[at]
			if ghost.id ~= id or at > #wanted then
				ghost.block:Destroy()
				table.remove(shownGhosts, at)
			end
		end
		if not id then
			return
		end
		for at, want in wanted do
			local ghost = shownGhosts[at]
			local ghostFrame = frameOf(want.spot)
			-- Turned another way, a part can look different, such as a gun on the left, which shows its mirror image.
			if not ghost or ghost.turn ~= ghostFrame.Rotation then
				if ghost then
					ghost.block:Destroy()
				end
				ghost = makeGhost(id, ghostFrame)
				shownGhosts[at] = ghost
				tintGhost(ghost, want.ok)
				ghost.block.Parent = extras
			elseif ghost.ok ~= want.ok then
				tintGhost(ghost, want.ok)
			end
			local frames: { CFrame } = {}
			for piece, offset in ghost.offsets do
				frames[piece] = ghostFrame * offset
			end
			workspace:BulkMoveTo(ghost.pieces, frames, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end

	-- Outlines placed parts, such as the one a click would remove.
	function stage.glow(indices: { number }, color: Color3)
		for at = 1, math.max(#indices, #glows) do
			local block = if indices[at] then placed[indices[at]] else nil
			local glow = glows[at]
			if block and not glow then
				glow = Instance.new("Highlight")
				glow.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
				glow.FillTransparency = 0.7
				glow.Parent = extras
				glows[at] = glow
			end
			if glow then
				glow.Adornee = block
				glow.Enabled = block ~= nil
				glow.FillColor, glow.OutlineColor = color, color
			end
		end
	end

	-- A thin wall where the mirror runs, `x` studs right of the middle of the grid, while the mirror is on.
	function stage.mirror(shown: boolean, x: number)
		mirrorShown, mirrorX = shown, x
		placeGuides()
	end

	-- Puts the floor this many studs under the lowest block, so the player sees a part that goes there, and can look at the
	-- underside. Not when the mech already reaches lower. It never comes up past a player who is still down there.
	function stage.leaveRoom(studs: number)
		-- With the part list out there is no eye, but the view stays where it was.
		local at = eye or (camera.CFrame.Position - ORIGIN) / SCALE
		local isAbove = at.Y >= math.min(low.Y, base - studs) + LOWEST_EYE
		if studs ~= under and (studs > under or isAbove) then
			under = studs
			placeGuides()
		end
	end

	-- `at` is a place on the screen, measured the way the camera does: from the very top, top bar included.
	function stage.cast(at: Vector2): Hit?
		local ray = camera:ViewportPointToRay(at.X, at.Y)
		local hit = workspace:Raycast(ray.Origin, ray.Direction * 3000, params)
		if not hit then
			return nil
		end
		local index = hit.Instance:GetAttribute("Index")
		local parent, snap = hit.Instance:GetAttribute("Parent"), hit.Instance:GetAttribute("Snap")
		local point = (hit.Position - ORIGIN) / SCALE
		return {
			index = if typeof(index) == "number" then index else nil,
			parent = if typeof(parent) == "number" then parent else nil,
			snap = if typeof(snap) == "number" then snap else nil,
			point = { x = point.X, y = point.Y, z = point.Z },
			normal = { x = hit.Normal.X, y = hit.Normal.Y, z = hit.Normal.Z },
		}
	end

	-- Swings the camera around its target, by pixels dragged.
	function stage.turn(x: number, y: number)
		yaw -= x * 0.008
		pitch = math.clamp(pitch - y * 0.008, -1.4, 1.4)
		aim()
	end

	function stage.zoom(steps: number)
		follows = false
		distance = within(distance - steps * 20)
		aim()
	end

	function stage.reach(): number
		return distance
	end

	function stage.setReach(wanted: number)
		follows = false
		distance = within(wanted)
		aim()
	end

	-- Moves the camera's target, as seen from the camera: 1 is full speed. Further out it moves faster.
	-- Looking through the crosshair, it moves the camera itself: forward is where it looks, up is always straight up.
	function stage.fly(right: number, up: number, forward: number, seconds: number)
		follows = false
		local at = eye
		if at then
			local facing = CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)
			local step = (facing * Vector3.new(right, 0, -forward) + Vector3.new(0, up, 0)) * FLY_SPEED * seconds
			local moved = at + step
			local reach = ROAM + FURTHEST
			eye = Vector3.new(
				math.clamp(moved.X, -reach, reach),
				math.clamp(moved.Y, ground() + LOWEST_EYE, reach),
				math.clamp(moved.Z, -reach, reach)
			)
			aim()
			return
		end
		local step = CFrame.Angles(0, yaw, 0) * Vector3.new(right, up, -forward) * distance * 0.9 * seconds
		local moved = focus + step
		focus = Vector3.new(
			math.clamp(moved.X, -ROAM, ROAM),
			math.clamp(moved.Y, -ROAM, ROAM),
			math.clamp(moved.Z, -ROAM, ROAM)
		)
		distance = within(distance)
		aim()
	end

	-- Switches between looking through the crosshair and circling the mech, without moving the view.
	function stage.look(on: boolean)
		if on == (eye ~= nil) then
			return
		end
		if on then
			-- The eyes start where the camera is, so it has to be on the stage. The builder asks before it has taken it.
			stage.hold()
			-- From here the player steers, so a growing mech doesn't pull the camera back.
			follows = false
			eye = (camera.CFrame.Position - ORIGIN) / SCALE
		else
			local at = eye :: Vector3
			eye = nil
			follows = false
			local facing = CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)
			focus = at + facing.LookVector * distance
		end
		aim()
	end

	-- Looks at the whole mech again.
	function stage.center()
		local looking = eye ~= nil
		eye = nil
		follows, framed = true, (high - low).Magnitude / 2
		focus = (low + high) / 2
		distance = fitting(seen())
		aim()
		if looking then
			stage.look(true)
		end
	end

	-- The room the panels leave, as a place on the screen. The mech keeps filling as much of it as it did before.
	function stage.frame(free: BuilderLayout.Rect)
		local before = fitting(view)
		room = free
		distance = within(distance * fitting(seen()) / before)
		aim()
	end

	-- Takes the camera back if anything else moved it. On the way back from a test drive the mech leaves the yard as the
	-- builder opens, and the view it left behind kept the camera at the dock.
	function stage.hold()
		if camera.CameraType ~= Enum.CameraType.Scriptable or camera.CFrame ~= aimed then
			camera.CameraType = Enum.CameraType.Scriptable
			aim()
		end
	end

	function stage.save(): View
		return { yaw = yaw, pitch = pitch, distance = distance, focus = focus, eye = eye }
	end

	function stage.restore(saved: View)
		yaw, pitch, distance, focus, eye = saved.yaw, saved.pitch, saved.distance, saved.focus, saved.eye
		follows = false
		aim()
	end

	function stage.destroy()
		root:Destroy()
		wall:Destroy()
	end

	return stage
end

return BuilderStage
