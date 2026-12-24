--!nocheck
-- Puts the modeled pieces of docs/maps/hangar-look.md in front of the plain parts that giant_bay.luau built.
--
-- `require(bay_look)(yard, slot, layout, source, looks)` dresses one bay and its dock. `layout` is the list that bay.py
-- writes for that bay, `source[name]` holds the MeshPart of a piece, with its look on it and its middle in the attribute
-- Middle, and `looks` the SurfaceAppearances "trim", "machine" (the same pictures, tinted yellow) and "floor", for the
-- meshes from dock_skin.py and the lift from bay.py that dock.luau placed. Nothing it places is solid. Running it again
-- replaces only what it made.

local V = Vector3.new
-- From the middle of the arena to the middle of a dock, where the layout counts from.
local DOCK = 4170
-- What the modeled pieces take the place of. The other plain parts stay as the dark ground behind them.
local HIDDEN = { RoofBeam = true, HallLamp = true, DoorLeaf = true, HangarDoor = true, PierFoot = true }
local GROUND = { Wall = "#3A3E43", Lintel = "#3A3E43", Pier = "#6E7071", Roof = "#33373A" }
-- The plates in the dock's floor take the floor's picture. FLOOR in dock_skin.py has the same two.
local DOCK_FLOOR = { ["DockFloor Primary"] = "#5B5F63", ["DockFloor Secondary"] = "#7B8084" }

return function(yard, slot, layout, source, looks)
	local ring = yard.HangarRing
	local two = string.format("%02d", slot)
	local shell = ring[`Shell{two}`]
	local bay = CFrame.new(yard:GetPivot().Position)
	-- A shell without its dock lost its MechSpot, so the bay's direction comes from its lintel.
	bay *= shell.Lintel.CFrame.Rotation

	local old = ring:FindFirstChild(`Look{two}`)
	if old then
		old:Destroy()
	end
	-- A modeled leaf hangs under its plain one, so it comes down with the door. ArenaLaunch.luau moves both.
	local leaves = {}
	for _, leaf in ring.Airlocks[`Airlock{two}`]:GetChildren() do
		if leaf:GetAttribute("Leaf") then
			leaf:ClearAllChildren()
			leaves[leaf:GetAttribute("Leaf")] = leaf
		end
	end
	local look = Instance.new("Model")
	look.Name = `Look{two}`
	look:SetAttribute("Slot", slot)
	for _, item in layout do
		local mesh = assert(source[item.piece], `no mesh for {item.piece}`)
		local scale = item.scale or 1
		local stretch = V(scale * (item.wide or 1), scale, scale)
		local part = mesh:Clone()
		part.Name = item.piece
		part.Anchored = true
		part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
		part.Size = mesh.Size * stretch
		local at = bay
			* CFrame.new(item.at[1], item.at[2], item.at[3] + DOCK)
			* CFrame.Angles(0, math.rad(item.turn), 0)
		if item.flat then
			at *= CFrame.Angles(-math.pi / 2, 0, 0)
		end
		local leaf = item.leaf and leaves[item.leaf + 1]
		if leaf then
			-- The layout has the door closed, and in the place it is open.
			at += V(0, leaf.CFrame.Position.Y - leaf.Size.Y / 2 - at.Position.Y, 0)
		end
		part.CFrame = at * CFrame.new(mesh:GetAttribute("Middle") * stretch)
		-- The light in the hangar comes from one side through the roof. Only what stands in the hall throws a shadow.
		part.CastShadow = string.match(item.piece, "^Prop") ~= nil
		-- The arms that drive up to the mech: 1 on the right, -1 on the left.
		if item.service then
			part:SetAttribute("Service", item.service)
		end
		-- What hangs over the mechs, so the game can hide it for a pilot whose mech is too tall for the room.
		if item.leaf or string.match(item.piece, "^BayRoof") then
			part:AddTag("Overhead")
		end
		part.Parent = leaf or look
	end
	for _, room in { shell, ring.Airlocks[`Airlock{two}`] } do
		for _, part in room:GetChildren() do
			if part:IsA("BasePart") then
				if room == shell then
					part.CastShadow = false
				end
				if HIDDEN[part.Name] then
					part.Transparency = 1
				elseif GROUND[part.Name] then
					part.Color = Color3.fromHex(GROUND[part.Name])
				end
			end
		end
	end
	look.Parent = ring

	local dressed = 0
	local dock = ring.Docks:FindFirstChild(`Dock{two}`)
	for _, part in if dock then dock:GetDescendants() else {} do
		local piece = string.match(part.Name, "^(%a+) ")
		local lift = piece == "DockGate" or piece ~= nil and string.match(piece, "^Lift") ~= nil
		if
			part:IsA("MeshPart")
			and piece
			and (lift or string.match(piece, "^Dock"))
			and not string.match(part.Name, "Glow")
		then
			local tint = DOCK_FLOOR[part.Name]
			local skin = (if tint then looks.floor elseif lift then looks.machine else looks.trim):Clone()
			if tint then
				skin.Color = Color3.fromHex(tint)
			end
			part.Color = Color3.new(1, 1, 1)
			part.Material = Enum.Material.SmoothPlastic
			for _, old in part:GetChildren() do
				if old:IsA("SurfaceAppearance") then
					old:Destroy()
				end
			end
			skin.Parent = part
			dressed += 1
		end
	end
	return `Bay {two}: {#layout} pieces, {dressed} meshes of the dock`
end
