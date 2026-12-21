--!nocheck
-- Roofs every hangar dock and hangs mech-scale machinery over it: roof girders and plates, an overhead crane over the
-- turntable, and work lights that pool on the deck. Justin chose a roof over the docks on 2026-12-21 (decision
-- card); the pieces and their sizes are Claude's choice, after mech bays such as the Shatterdome in Pacific Rim.
--
-- Run it in Studio after the ring's piece swap: `require(dress)(workspace.SoloYard.HangarRing.Docks)`. It uses the
-- pieces uploaded by pieces.luau (ServerStorage.ModulePieces) and puts everything in a `Dressing` model in each dock,
-- so running it again replaces the old one. Nothing it adds has an attribute the game reads.

local AssetService = game:GetService("AssetService")

-- Danny's agent picked these colors in D124: soot steel, worn edge metal, ochre on what moves, warm work light.
local RUST = Color3.fromHex("#242628")
local STEEL = Color3.fromHex("#565451")
local HAZARD = Color3.fromHex("#B77B30")
local LAMP = Color3.fromHex("#FFF1DC") -- whiter than D124's #FFD099, so the mech's paint reads true

-- Roblox lights reach 120 studs at most, so a lamp has to hang this low to light the deck. The first version hung
-- at about 170 studs with a range of 60 and never reached it.
local LAMP_HEIGHT = 95
-- How far out from the dock's middle the lamps hang.
local LAMP_SIDE = 72

local cache = {}
local function piece(name)
	if not cache[name] then
		local id = game:GetService("ServerStorage").ModulePieces:GetAttribute(name)
		assert(id, `{name} has no uploaded mesh`)
		cache[name] = AssetService:CreateMeshPartAsync(Content.fromAssetId(id), {
			CollisionFidelity = Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Automatic,
		})
	end
	local p = cache[name]:Clone()
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	return p
end

-- A piece stretched between two points, `across` wide and `thick` deep. `up` says which way its thin side faces.
local function span(parent, name, a, b, across, thick, color, material, up)
	local p = piece(name)
	local d = b - a
	local x = d.Unit
	local y = (up or Vector3.yAxis):Cross(x)
	y = if y.Magnitude < 0.01 then Vector3.zAxis else y.Unit
	p.CFrame = CFrame.fromMatrix((a + b) / 2, x, x:Cross(y), y)
	p.Size = Vector3.new(d.Magnitude, thick, across)
	p.Color = color
	p.Material = material or Enum.Material.Metal
	p.Parent = parent
	return p
end

local function lamp(parent, at, target, shadows)
	local body = piece("Drum")
	body.CFrame = CFrame.lookAt(at, target) * CFrame.Angles(0, math.rad(90), 0)
	body.Size = Vector3.new(10, 8, 8)
	body.Color = STEEL
	body.Material = Enum.Material.Metal
	body.Parent = parent
	local glow = piece("Disc")
	glow.CFrame = CFrame.lookAt(at + (target - at).Unit * 5.2, target) * CFrame.Angles(0, math.rad(90), 0)
	glow.Size = Vector3.new(0.6, 6.4, 6.4)
	glow.Color = LAMP
	glow.Material = Enum.Material.Neon
	glow.CastShadow = false
	glow.Parent = parent
	local light = Instance.new("SpotLight")
	light.Face = Enum.NormalId.Right
	light.Color = LAMP
	light.Brightness = 10
	light.Range = 120
	light.Angle = 65
	light.Shadows = shadows
	light.Parent = glow
	-- The visible shaft of dusty light under the lamp. It fades out before the deck.
	local aim = (target - at).Unit
	local from, to = Instance.new("Attachment"), Instance.new("Attachment")
	from.Parent, to.Parent = body, body
	from.WorldPosition, to.WorldPosition = at + aim * 6, at + aim * 85
	local shaft = Instance.new("Beam")
	shaft.Attachment0, shaft.Attachment1 = from, to
	shaft.Width0, shaft.Width1 = 6, 70
	shaft.FaceCamera = true
	shaft.LightEmission = 0.6
	shaft.LightInfluence = 0
	shaft.Color = ColorSequence.new(LAMP)
	shaft.Transparency = NumberSequence.new(0.95, 1)
	shaft.Parent = body
end

local function dress(dock, hub)
	local old = dock:FindFirstChild("Dressing")
	if old then
		old:Destroy()
	end
	local spot = dock:FindFirstChild("MechSpot", true)
	assert(spot, `{dock.Name} has no MechSpot`)
	local floor = spot.Position.Y
	-- The dock's own axes: `deep` points out from the ring's hub through the mech spot, `side` runs across the bay.
	local deep = Vector3.new(spot.Position.X - hub.X, 0, spot.Position.Z - hub.Z).Unit
	local side = Vector3.yAxis:Cross(deep)
	-- The dock's extent along those axes, from the corners of its parts.
	local lo, hi = Vector3.new(math.huge, math.huge, math.huge), -Vector3.new(math.huge, math.huge, math.huge)
	for _, d in dock:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 and not (d:FindFirstAncestor("Clutter")) then
			for _, c in { -1, 1 } do
				for _, e in { -1, 1 } do
					for _, f in { -1, 1 } do
						local w = d.CFrame * (d.Size / 2 * Vector3.new(c, e, f)) - spot.Position
						local v = Vector3.new(w:Dot(side), w.Y, w:Dot(deep))
						lo, hi = lo:Min(v), hi:Max(v)
					end
				end
			end
		end
	end
	local wide = hi.X - lo.X
	local long = hi.Z - lo.Z
	local center = Vector3.new(spot.Position.X, floor, spot.Position.Z)
		+ side * (lo.X + hi.X) / 2
		+ deep * (lo.Z + hi.Z) / 2
	local box = { Position = Vector3.new(0, floor + (lo.Y + hi.Y) / 2, 0) }
	local size = Vector3.new(wide, hi.Y - lo.Y, long)
	local top = math.max(box.Position.Y + size.Y / 2 + 24, floor + 230)

	local model = Instance.new("Model")
	model.Name = "Dressing"

	-- Most docks already sit under the Concourse canopy. Look straight up from the deck: if anything covers it, keep
	-- that roof and hang the crane under it instead.
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { dock }
	params.FilterType = Enum.RaycastFilterType.Exclude
	local cover
	for _, o in
		{ Vector3.zero, side * 60 + deep * 60, side * 60 - deep * 60, -side * 60 + deep * 60, -side * 60 - deep * 60 }
	do
		local hit = workspace:Raycast(spot.Position + Vector3.yAxis + o, Vector3.yAxis * 400, params)
		if hit then
			cover = math.min(cover or math.huge, hit.Position.Y - floor)
		end
	end

	-- Roof: girders across the bay every ~60 studs, plates between them, and a dark gap every third bay as a
	-- smoke vent so the roof never reads as one flat lid.
	local girders = math.max(math.floor(long / 60), 2)
	for i = 0, if cover then -1 else girders do
		local z = -long / 2 + long * i / girders
		local a = center + deep * z - side * wide / 2
		local b = center + deep * z + side * wide / 2
		span(
			model,
			"Beam",
			a + Vector3.yAxis * (top - floor - 6),
			b + Vector3.yAxis * (top - floor - 6),
			6,
			12,
			RUST,
			Enum.Material.Metal
		)
		if i < girders and i % 3 ~= 1 then
			local z2 = -long / 2 + long * (i + 1) / girders
			local mid = (z + z2) / 2
			local plate = span(
				model,
				"Armor",
				center + deep * mid - side * wide / 2 + Vector3.yAxis * (top - floor + 1),
				center + deep * mid + side * wide / 2 + Vector3.yAxis * (top - floor + 1),
				long / girders + 2,
				3,
				STEEL,
				Enum.Material.DiamondPlate
			)
			plate.CanCollide = true
		end
	end

	-- Overhead crane: two rails along the bay, a bridge across it over the turntable, a trolley and a hook block.
	local rail = if cover then math.min(top - floor - 18, cover - 17) else top - floor - 18
	for _, s in { -1, 1 } do
		local off = side * s * (wide / 2 - 8)
		span(
			model,
			"Beam",
			center + off - deep * long / 2 + Vector3.yAxis * rail,
			center + off + deep * long / 2 + Vector3.yAxis * rail,
			5,
			9,
			RUST,
			Enum.Material.Metal
		)
	end
	local over = Vector3.new(spot.Position.X, floor, spot.Position.Z) - deep * 20
	for _, d in { -5, 5 } do
		span(
			model,
			"Beam",
			over + deep * d - side * (wide / 2 - 8) + Vector3.yAxis * (rail - 9),
			over + deep * d + side * (wide / 2 - 8) + Vector3.yAxis * (rail - 9),
			5,
			10,
			HAZARD,
			Enum.Material.Metal
		)
	end
	local trolley = piece("Chunk")
	trolley.CFrame = CFrame.fromMatrix(over + side * 18 + Vector3.yAxis * (rail - 16), side, Vector3.yAxis, -deep)
	trolley.Size = Vector3.new(18, 9, 16)
	trolley.Color = HAZARD
	trolley.Material = Enum.Material.Metal
	trolley.Parent = model
	local hookAt = over + side * 18 + Vector3.yAxis * 120
	for _, d in { -2.5, 2.5 } do
		span(
			model,
			"Rod",
			hookAt + deep * d,
			over + side * 18 + deep * d + Vector3.yAxis * (rail - 20),
			1,
			1,
			STEEL,
			Enum.Material.Metal,
			side
		)
	end
	local block = piece("Drum")
	block.CFrame = CFrame.fromMatrix(hookAt, side, Vector3.yAxis, -deep)
	block.Size = Vector3.new(8, 10, 10)
	block.Color = HAZARD
	block.Parent = model

	-- Work lights: four lamps on long rods from the crane rails, just outside the turntable. Only two of them cast
	-- shadows, from opposite corners, because shadows are what a light costs most.
	local deck = Vector3.new(spot.Position.X, floor, spot.Position.Z)
	for _, s in { -1, 1 } do
		for _, d in { -45, 45 } do
			-- Inside the catwalks (82 studs out) and outside the 120-stud build square, so a lamp never sits in the
			-- pilot's ladder or walkway and never inside a docked mech. A short arm carries the rod out to the rail.
			local foot = deck + side * s * LAMP_SIDE + deep * d
			local at = foot + Vector3.yAxis * LAMP_HEIGHT
			span(
				model,
				"Rod",
				at + Vector3.yAxis * 4,
				foot + Vector3.yAxis * rail,
				1.4,
				1.4,
				STEEL,
				Enum.Material.Metal,
				side
			)
			span(
				model,
				"Rod",
				foot + Vector3.yAxis * rail,
				deck + side * s * (wide / 2 - 8) + deep * d + Vector3.yAxis * rail,
				1.4,
				1.4,
				STEEL,
				Enum.Material.Metal,
				deep
			)
			lamp(model, at, deck + side * s * 34 + deep * d * 0.6, s * d > 0)
		end
	end

	model.Parent = dock
	return #model:GetChildren()
end

return function(docks)
	local hub, n = Vector3.zero, 0
	for _, dock in docks:GetChildren() do
		local spot = dock:FindFirstChild("MechSpot", true)
		if spot then
			hub += spot.Position
			n += 1
		end
	end
	hub /= n
	local total = 0
	for i, dock in docks:GetChildren() do
		total += dress(dock, hub)
		if i % 4 == 0 then
			task.wait()
		end
	end
	return `{total} pieces in {#docks:GetChildren()} docks`
end
