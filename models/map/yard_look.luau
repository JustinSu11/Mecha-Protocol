--!nocheck
-- Puts the modeled pieces of docs/maps/yard-look.md in front of the plain parts that giant_yard.luau built.
--
-- `local dress = require(yard_look)(require(yard_pieces), ids)` loads the meshes and pictures by their uploads in models/assets.json.
-- `dress(yard)` then dresses the whole yard. Build it first. Nothing this places is solid: the plain parts behind stay solid, unseen.
-- Running it again replaces only what it made.
local ServerStorage = game:GetService("ServerStorage")

local V = Vector3.new
local Plan = require(script.Parent.giant_plan)
local LookKit = require(script.Parent.look_kit)
-- What the modeled pieces take the place of. The box behind the screens and the screens themselves stay.
local HIDDEN = {
	YardFloor = true,
	YardRoad = true,
	YardGateFrame = true,
	YardTower = true,
	YardMast = true,
	YardSpeaker = true,
	YardCover = true,
	StageDeck = true,
	StageRail = true,
	StageColumn = true,
	TargetPost = true,
	TargetCircle = true,
}
-- The strip below each screen: its size, and its middle in the axes of the bay that the screen looks at.
local STRIP, STRIP_AT = V(460, 34, 1), V(0, 194, 268)

-- The picture of each sheet that a far piece can have.
local PICTURES = { far = "YardFar.Color", farMarks = "BayMarks.Color" }

-- A piece of the far backdrop or a digit over a gate (yard_far.py), in the axes `frame`. Only a SpecialMesh gets as wide as the
-- hangar, and Roblox draws it on every device because its box is all around the camera. The part itself stands where the game looks
-- for it. `aside` moves the mesh to the side.
local function far(list, ids, item, frame, slot)
	local at, name = V(table.unpack(item.at)), LookKit.name(item, slot)
	local piece = list.pieces[name]
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored, part.CastShadow = true, false
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.Size = Vector3.one
	part.CFrame = frame * CFrame.new(at)
	-- On smooth plastic the ground mirrors the sun. The picture covers the pattern of the plaster.
	part.Material = Enum.Material.Plaster
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.FileMesh
	mesh.MeshId = `rbxassetid://{ids[name]}`
	mesh.TextureId = `rbxassetid://{ids[PICTURES[piece.sheet]]}`
	mesh.Scale = Vector3.one * item.scale
	mesh.Offset = V(table.unpack(piece.middle)) * item.scale + V(item.aside or 0, 0, 0) - at
	mesh.Parent = part
	if item.over then
		part:AddTag("Overhead")
	end
	return part
end

return function(list, ids)
	local source = LookKit.sources(list, ids, LookKit.looks(ids))

	return function(yard)
		local ring = yard.HangarRing
		local old = ring:FindFirstChild("YardLook")
		if old then
			old:Destroy()
		end
		local look = Instance.new("Model")
		look.Name = "YardLook"
		-- Every device keeps it, like the plain yard: it is wider than what loads around a player.
		look.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		for _, item in list.layouts.Yard do
			for slot = item.first, Plan.BAYS, item.every do
				local frame = Plan.axes(yard, slot, if item.seam then 0.5 else 0)
				local part = LookKit.place(source, list, item, frame, slot)
				-- The sun shines over the gates into the bays, so nothing on them throws a shadow.
				part.CastShadow = item.shadow == true
				if item.over then
					part:AddTag("Overhead")
				end
				part.Parent = look
			end
		end
		for _, item in list.layouts.Far do
			for slot = item.first, Plan.BAYS, item.every do
				far(list, ids, item, Plan.axes(yard, slot), slot).Parent = look
			end
		end
		for index = 1, 4 do
			local strip = Instance.new("Part")
			strip.Name = "StageStrip"
			strip.Anchored = true
			strip.CanCollide, strip.CanTouch, strip.CanQuery, strip.CastShadow = false, false, false, false
			strip.Size = STRIP
			strip.CFrame = Plan.middle(yard)
				* CFrame.Angles(0, (index - 1) * math.pi / 2, 0)
				* CFrame.new(STRIP_AT)
				* CFrame.Angles(0, math.pi, 0)
			strip.Color, strip.Material = Color3.fromHex("#101214"), Enum.Material.SmoothPlastic
			strip:SetAttribute("Index", index)
			strip:AddTag("StageStrip")
			strip.Parent = look
		end

		for _, part in ring.Yard:GetChildren() do
			if HIDDEN[part.Name] then
				part.Transparency, part.CastShadow = 1, false
			elseif part.Name == "StageScreen" then
				-- For src/client/YardScreens.luau, which draws on it.
				part:AddTag("StageScreen")
			end
		end
		-- The guard towers, the wire and the floodlights of the yard take the place of those that stood on the old roof.
		local leftovers = ServerStorage:FindFirstChild("HangarLeftovers") or Instance.new("Folder")
		leftovers.Name = "HangarLeftovers"
		leftovers.Parent = ServerStorage
		local perimeter = yard:FindFirstChild("Perimeter")
		for _, item in if perimeter then perimeter:GetChildren() else {} do
			item.Name = `Old {item.Name}`
			item.Parent = leftovers
		end
		look.Parent = ring
		return `Yard: {#look:GetChildren()} pieces`
	end
end
