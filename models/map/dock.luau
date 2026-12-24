--!nocheck
-- Puts the mech dock of docs/maps/giant-bay.md in the place of an old dock. dock.py builds its pieces.
--
-- Run it in Studio after the upload: `require(dock)(dockModel, meshes, ids, plan, options)`. `meshes` is dock_meshes.luau,
-- `ids` has the asset ID of each mesh as in models/assets.json, such as ["DockSpine.Primary"], and `plan` is
-- ReplicatedStorage.Shared.DockPlan. `options.side` is -1 for a dock whose pilot station is on its other side, and
-- `options.practice` is "Left" or "Right" where the way into a practice arena needs the room of the shelves on that side.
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
local PLATED = { DockRack = true, LiftPlatform = true }
-- Pieces that a pilot sees up close, so they get the finer steel.
local CLOSE = { DockRig = true, DockDesk = true, DockProps = true, DockClamp = true, DockGate = true }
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
	if reserve then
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

	-- Every mesh of a piece, moved by `by` from where it was drawn.
	local function piece(name, parent, by)
		local parts = {}
		for channel, mesh in meshes[name] do
			-- A big channel comes in several meshes: Accent, Accent2 and so on.
			local kind = string.match(channel, "%a+")
			local part = template(ids, `{name}.{channel}`):Clone()
			part.Name = `{name} {channel}`
			part.CFrame = ground * (by or CFrame.identity) * CFrame.new(mesh.at)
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
	-- A pilot's camera is behind it, so their device takes it away while they drive (src/client/Overhead.luau).
	local function behind(part)
		part:AddTag("BehindMech")
	end
	for _, part in piece("DockSpine", frame) do
		behind(part)
	end
	piece("DockFloor", frame)
	-- On the other side of the way out than the lift, clear of the floor number. They'd stand in the way into a practice arena.
	if options.practice ~= "Left" then
		piece("DockProps", frame, CFrame.new(-212, 0, -186))
	end
	local solids = group("Solids")
	for _, s in { -1, 1 } do
		behind(solid(solids, V(s * 40, 192, 198), V(20, 384, 22), "Column"))
	end

	-- The lift, on the ground with its platform pulled in. Players' devices move everything but the tower
	-- (src/client/DockAccess.luau). In its own axes the mech is towards -z and the pilot walks in from +x.
	local tower = CFrame.lookAt(V(plan.LIFT_X, 0, plan.LIFT_Z), V(0, 0, 0))
	local HALF, FLOOR = plan.LIFT_HALF, plan.LIFT_FLOOR
	local lift = {}
	for _, name in { "LiftTower", "LiftCarriage", "LiftArm", "LiftPlatform" } do
		lift[name] = group(name)
		piece(name, lift[name], tower)
	end
	for _, x in { -19.5, 19.5 } do
		for _, z in { -19.5, 19.5 } do
			solid(lift.LiftTower, tower * CFrame.new(x, 176, z), V(5, 352, 5), "Post")
		end
	end
	-- Nobody walks under the platform: the sides without a gate are closed as high as a pilot can jump.
	solid(lift.LiftTower, tower * CFrame.new(-21.5, 8, 0), V(1, 16, 34), "Side")
	solid(lift.LiftTower, tower * CFrame.new(0, 8, 21.5), V(34, 16, 1), "Side")
	solid(lift.LiftTower, tower * CFrame.new(0, 4, -21.5), V(34, 8, 1), "Side")
	for _, z in { -13, 13 } do
		solid(lift.LiftTower, tower * CFrame.new(21.5, 8, z), V(1, 16, 8), "Side")
	end
	solid(lift.LiftPlatform, tower * CFrame.new(0, FLOOR - 0.5, 0), V(2 * HALF, 1, 2 * HALF), "Floor")
	-- As high as the invisible part above each railing, so nobody jumps off by accident.
	local RAIL = 9
	solid(lift.LiftPlatform, tower * CFrame.new(0.3 - HALF, FLOOR + RAIL / 2, 0), V(0.6, RAIL, 2 * HALF), "Railing")
	for _, s in { -1, 1 } do
		local at = CFrame.new(0, FLOOR + RAIL / 2, s * (HALF - 0.3))
		solid(lift.LiftPlatform, tower * at, V(2 * HALF, RAIL, 0.6), "Railing")
	end
	-- Two gates that close while the platform is off the ground: its own, and the one a pilot walks in through.
	for name, x in { LiftGate = HALF - 0.3, GroundGate = 21.5 } do
		local gate = group(name)
		piece("DockGate", gate, tower * CFrame.new(x, if name == "LiftGate" then FLOOR else 0, 0))
		solid(gate, tower * CFrame.new(x, FLOOR + RAIL / 2, 0), V(0.6, RAIL, 2 * HALF), "Solid").CanCollide = false
	end
	-- Where the buttons are. The server moves the platform's to where it stops (src/server/DockAccess.luau).
	local posts = group("LiftPosts")
	for name, x in { Ground = HALF, Platform = 0 } do
		local post = solid(posts, tower * CFrame.new(x, FLOOR + 4, 0), V(1, 1, 1), name)
		post.CanCollide, post.CanQuery = false, false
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
		-- Text stops at 100 pixels, and TextScaled leaves room around it. So the bay's number gets a size of its own: 60
		-- studs, with digits about 42 high.
		local big = size.X > 30
		gui.PixelsPerStud = if big then 100 / 60 else 40
		gui.LightInfluence = if face == Enum.NormalId.Top then 1 else 0
		gui.MaxDistance = 1500
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(1, 1)
		label.BackgroundTransparency = 1
		label.FontFace = Font.fromEnum(Enum.Font.GothamBlack)
		label.TextScaled = not big
		label.TextSize = 100
		label.TextColor3 = color
		label.Text = text
		label.Parent = gui
		gui.Parent = part
		return part
	end
	behind(sign("Bay number", CFrame.new(0, 352, 182.2), V(119, 51, 0.2), number, Enum.NormalId.Front, COOL))
	sign(
		"Floor number",
		CFrame.new(-263, 0.15, -231) * CFrame.Angles(0, math.pi / 2, 0),
		V(90, 0.2, 58),
		number,
		Enum.NormalId.Top,
		COOL
	)
	sign("Build sign", desk * CFrame.new(0, 9.4, -2.2), V(15, 5.6, 0.2), "BUILD", Enum.NormalId.Back, COOL)

	-- Roblox lights reach 120 studs, and everything is farther than that from a small mech. So these hang in the air,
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

	for beside, s in { Left = -1, Right = 1 } do
		if beside == options.practice then
			continue
		end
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
	dock:SetAttribute("NewDock", true)
	return `{dock.Name}: {#dock:GetDescendants()} instances`
end
