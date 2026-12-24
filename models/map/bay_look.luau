--!nocheck
-- Puts the modeled pieces of docs/maps/hangar-look.md in front of the plain parts that giant_bay.luau built.
--
-- `local dress = require(bay_look)(require(bay_pieces), ids)` loads the meshes and pictures by their uploads in models/assets.json.
-- `dress(yard, slot, practice, ending)` then dresses one bay and its dock. `practice` is "Left" or "Right" if a way into a
-- practice arena runs past the bay there, and `ending` if its hall ends there, as in giant_bay.luau. "Right" also dresses that
-- arena. Build the bay, its dock and the arena first. Nothing this places is solid.
-- Running it again replaces only what it made. A mesh or a look that isn't uploaded yet can come as an Instance, to try it out.
local AssetService = game:GetService("AssetService")

local V = Vector3.new
-- From the middle of the arena to the middle of a dock, where the layout counts from.
local DOCK = 8970
-- What the modeled pieces take the place of. The other plain parts stay as the dark ground behind them.
local HIDDEN =
	{ RoofBeam = true, HallLamp = true, DoorLeaf = true, HangarDoor = true, PierFoot = true, WallFoot = true }
local GROUND = { Wall = "#3A3E43", Lintel = "#3A3E43", Pier = "#6E7071", Roof = "#33373A" }
-- The plates in the dock's floor take the floor's picture. FLOOR in dock_skin.py has the same two.
local DOCK_FLOOR = { ["DockFloor Primary"] = "#5B5F63", ["DockFloor Secondary"] = "#7B8084" }

-- The walls' accents are orange and the machines yellow. The pictures say where, and this says which color.
local ORANGE, YELLOW = Color3.fromHex("#E8761E"), Color3.fromHex("#F0AC18")

-- One of the four looks: the pictures from bay_textures.py that are uploaded for it.
local function surface(ids, name)
	local made = ids[name]
	if not made then
		made = Instance.new("SurfaceAppearance")
		for map, property in
			{ Color = "ColorMap", Normal = "NormalMap", Rough = "RoughnessMap", Metal = "MetalnessMap" }
		do
			local id = ids[`{name}.{map}`]
			if id then
				made[property] = `rbxassetid://{id}`
			end
		end
		if ids[`{name}.Glow`] then
			made.EmissiveMaskContent = Content.fromAssetId(ids[`{name}.Glow`])
		end
	end
	return made
end

local function load(id)
	if typeof(id) == "Instance" then
		return id
	end
	for attempt = 1, 5 do
		local ok, part = pcall(function()
			return AssetService:CreateMeshPartAsync(Content.fromAssetId(id), {
				CollisionFidelity = Enum.CollisionFidelity.Box,
				RenderFidelity = Enum.RenderFidelity.Precise,
			})
		end)
		if ok then
			return part
		end
		task.wait(attempt * 2)
	end
	error(`mesh {id} could not be loaded`)
end

return function(list, ids)
	local trim = surface(ids, "BayTrim")
	trim.AlphaMode, trim.Color, trim.EmissiveStrength = Enum.AlphaMode.TintMask, ORANGE, 2
	local machine = trim:Clone()
	machine.Color = YELLOW
	local marks, screens = surface(ids, "BayMarks"), surface(ids, "BayScreens")
	marks.AlphaMode, screens.EmissiveStrength = Enum.AlphaMode.Transparency, 1.2
	local looks = { trim = trim, floor = surface(ids, "BayFloor"), marks = marks, screens = screens }

	local source = {}
	for name, piece in list.pieces do
		local part = load(assert(ids[name], `no mesh for {name}`)):Clone()
		part.Color = Color3.new(1, 1, 1)
		part.Material = Enum.Material.SmoothPlastic
		-- Roblox blends soft edges only when the part itself is a little see-through.
		if piece.sheet == "marks" then
			part.Transparency = 0.02
		end
		local look = looks[piece.sheet]:Clone()
		if piece.tint then
			look.Color = Color3.fromHex(piece.tint)
		end
		look.Parent = part
		source[name] = part
	end

	return function(yard, slot, practice, ending)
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
		local layout = list.layouts[practice or if ending == "Left" then "First" else "Last"]
		for _, item in layout do
			-- "Mark#1" is the first digit of the bay's number.
			local name = string.gsub(item.piece, "#(%d)", function(digit)
				return string.sub(two, tonumber(digit), tonumber(digit))
			end)
			local mesh = source[name]
			local scale = item.scale or 1
			local stretch = V(scale * (item.wide or 1), scale, scale)
			local part = mesh:Clone()
			part.Name = name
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
			part.CFrame = at * CFrame.new(V(table.unpack(list.pieces[name].middle)) * stretch)
			-- The light in the hangar comes from one side through the roof. Only what stands in the hall throws a shadow.
			part.CastShadow = string.match(name, "^Prop") ~= nil
			-- The arms that src/client/ServiceArms.luau drives up to the mech: 1 on the right, -1 on the left. It also needs
			-- the middle of the floor under the mech.
			if item.service then
				part:SetAttribute("Side", item.service)
				part:SetAttribute("Dock", bay * CFrame.new(0, 0, DOCK))
				part:AddTag("ServiceArm")
			end
			-- What hangs over the mechs, so the game can hide it for a pilot whose mech is too tall for the room.
			if item.leaf or string.match(name, "^BayRoof") then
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
		-- The practice arena behind this bay, if it stands already.
		for _, arena in if practice == "Right" then ring.PracticeArenas:GetChildren() else {} do
			for _, part in if arena:GetAttribute("Slot") == slot then arena:GetChildren() else {} do
				if part.Name == "Slab" then
					part.Transparency = 1
				elseif part.Transparency == 0 then
					part.Color = Color3.fromHex(GROUND.Wall)
				end
			end
		end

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
				local skin = (if tint then looks.floor elseif lift then machine else looks.trim):Clone()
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
end
