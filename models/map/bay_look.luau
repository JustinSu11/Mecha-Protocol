--!nocheck
-- Puts the modeled pieces of docs/maps/hangar-look.md in front of the plain parts that giant_bay.luau built.
--
-- `require(bay_look)(yard, slot, layout, source)` dresses one bay. `layout` is the list that bay.py writes for that bay, and
-- `source[name]` holds the MeshPart of a piece, with its look on it and its middle in the attribute Middle. Nothing it places
-- is solid. Running it again replaces only what it made.

local V = Vector3.new
-- From the middle of the arena to the middle of a dock, where the layout counts from.
local DOCK = 4170
-- What the modeled pieces take the place of. The other plain parts stay as the dark ground behind them.
local HIDDEN = { RoofBeam = true, HallLamp = true, DoorLeaf = true, HangarDoor = true }
local GROUND = { Wall = "#3A3E43", Lintel = "#3A3E43", Pier = "#8D8F8F", PierFoot = "#4B5157", Roof = "#4A4F54" }

return function(yard, slot, layout, source)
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
		part.CFrame = at * CFrame.new(mesh:GetAttribute("Middle") * stretch)
		-- Shadows come from the large pieces. Marks, lines and small things would only cost time.
		part.CastShadow = mesh:GetAttribute("Shadow") == true
		if item.leaf then
			part:SetAttribute("Leaf", item.leaf + 1)
		end
		part.Parent = look
	end
	for _, room in { shell, ring.Airlocks[`Airlock{two}`] } do
		for _, part in room:GetChildren() do
			if part:IsA("BasePart") then
				if HIDDEN[part.Name] then
					part.Transparency = 1
				elseif GROUND[part.Name] then
					part.Color = Color3.fromHex(GROUND[part.Name])
				end
			end
		end
	end
	look.Parent = ring
	return `Bay {two}: {#layout} pieces`
end
