--!nocheck
-- Puts the mech dock of docs/maps/dock-design.md in the place of an old dock. dock.py builds its pieces.
--
-- Run it in Studio after the upload: `require(dock)(dockModel, meshes, ids, plan, options)`. `meshes` is dock_meshes.luau,
-- `ids` has the asset ID of each mesh as in models/assets.json, such as ["DockFrame.Primary"], and `plan` is
-- ReplicatedStorage.Shared.DockPlan. `options.side` is -1 for a dock whose pilot station is on its other side, and
-- `options.racks` is false where a practice entrance needs the room.
--
-- The parts the code looks for keep their names: Rig, MechSpot, BuilderControls.BuildHere, PilotSpawn, 20 Tick.Clamp,
-- PilotRig.Umbilical and PilotRig.Emitter. Everything it takes away goes to ServerStorage.HangarLeftovers. Running it
-- again replaces only what it made.

local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local GONE = {
	"ServiceAccess",
	"Clutter",
	"Tick",
	"Deck",
	"Index ring",
	"Coupling",
	"Turntable",
	"Boundary",
	"Guide",
	"Standing zone",
	"Pad edge",
	-- The old crane and its lamps hang lower than the biggest mech.
	"Dressing",
}
-- What stays of the pilot rig and the builder desk: what the code uses, and the paint swatches.
local KEPT = { Umbilical = true, Emitter = true, PlugIn = true, BuildHere = true, ["Paint swatch"] = true }
local PLATED =
	{ DockDecks = true, DockBridge = true, DockStairs = true, DockLift = true, DockLiftCar = true, DockRack = true }
-- Pieces that a pilot sees up close, so they get the finer steel.
local CLOSE = { DockRig = true, DockDesk = true, DockProps = true, DockClamp = true, DockGate = true }
-- dock.py draws each half of the bridge 2 studs short. The meshes are stretched from the walkway, so the halves meet.
local BRIDGE_SHORT = 2
local LAMP = Color3.fromHex("#FFF1DC")
local COOL = Color3.fromHex("#DFE7EA")
-- Parts on the shelves, by their name in ReplicatedStorage.PartModels.
local SHELVED = { "RiotFrame", "SiegeRailgun", "MilitaryScattergun", "RiotLauncher" }

local templates = {}

-- One mesh, loaded once and then copied, so Roblox draws all copies together.
local function template(ids, key)
	if not templates[key] then
		local id = assert(ids[key], `{key} has no uploaded mesh`)
		-- A mesh that isn't uploaded yet comes as a part, to try the dock out.
		if typeof(id) == "Instance" then
			templates[key] = id
			return id
		end
		for attempt = 1, 5 do
			local ok, part = pcall(function()
				return AssetService:CreateMeshPartAsync(Content.fromAssetId(id), {
					CollisionFidelity = Enum.CollisionFidelity.Box,
					RenderFidelity = Enum.RenderFidelity.Automatic,
				})
			end)
			if ok then
				templates[key] = part
				break
			end
			task.wait(attempt * 2)
		end
		assert(templates[key], `{key} could not be loaded`)
	end
	return templates[key]
end

return function(dock, meshes, ids, plan, options)
	options = options or {}
	local side = options.side or 1
	local ground = dock.MechSpot.CFrame
	local bay = options.bay

	local leftovers = ServerStorage:FindFirstChild("HangarLeftovers") or Instance.new("Folder")
	leftovers.Name = "HangarLeftovers"
	leftovers.Parent = ServerStorage
	local old = leftovers:FindFirstChild(dock.Name) or Instance.new("Folder")
	old.Name = dock.Name
	old.Parent = leftovers

	-- Out with what this script made before, and with the old dock.
	for _, item in dock:GetDescendants() do
		if item:GetAttribute("DockPiece") then
			item:Destroy()
		end
	end
	for _, item in dock:GetChildren() do
		if table.find(GONE, item.Name) then
			-- The sparks under the crane hook stay.
			local spark = item:FindFirstChild("SparkAnchor")
			if spark then
				spark.Parent = dock
			end
			item.Parent = old
		end
	end
	for _, name in { "PilotRig", "BuilderControls" } do
		for _, item in dock[name]:GetChildren() do
			if not KEPT[item.Name] then
				item.Parent = old
			end
		end
	end
	local reserve = bay and bay:FindFirstChild("Reserve")
	if reserve and options.racks ~= false then
		reserve.Name = `{bay.Name} Reserve`
		reserve.Parent = leftovers
	end

	local function group(name, parent)
		local made = Instance.new("Model")
		made.Name = name
		made:SetAttribute("DockPiece", true)
		made.Parent = parent or dock
		return made
	end

	-- Every mesh of a piece, moved by `by` from where dock.py drew it. `longer` stretches it along x, away from the right
	-- walkway.
	local function piece(name, parent, by, longer)
		local parts = {}
		for channel, mesh in meshes[name] do
			-- A big channel comes in several meshes: Accent, Accent2 and so on.
			local kind = string.match(channel, "%a+")
			local part = template(ids, `{name}.{channel}`):Clone()
			part.Name = `{name} {channel}`
			local at = mesh.at
			if longer then
				at = Vector3.new(plan.IN - (plan.IN - at.X) * longer, at.Y, at.Z)
				part.Size *= Vector3.new(longer, 1, 1)
			end
			part.CFrame = ground * (by or CFrame.identity) * CFrame.new(at)
			part.Color = Color3.fromHex(mesh.color)
			part.Material = if kind == "Glow"
				then Enum.Material.Neon
				elseif kind == "Secondary" and PLATED[name] then Enum.Material.DiamondPlate
				else Enum.Material.Metal
			part.Anchored = true
			part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
			part.CastShadow = kind ~= "Glow" and kind ~= "Detail"
			part:SetAttribute("DockPiece", true)
			-- For materials.luau: floors are slabs, railings and small pieces fine steel, and beams steel.
			part:SetAttribute(
				"Surface",
				if kind == "Secondary" and (PLATED[name] or name == "DockFloor")
					then "deck"
					elseif kind == "Accent" or CLOSE[name] then "small"
					else "steel"
			)
			part.Parent = parent or dock
			parts[channel] = part
		end
		return parts
	end

	-- What players and mechs bump into. The meshes themselves have no collision.
	local function solid(parent, at, size, name)
		local part = Instance.new("Part")
		part.Name = name or "Solid"
		part.Size = size
		part.CFrame = ground * (if typeof(at) == "CFrame" then at else CFrame.new(at))
		part.Transparency = 1
		part.Anchored = true
		part.CastShadow, part.CanTouch = false, false
		part:SetAttribute("DockPiece", true)
		part.Parent = parent
		return part
	end
	local V = Vector3.new

	local frame = group("Frame")
	for _, name in { "DockFrame", "DockStrips", "DockDecks", "DockStairs", "DockLift", "DockSpine", "DockFloor" } do
		piece(name, frame)
	end
	-- Between the stairs and the front column, clear of the floor number and the signpost of the bay.
	piece("DockProps", frame, CFrame.new(-212, 0, -186))

	local solids = group("Solids")
	local LOW, HIGH, IN, OUT = plan.LOW, plan.HIGH, plan.IN, plan.OUT
	local FRONT, BACK, TOP = plan.FRONT, plan.BACK, plan.TOP
	-- A floor from one corner to the other, with its top at `y`.
	local function floor(parent, x0, z0, x1, z1, y)
		solid(parent, V((x0 + x1) / 2, y - 0.5, (z0 + z1) / 2), V(math.abs(x1 - x0), 1, math.abs(z1 - z0)), "Floor")
	end
	-- A railing between two points on a floor at `y`.
	local function rail(parent, x0, z0, x1, z1, y)
		local a, b = V(x0, y + 2.4, z0), V(x1, y + 2.4, z1)
		solid(parent, CFrame.lookAt((a + b) / 2, b), V(0.6, 4.8, (b - a).Magnitude), "Railing")
	end
	for _, s in { -1, 1 } do
		for _, z in plan.COLUMNS do
			solid(solids, V(s * plan.COLUMN, TOP / 2, z), V(19.5, TOP, 21), "Column")
			solid(solids, V(s * plan.COLUMN, 2.5, z), V(33, 5, 36), "Foot")
		end
		solid(solids, V(s * 40, (TOP + 40) / 2, BACK + 11), V(20, TOP + 40, 22), "Column")
		for _, y in plan.LEVELS do
			local front = if y == LOW then plan.LOW_FRONT else FRONT
			floor(solids, s * IN, front, s * OUT, BACK, y)
			rail(solids, s * (OUT - 0.6), front, s * (OUT - 0.6), 26, y)
			rail(solids, s * (OUT - 0.6), 44, s * (OUT - 0.6), BACK, y)
			rail(solids, s * (IN + 0.6), if y == HIGH then FRONT + 18 else front, s * (IN + 0.6), IN, y)
			rail(solids, s * IN, front + 0.6, s * OUT, front + 0.6, y)
		end
	end
	for _, y in plan.LEVELS do
		floor(solids, -IN, IN, IN, BACK, y)
		rail(solids, -IN, IN + 0.6, IN, IN + 0.6, y)
		rail(solids, -IN, BACK - 0.6, IN, BACK - 0.6, y)
	end

	-- The stairs are ramps to walk on, with a railing on both sides. They have a landing every 36 studs, and every second
	-- one leads to a walkway.
	local off = 82 - OUT
	local low = 0
	for high = 44, HIGH, 36 do
		local middle = (low + high) / 2
		for _, flight in { { off - 119, 34, 0, low, middle }, { off - 107, 0, 34, middle, high } } do
			local x, z0, z1, y0, y1 = table.unpack(flight)
			local a, b = V(x, y0, z0), V(x, y1, z1)
			local tilt = CFrame.lookAt((a + b) / 2, b)
			solid(solids, tilt * CFrame.new(0, -0.5, 0), V(10, 1, (b - a).Magnitude), "Ramp")
			for _, s in { -5, 5 } do
				solid(solids, tilt * CFrame.new(s, 2.4, 0), V(0.6, 4.8, (b - a).Magnitude), "Railing")
			end
		end
		floor(solids, off - 125, -11, off - 101, 0, middle)
		rail(solids, off - 124.6, -10.6, off - 101.4, -10.6, middle)
		rail(solids, off - 124.6, -10.6, off - 124.6, 0, middle)
		rail(solids, off - 101.4, -10.6, off - 101.4, 0, middle)
		-- Without a walkway at this height, the landing ends beside the stairs.
		local leads = table.find(plan.LEVELS, high) ~= nil
		local edge = if leads then -OUT else off - 101
		floor(solids, off - 125, 34, edge, 45, high)
		rail(solids, off - 124.6, 44.6, edge, 44.6, high)
		rail(solids, off - 124.6, 34.6, off - 124.6, 44.6, high)
		if leads then
			rail(solids, off - 101, 34.4, -OUT, 34.4, high)
		else
			rail(solids, off - 101.4, 34.6, off - 101.4, 44.6, high)
		end
		if high == HIGH then
			rail(solids, off - 124.6, 34.4, off - 113, 34.4, high)
		end
		low = high
	end

	-- The lift: walls around the shaft, a gate at each stop, and its car.
	local X, Z = plan.LIFT_X, plan.LIFT_Z
	local shaft = HIGH + 30
	solid(solids, V(X + 11.5, shaft / 2, Z), V(1, shaft, 24), "Shaft")
	solid(solids, V(X, shaft / 2, Z - 11.5), V(24, shaft, 1), "Shaft")
	solid(solids, V(X, shaft / 2, Z + 11.5), V(24, shaft, 1), "Shaft")
	for _, y in plan.LEVELS do
		floor(solids, OUT, Z - 8, X - 9.6, Z + 10, y)
		rail(solids, OUT, 26.2, X - 11, 26.2, y)
		rail(solids, OUT, 43.8, X - 11, 43.8, y)
	end
	local stops, gates = group("LiftStops"), group("LiftGates")
	for stop, height in plan.STOPS do
		-- On the back wall of the shaft, so its buttons are in view from the gate and from inside the car.
		local post = solid(stops, V(X + 9, height + 5, Z), V(1, 1, 1), tostring(stop))
		post.CanCollide, post.CanQuery = false, false
		local gate = group(tostring(stop), gates)
		piece("DockGate", gate, CFrame.new(0, height, 0))
		solid(gate, V(X - 11, height + 5, Z), V(0.6, 8, 18), "Solid")
	end
	local car = group("LiftCar")
	piece("DockLiftCar", car)
	solid(car, V(X, 0.9, Z), V(19, 1, 19), "Floor")
	solid(car, V(X, 12.2, Z), V(19, 1, 19), "Roof")

	-- The bridge, built closed. The left half is the right one turned half around the middle of the bridge. Only the
	-- players' devices swing it, so on the server it is never solid, or bots would walk into it.
	local MIDDLE = CFrame.new(0, 0, plan.HINGE_Z)
	local around = MIDDLE * CFrame.Angles(0, math.pi, 0) * MIDDLE:Inverse()
	for name, s in { BridgeRight = 1, BridgeLeft = -1 } do
		local half = group(name)
		piece("DockBridge", half, if s == 1 then nil else around, plan.IN / (plan.IN - BRIDGE_SHORT))
		floor(half, 0, FRONT, s * IN, FRONT + 18, HIGH)
		rail(half, 0, FRONT + 0.6, s * IN, FRONT + 0.6, HIGH)
		rail(half, 0, FRONT + 17.4, s * IN, FRONT + 17.4, HIGH)
		for _, part in half:GetChildren() do
			part.CanCollide = false
		end
	end
	-- A gate like the lift's across each end of the upper walkway, shut while the bridge is away.
	local barriers = group("BridgeGates")
	for _, s in { -1, 1 } do
		piece("DockGate", barriers, CFrame.new(s * (IN + 0.6) - (X - 11), HIGH, plan.HINGE_Z - Z))
		solid(barriers, V(s * (IN + 0.6), HIGH + 5, plan.HINGE_Z), V(0.6, 8, 18), "Solid")
	end

	-- The clamps around the floor. The ones in the way out are only flat lamps.
	for k = 0, 19 do
		local angle = math.rad(18 * k + 9)
		local place = CFrame.new(205 * math.cos(angle), 0.2, 205 * math.sin(angle)) * CFrame.Angles(0, -angle, 0)
		local tick = group("Tick")
		if math.sin(angle) > -0.6 then
			piece("DockClamp", tick, place).Glow.Name = "Clamp"
		else
			local lamp = template(ids, "DockClamp.Glow"):Clone()
			lamp.Name = "Clamp"
			lamp.Size = V(3, 0.3, 9)
			lamp.CFrame = ground * place
			lamp.Anchored = true
			lamp.CanCollide, lamp.CanTouch, lamp.CanQuery = false, false, false
			lamp:SetAttribute("DockPiece", true)
			lamp.Parent = tick
		end
		-- The game lights it up when the pilot plugs in (src/client/DockMotion.luau).
		tick.Clamp.Material = Enum.Material.Metal
		tick.Clamp.Color = LAMP
	end

	-- The pilot station: the pilot looks at the mech, and the builder's desk stands beside them.
	local function station(x, z)
		return CFrame.lookAt(V(side * x, 0, z), V(0, 0, 0))
	end
	local rig = station(203, -211)
	piece("DockRig", dock.PilotRig, rig)
	-- The marker faces the pilot's back (src/server/Docks.luau).
	dock.Rig.CFrame = ground * rig * CFrame.new(0, 4, 0) * CFrame.Angles(0, math.pi, 0)
	dock.PilotSpawn.CFrame = ground * rig * CFrame.new(0, 4, 8)
	local arm = 1
	for _, item in dock.PilotRig:GetChildren() do
		if item.Name == "PlugIn" then
			item.CFrame = dock.Rig.CFrame
		elseif item.Name == "Emitter" then
			item.Size = V(5, 0.3, 0.6)
			item.CFrame = ground * rig * CFrame.new(0, 1, -4.4)
		elseif item.Name == "Umbilical" then
			-- From the top of each arm down to the pilot's shoulders. The long side of the mesh is x.
			local from, to = V(arm * 6.6, 11.6, 0), V(arm * 1.6, 8.6, 0.6)
			item.CFrame = ground * rig * CFrame.lookAt((from + to) / 2, to) * CFrame.Angles(0, math.pi / 2, 0)
			arm = -1
		end
	end
	local desk = station(216.5, -197.5)
	local board = piece("DockDesk", dock.BuilderControls, desk).Primary
	dock.BuilderControls.BuildHere.CFrame = ground * desk * CFrame.new(0, 4, 5)
	solid(solids, desk * CFrame.new(0, 3, 0), V(17, 6, 6), "Desk")
	for _, s in { -1, 1 } do
		solid(solids, rig * CFrame.new(s * 7.4, 6, -1), V(4, 12, 6), "Arm")
	end
	local swatch = 0
	for _, item in dock.BuilderControls:GetChildren() do
		if item.Name == "Paint swatch" then
			item.CFrame = ground * desk * CFrame.new(-5.2 + swatch * 2.6, 5.2, 0) * CFrame.Angles(0.15, 0, 0)
			swatch += 1
		end
	end
	assert(board, "The desk has no board")

	-- Signs. The number is the bay's, as in Dock01.
	local number = string.match(dock.Name, "%d+")
	local function sign(name, place, size, text, face, color)
		local part = solid(frame, place, size, name)
		part.CanCollide, part.CanQuery = false, false
		local gui = Instance.new("SurfaceGui")
		gui.Face = face
		gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		gui.PixelsPerStud = if size.X > 30 then 4 else 40
		gui.LightInfluence = if face == Enum.NormalId.Top then 1 else 0
		gui.MaxDistance = 1500
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(1, 1)
		label.BackgroundTransparency = 1
		label.FontFace = Font.fromEnum(Enum.Font.GothamBlack)
		label.TextScaled = true
		label.TextColor3 = color
		label.Text = text
		label.Parent = gui
		gui.Parent = part
	end
	sign("Bay number", CFrame.new(0, 352, BACK - 4.8), V(119, 51, 0.2), number, Enum.NormalId.Front, COOL)
	sign(
		"Floor number",
		CFrame.new(-263, 0.15, -231) * CFrame.Angles(0, math.pi / 2, 0),
		V(90, 0.2, 58),
		number,
		Enum.NormalId.Top,
		COOL
	)
	sign("Build sign", desk * CFrame.new(0, 9.4, -2.2), V(15, 5.6, 0.2), "BUILD", Enum.NormalId.Back, COOL)

	-- Roblox lights reach 120 studs, and the walkways are farther than that from a small mech. So these hang in the air,
	-- without a lamp around them, one row for each height a mech can have.
	for _, y in { 130, 230, 330 } do
		for _, s in { -1, 1 } do
			local source = solid(frame, CFrame.lookAt(V(s * 85, y, -70), V(0, y - 80, 0)), V(1, 1, 1), "Work light")
			source.CanCollide, source.CanQuery = false, false
			local light = Instance.new("SpotLight")
			light.Face = Enum.NormalId.Front
			light.Color = LAMP
			light.Brightness = 2
			light.Range = 120
			light.Angle = 90
			light.Shadows = false
			light.Parent = source
		end
	end

	if options.racks ~= false then
		for _, s in { -1, 1 } do
			local rack = group("Rack")
			local by = CFrame.new(s * 325, 0, 250)
			piece("DockRack", rack, by)
			solid(rack, V(s * 325, 63, 250), V(140, 126, 70), "Shelves")
			for index = 0, 3 do
				local name = SHELVED[(index + (if s == 1 then 2 else 0)) % #SHELVED + 1]
				local model = ReplicatedStorage.PartModels:FindFirstChild(name)
				if model then
					local copy = model:Clone()
					copy:SetAttribute("DockPiece", true)
					copy:ScaleTo(1.3)
					local turn = CFrame.Angles(0, if name == "SiegeRailgun" then math.pi / 2 else 0.3, 0)
					local shelf = CFrame.new(-31 + 62 * (index % 2), if index < 2 then 12.4 else 50.4, -6)
					copy:PivotTo(ground * by * shelf * turn)
					-- Stands on its shelf, whatever its own middle is.
					local box, size = copy:GetBoundingBox()
					local low = ground:PointToObjectSpace(box.Position).Y - size.Y / 2
					copy:PivotTo(copy:GetPivot() + V(0, shelf.Y - low, 0))
					for _, item in copy:GetDescendants() do
						if item:IsA("BasePart") then
							item.Anchored = true
							item.CanCollide, item.CanTouch, item.CanQuery = false, false, false
							item:SetAttribute("Surface", "own")
						end
					end
					copy.Parent = rack
				end
			end
		end
	end
	dock:SetAttribute("NewDock", true)
	return `{dock.Name}: {#dock:GetDescendants()} instances`
end
