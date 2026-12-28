--!strict
-- Takes small pieces off the models of distant mechs on this player's device, and puts them back when they come closer.
-- The solid blocks that get hit stay as they are, and so does the player's own mech.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local LegSkin = require(Shared:WaitForChild("LegSkin"))
local LightSkin = require(Shared:WaitForChild("LightSkin"))
local Parts = require(Shared:WaitForChild("Parts"))

local LightSkins = {}

-- Seconds between checks while nothing has to change.
local TICK = 0.1
-- The most time to spend on changes in one frame, in seconds. A whole mech has over a thousand pieces.
local BUDGET = 0.008

-- `scale` is the scale that the model had then. A squeezed drone gets a smaller one.
type Removed = { piece: BasePart, parent: Instance, frame: CFrame, scale: number }

-- What was taken off each block, parents before their children, and how far it is simplified.
local removed: { [BasePart]: { Removed } } = {}
local levels: { [BasePart]: number } = {}

-- How far each mech is simplified, and whether all its parts are. Looking through every block again and again takes
-- longer than everything else here, so a mech that is done stays closed until something is added to it.
type State = { level: number, done: boolean, added: RBXScriptConnection }
local states: { [Model]: State } = {}

local function stateOf(mech: Model): State
	local known = states[mech]
	if known then
		return known
	end
	local state: State = {
		level = 0,
		done = false,
		added = mech.DescendantAdded:Connect(function()
			local now = states[mech]
			if now then
				now.done = false
			end
		end),
	}
	states[mech] = state
	return state
end

local function skinOf(block: BasePart): (Model?, BasePart?)
	local skin = block:FindFirstChild("Skin")
	if skin and skin:IsA("Model") then
		-- Some body parts have no root: their pieces hang on the block.
		return skin, skin.PrimaryPart or block
	end
	return nil, nil
end

-- How low a piece of a foot reaches while the leg stands as its model was made, however it is bent right now.
local function bottomOf(piece: BasePart): number?
	local weld = piece:FindFirstChild("Hold")
	if LegSkin.pieceOf(piece.Name) == "Foot" and weld and weld:IsA("Weld") then
		return weld.C0.Position.Y - piece.Size.Y / 2
	end
	return nil
end

local function trim(block: BasePart, level: number)
	local skin, root = skinOf(block)
	if not skin or not root then
		return
	end
	local detail = skin:FindFirstChild("Detail")
	local pieces: { BasePart } = {}
	local sizes: { LightSkin.Piece } = {}
	for _, item in skin:GetDescendants() do
		-- The root holds the model to its block, so it always stays. It is usually invisible.
		if item:IsA("BasePart") and item ~= root then
			table.insert(pieces, item)
			local volume = item.Size.X * item.Size.Y * item.Size.Z
			local fine = detail ~= nil and item:IsDescendantOf(detail)
			local isNeon = item.Material == Enum.Material.Neon
			table.insert(sizes, { volume = volume, neon = isNeon, fine = fine, bottom = bottomOf(item) })
		end
	end
	local taken: { Removed } = {}
	for index, stays in LightSkin.keep(sizes, level) do
		local piece = pieces[index]
		local parent = piece.Parent
		if not stays and parent then
			local frame = root.CFrame:ToObjectSpace(piece.CFrame)
			table.insert(taken, { piece = piece, parent = parent, frame = frame, scale = skin:GetScale() })
		end
	end
	for _, item in taken do
		item.piece.Parent = nil
	end
	removed[block] = taken
	levels[block] = level
end

local function restore(block: BasePart)
	local taken = removed[block]
	removed[block] = nil
	levels[block] = nil
	local skin, root = skinOf(block)
	if not taken or not skin or not root then
		return
	end
	-- Pieces that were off kept their size, so they come back at the old scale and then change with the rest.
	local scale = skin:GetScale()
	local old = if taken[1] then taken[1].scale else scale
	if old ~= scale then
		skin:ScaleTo(old)
	end
	for _, item in taken do
		-- The mech moved on since, and the welds keep whatever offset a piece comes back with.
		item.piece.CFrame = root.CFrame * item.frame
		-- This fails for a piece that the server destroyed in the meantime.
		pcall(function()
			item.piece.Parent = item.parent
		end)
	end
	if old ~= scale then
		skin:ScaleTo(scale)
	end
end

type Seen = { mech: Model, distance: number }

local function byDistance(mechs: Instance, eye: Vector3): { Seen }
	local seen: { Seen } = {}
	for _, mech in mechs:GetChildren() do
		local root = mech:IsA("Model") and mech.PrimaryPart
		if mech:IsA("Model") and root then
			table.insert(seen, { mech = mech, distance = (root.Position - eye).Magnitude })
		end
	end
	table.sort(seen, function(a: Seen, b: Seen): boolean
		return a.distance < b.distance
	end)
	return seen
end

-- Changes parts of a mech until `stopAt`. Returns whether it ran out of time.
local function update(mech: Model, distance: number, own: string, stopAt: number): boolean
	local state = stateOf(mech)
	local wanted = if mech.Name == own then 0 else LightSkin.level(distance, state.level)
	if state.done and wanted == state.level then
		return false
	end
	state.level, state.done = wanted, false
	for _, block in mech:GetChildren() do
		-- A block without a model has nothing to lose.
		if not block:IsA("BasePart") or not Parts.list[block.Name] or not block:FindFirstChild("Skin") then
			continue
		end
		if wanted ~= (levels[block] or 0) then
			-- Between the two steps, the pieces come back first, so nothing stays off by mistake.
			restore(block)
			if wanted > 0 then
				trim(block, wanted)
			end
			if os.clock() >= stopAt then
				return true
			end
		end
	end
	state.done = true
	return false
end

function LightSkins.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local own = tostring(Players.LocalPlayer.UserId)
	local unfinished = false
	while true do
		-- Without a time, this waits for the next frame.
		task.wait(if unfinished then 0 else TICK)
		unfinished = false
		local stopAt = os.clock() + BUDGET
		-- Parts that broke off or unloaded get all their pieces back, so nothing is lost if they return.
		for block in table.clone(removed) do
			local mech = block.Parent
			if not mech or mech.Parent ~= mechs then
				restore(block)
			end
		end
		for mech, state in table.clone(states) do
			if mech.Parent ~= mechs then
				state.added:Disconnect()
				states[mech] = nil
			end
		end
		local camera = workspace.CurrentCamera
		-- The closest mechs first, because their missing pieces show the most.
		for _, item in if camera then byDistance(mechs, camera.CFrame.Position) else {} do
			if update(item.mech, item.distance, own, stopAt) then
				unfinished = true
				break
			end
		end
	end
end

return LightSkins
