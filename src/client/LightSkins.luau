--!strict
-- Takes small pieces off the models of distant mechs on this player's device, and puts them back when they come closer.
-- The solid blocks that get hit stay as they are, and so does the player's own mech.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local LightSkin = require(Shared:WaitForChild("LightSkin"))
local Parts = require(Shared:WaitForChild("Parts"))

local LightSkins = {}

-- Seconds between checks. Only one mech changes in each, because a whole one has over a thousand pieces.
local TICK = 0.1

type Removed = { piece: BasePart, parent: Instance, frame: CFrame }

-- What was taken off each block, parents before their children.
local removed: { [BasePart]: { Removed } } = {}

local function skinOf(block: BasePart): (Model?, BasePart?)
	local skin = block:FindFirstChild("Skin")
	if skin and skin:IsA("Model") then
		return skin, skin.PrimaryPart
	end
	return nil, nil
end

local function trim(block: BasePart)
	local skin, root = skinOf(block)
	if not skin or not root then
		return
	end
	local pieces: { BasePart } = {}
	local sizes: { LightSkin.Piece } = {}
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") then
			table.insert(pieces, item)
			local volume = item.Size.X * item.Size.Y * item.Size.Z
			table.insert(sizes, { volume = volume, neon = item.Material == Enum.Material.Neon })
		end
	end
	local taken: { Removed } = {}
	for index, stays in LightSkin.keep(sizes) do
		local piece = pieces[index]
		local parent = piece.Parent
		-- The root holds the model to its block.
		if not stays and piece ~= root and parent then
			table.insert(taken, { piece = piece, parent = parent, frame = root.CFrame:ToObjectSpace(piece.CFrame) })
		end
	end
	for _, item in taken do
		item.piece.Parent = nil
	end
	removed[block] = taken
end

local function restore(block: BasePart)
	local taken = removed[block]
	removed[block] = nil
	local _, root = skinOf(block)
	if not taken or not root then
		return
	end
	for _, item in taken do
		-- The mech moved on since, and the welds keep whatever offset a piece comes back with.
		item.piece.CFrame = root.CFrame * item.frame
		-- This fails for a piece that the server destroyed in the meantime.
		pcall(function()
			item.piece.Parent = item.parent
		end)
	end
end

-- Returns whether anything had to change.
local function update(mech: Model, eye: Vector3, own: string): boolean
	local root = mech.PrimaryPart
	if not root then
		return false
	end
	local distance = (root.Position - eye).Magnitude
	local changed = false
	for _, block in mech:GetChildren() do
		if not block:IsA("BasePart") or not Parts.list[block.Name] then
			continue
		end
		local isLight = removed[block] ~= nil
		local wanted = mech.Name ~= own and LightSkin.wanted(distance, isLight)
		if wanted ~= isLight then
			changed = true
			if wanted then
				trim(block)
			else
				restore(block)
			end
		end
	end
	return changed
end

function LightSkins.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local own = tostring(Players.LocalPlayer.UserId)
	while true do
		task.wait(TICK)
		-- Parts that broke off or unloaded get all their pieces back, so nothing is lost if they return.
		for block in table.clone(removed) do
			local mech = block.Parent
			if not mech or mech.Parent ~= mechs then
				restore(block)
			end
		end
		local camera = workspace.CurrentCamera
		for _, mech in if camera then mechs:GetChildren() else {} do
			if camera and mech:IsA("Model") and update(mech, camera.CFrame.Position, own) then
				break
			end
		end
	end
end

return LightSkins
