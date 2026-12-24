--!strict
-- Lets the player see through a loose piece of the arena that stands right in front of the camera, while they pilot or
-- watch a mech. Only on this player's device. See ViewBlock for what counts as in the way.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ViewBlock = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ViewBlock"))

local ClearView = {}

-- How see-through a piece in the way gets, and how many seconds that takes.
local FADED, FADE_TIME = 0.85, 0.2
local CHECK_EVERY = 0.1
-- Pieces are kept by the square of the map they stand in, so a look only goes through those around the camera.
local CELL = 64
-- Every square gets one number. The map is far less than this many squares wide.
local ROW = 10000
-- A shorter piece can't hide much, and a longer one is a wall or the ground.
local SHORTEST, LONGEST = 12, 160
-- A piece smaller than this share of its distance never covers enough of the screen to look at it closely.
local TINY = 0.18

local cells: { [number]: { [BasePart]: boolean } } = {}
-- The squares of each piece, to take it out again.
local places: { [BasePart]: { number } } = {}
-- How see-through each piece is now, for those that aren't solid, and which ones are in the way.
local faded: { [BasePart]: number } = {}
local inWay: { [BasePart]: boolean } = {}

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
	if faded[item] then
		item.LocalTransparencyModifier = 0
	end
	places[item], faded[item], inWay[item] = nil, nil, nil
end

-- Finds the pieces between the camera and the mech.
local function look(camera: Camera, mech: BasePart)
	local eye, ahead, screen = camera.CFrame.Position, camera.CFrame.LookVector, camera.ViewportSize
	local within = math.min(ViewBlock.NEAR, (mech.Position - eye).Magnitude)
	local now: { [BasePart]: boolean } = {}
	for _, square in squares(eye, within) do
		for item in cells[square] or {} do
			local offset, reach = item.Position - eye, item.Size.Magnitude / 2
			local far = offset.Magnitude
			if now[item] == nil and far < within + reach and reach > TINY * far and offset:Dot(ahead) > -reach then
				local share, isMiddle = ViewBlock.share(
					camera.CFrame,
					camera.FieldOfView,
					screen.X / math.max(screen.Y, 1),
					within,
					item.CFrame,
					item.Size
				)
				now[item] = ViewBlock.hides(share, isMiddle, inWay[item] == true)
			end
		end
	end
	table.clear(inWay)
	for item, isInWay in now do
		if isInWay then
			inWay[item] = true
			faded[item] = faded[item] or 0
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
		for item, now in faded do
			local change = step / FADE_TIME * FADED
			local after = if inWay[item] then math.min(now + change, FADED) else math.max(now - change, 0)
			item.LocalTransparencyModifier = after
			faded[item] = if after > 0 then after else nil
		end
	end)
end

return ClearView
