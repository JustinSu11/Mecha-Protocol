--!strict
-- Lets the player see through loose scrap right in front of the camera, while they pilot or watch a mech: pieces of the
-- arena, and parts that broke off a mech. Only on this player's device. See ViewBlock for what counts as in the way.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ViewBlock = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ViewBlock"))

local ClearView = {}

-- How see-through a piece in the way gets, and how many seconds that takes.
local FADED, FADE_TIME = 0.85, 0.2
local CHECK_EVERY = 0.1
-- How often the mech is measured, which loses parts in a fight.
local MEASURE_EVERY = 1
-- Pieces are kept by the square of the map they stand in, so a look only goes through those around the camera.
local CELL = 64
-- Every square gets one number. The map is far less than this many squares wide.
local ROW = 10000
-- A shorter piece can't hide much, and a longer one is a wall or the ground.
local SHORTEST, LONGEST = 12, 160
-- A piece smaller than this share of its distance never covers enough of the screen by itself.
local TINY = 0.18

local cells: { [number]: { [BasePart]: boolean } } = {}
-- The squares of each piece, to take it out again.
local places: { [BasePart]: { number } } = {}
-- The parts that lie loose in the world. Those that broke off a mech have this collision group. See MechHealth.
local BROKEN = "Wrecks"
local loose: { [BasePart]: boolean } = {}
-- For each piece that isn't solid now: how far it is faded, and how see-through each thing in it was before.
-- A piece stays faded for this many seconds after it was last in the way, so it never flickers while the camera moves.
-- `inWay` holds the moment on the clock when that ends.
local STAYS = 0.6
type Fade = { now: number, before: { [BasePart]: number } }
local faded: { [BasePart]: Fade } = {}
local inWay: { [BasePart]: number } = {}
-- Whether the pieces that cover the mech together are in the way now.
local mechHidden = false
-- The mech's box, counted from its root.
local measured: BasePart?, measuredAt = nil, 0
local offCenter, mechSize = Vector3.zero, Vector3.zero

local function measure(root: BasePart)
	local mech = root.Parent
	if root == measured and os.clock() - measuredAt < MEASURE_EVERY or not mech or not mech:IsA("Model") then
		return
	end
	local box, size = mech:GetBoundingBox()
	measured, measuredAt = root, os.clock()
	offCenter, mechSize = box.Position - root.Position, size
end

local function fadeOf(item: BasePart): Fade
	local before = { [item] = item.LocalTransparencyModifier }
	-- A part of a mech holds its model.
	for _, piece in item:GetDescendants() do
		if piece:IsA("BasePart") then
			before[piece] = piece.LocalTransparencyModifier
		end
	end
	return { now = 0, before = before }
end

local function show(fade: Fade)
	for piece, before in fade.before do
		piece.LocalTransparencyModifier = math.max(before, fade.now)
	end
end

local function forget(item: BasePart)
	local fade = faded[item]
	if fade then
		fade.now = 0
		show(fade)
	end
	faded[item], inWay[item] = nil, nil
end

local function squares(middle: Vector3, reach: number): { number }
	local found: { number } = {}
	for x = (middle.X - reach) // CELL, (middle.X + reach) // CELL do
		for z = (middle.Z - reach) // CELL, (middle.Z + reach) // CELL do
			table.insert(found, x * ROW + z)
		end
	end
	return found
end

local function add(item: Instance)
	if not item:IsA("BasePart") or item:IsA("Terrain") or places[item] or item.Transparency > 0.9 then
		return
	end
	-- LiftView opens the way out of a lift.
	if item:FindFirstAncestor("Shafts") then
		return
	end
	local longest = math.max(item.Size.X, item.Size.Y, item.Size.Z)
	if longest < SHORTEST or longest > LONGEST then
		return
	end
	local found = squares(item.Position, item.Size.Magnitude / 2)
	places[item] = found
	for _, square in found do
		local cell = cells[square] or {}
		cells[square] = cell
		cell[item] = true
	end
end

local function remove(item: Instance)
	local found = if item:IsA("BasePart") then places[item] else nil
	if not found or not item:IsA("BasePart") then
		return
	end
	for _, square in found do
		local cell = cells[square]
		if cell then
			cell[item] = nil
			if next(cell) == nil then
				cells[square] = nil
			end
		end
	end
	places[item] = nil
	forget(item)
end

-- Finds the pieces between the camera and the mech.
local function look(camera: Camera, mech: BasePart)
	local eye, ahead, screen = camera.CFrame.Position, camera.CFrame.LookVector, camera.ViewportSize
	local within = math.min(ViewBlock.NEAR, (mech.Position - eye).Magnitude)
	measure(mech)
	local lines = ViewBlock.lines(camera.CFrame, mech.Position + offCenter, mechSize)
	-- The lines to the mech that are blocked, and the pieces that block them.
	local blocked: { [number]: boolean } = {}
	local blockers: { BasePart } = {}
	local now: { [BasePart]: boolean } = {}
	local function check(item: BasePart)
		local offset, reach = item.Position - eye, item.Size.Magnitude / 2
		local far = offset.Magnitude
		if now[item] ~= nil or far >= within + reach or offset:Dot(ahead) <= -reach then
			return
		end
		now[item] = false
		local covers = ViewBlock.blocked(eye, lines, within, item.CFrame, item.Size)
		if #covers > 0 then
			table.insert(blockers, item)
			for _, line in covers do
				blocked[line] = true
			end
		end
		if reach <= TINY * far then
			return
		end
		local share, isMiddle = ViewBlock.share(
			camera.CFrame,
			camera.FieldOfView,
			screen.X / math.max(screen.Y, 1),
			within,
			item.CFrame,
			item.Size
		)
		now[item] = ViewBlock.hides(share, isMiddle, inWay[item] ~= nil)
	end
	for _, square in squares(eye, within) do
		for item in cells[square] or {} do
			check(item)
		end
	end
	for item in loose do
		if item.CollisionGroup == BROKEN then
			check(item)
		end
	end
	local covered = 0
	for _ in blocked do
		covered += 1
	end
	mechHidden = ViewBlock.hidesMech(covered / #lines, mechHidden)
	if mechHidden then
		for _, item in blockers do
			now[item] = true
		end
	end
	local clock = os.clock()
	for item, isInWay in now do
		if isInWay then
			inWay[item] = clock + STAYS
			faded[item] = faded[item] or fadeOf(item)
		end
	end
	for item, ends in inWay do
		if clock >= ends then
			inWay[item] = nil
		end
	end
end

function ClearView.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge))
	local arena = assert(yard:WaitForChild("Arena", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	arena.DescendantAdded:Connect(add)
	arena.DescendantRemoving:Connect(remove)
	for _, item in arena:GetDescendants() do
		add(item)
	end
	workspace.ChildAdded:Connect(function(item: Instance)
		if item:IsA("BasePart") and not item:IsA("Terrain") then
			loose[item] = true
		end
	end)
	workspace.ChildRemoved:Connect(function(item: Instance)
		if item:IsA("BasePart") and loose[item] then
			loose[item] = nil
			forget(item)
		end
	end)
	local lookedAt = 0
	RunService.PreRender:Connect(function(step: number)
		local camera = workspace.CurrentCamera
		local mech = camera and camera.CameraSubject
		if camera and mech and mech:IsA("BasePart") and mech:IsDescendantOf(mechs) then
			if os.clock() - lookedAt >= CHECK_EVERY then
				lookedAt = os.clock()
				look(camera, mech)
			end
		else
			table.clear(inWay)
		end
		local change = step / FADE_TIME * FADED
		for item, fade in faded do
			fade.now = if inWay[item] then math.min(fade.now + change, FADED) else math.max(fade.now - change, 0)
			show(fade)
			if fade.now == 0 then
				faded[item] = nil
			end
		end
	end)
end

return ClearView
