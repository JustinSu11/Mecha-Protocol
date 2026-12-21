--!nocheck
-- Puts signs of work around every hangar dock, so it reads as a busy prison yard and not an empty showroom: fuel
-- drums, stacked scrap, cable runs and crates on both sides of the turntable, and welding sparks under the crane hook.
-- After the Shatterdome in Pacific Rim, whose bays were dirtied because the first version was "too clean"
-- (docs/maps/hangar.md). Which props and where are Claude's choices, for Danny's agent to judge (D124).
--
-- Props are Metal, not CorrodedMetal: on pieces this size its pattern reads as stone up close.
-- Run it in Studio after dress.luau: `require(clutter)(workspace.SoloYard.HangarRing.Docks)`. Everything goes in a
-- `Clutter` model in each dock, so running it again replaces it. A prop that would overlap anything is left out.

local AssetService = game:GetService("AssetService")

local RUST = Color3.fromRGB(92, 58, 38)
local GRIME = Color3.fromRGB(46, 44, 40)
local HAZARD = Color3.fromRGB(176, 128, 30)
local OLIVE = Color3.fromRGB(64, 66, 48)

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
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = true
	return p
end

local function free(cf, size, ignore)
	local params = OverlapParams.new()
	params.FilterDescendantsInstances = ignore
	params.FilterType = Enum.RaycastFilterType.Exclude
	return #workspace:GetPartBoundsInBox(cf * CFrame.new(0, 0.6, 0), size - Vector3.new(0.5, 1.2, 0.5), params) == 0
end

-- Places a prop of `size` resting on the floor at `cf`, if the space is free.
local function put(model, ignore, name, cf, size, color, material, collide)
	local at = cf * CFrame.new(0, size.Y / 2, 0)
	if not free(at, size, ignore) then
		return nil
	end
	local p = piece(name)
	p.Size = size
	p.CFrame = at
	p.Color = color
	p.Material = material or Enum.Material.Metal
	p.CanCollide = collide ~= false
	p.Parent = model
	return p
end

local function drums(model, ignore, base, r)
	for i = 0, 5 do
		local a = i * 1.15 + r:NextNumber(0, 0.4)
		local radius = if i == 5 then 0 else 7
		local c = base * CFrame.new(math.cos(a) * radius, 4.5, math.sin(a) * radius)
		if free(c, Vector3.new(7, 9, 7), ignore) then
			-- Barrel pieces lie along their X axis, so stand them up.
			local p = piece("Barrel")
			p.Size = Vector3.new(9, 6.5, 6.5)
			p.CFrame = c * CFrame.Angles(0, r:NextNumber(0, 6.28), math.pi / 2)
			p.Color = ({ RUST, HAZARD, OLIVE })[i % 3 + 1]
			p.Material = Enum.Material.Metal
			p.CanCollide = true
			p.Parent = model
		end
	end
end

local function scrap(model, ignore, base, r)
	local y = 0
	for i = 1, 6 do
		local name = ({ "SheetA", "SheetB", "Girder", "Lump", "SheetA", "Pipe" })[i]
		local size = Vector3.new(r:NextNumber(14, 26), r:NextNumber(2, 5), r:NextNumber(8, 14))
		local p = piece(name)
		p.Size = size
		p.CFrame = base
			* CFrame.new(r:NextNumber(-4, 4), y + size.Y / 2, r:NextNumber(-4, 4))
			* CFrame.Angles(r:NextNumber(-0.15, 0.15), r:NextNumber(0, 6.28), r:NextNumber(-0.2, 0.2))
		p.Color = if i % 3 == 0 then GRIME else RUST
		p.Material = Enum.Material.Metal
		p.CanCollide = true
		if i == 1 and not free(p.CFrame, size, ignore) then
			p:Destroy()
			return
		end
		p.Parent = model
		y += size.Y * 0.7
	end
end

local function crates(model, ignore, base)
	local a = put(model, ignore, "Chunk", base, Vector3.new(14, 10, 10), OLIVE)
	local b = put(
		model,
		ignore,
		"Chunk",
		base * CFrame.new(15, 0, 1) * CFrame.Angles(0, 0.1, 0),
		Vector3.new(12, 9, 10),
		GRIME
	)
	if not (a and b) then
		return
	end
	local top = piece("Chunk")
	top.Size = Vector3.new(12, 8, 9)
	top.CFrame = base * CFrame.new(5, 14, 0) * CFrame.Angles(0, -0.2, 0)
	top.Color = HAZARD
	top.Material = Enum.Material.Metal
	top.Parent = model
end

-- A fat power cable from the rig to the wall, laid in a few slack segments.
local function cable(model, from, to, r)
	local last = from
	for i = 1, 5 do
		local nxt = from:Lerp(to, i / 5) + Vector3.new(r:NextNumber(-4, 4), 0, r:NextNumber(-4, 4))
		if i == 5 then
			nxt = to
		end
		local d = nxt - last
		local p = piece("Pipe")
		p.Size = Vector3.new(d.Magnitude + 1.5, 2.2, 2.2)
		p.CFrame = CFrame.lookAt((last + nxt) / 2 + Vector3.yAxis * 1.1, nxt + Vector3.yAxis * 1.1)
			* CFrame.Angles(0, math.pi / 2, 0)
		p.Color = Color3.fromRGB(26, 26, 26)
		p.Material = Enum.Material.Rubber
		p.CanCollide = false
		p.Parent = model
		last = nxt
	end
end

local function sparks(at, parent)
	-- An Attachment only works under a BasePart, so hang it from a hidden anchor.
	local anchor = Instance.new("Part")
	anchor.Name = "SparkAnchor"
	anchor.Size = Vector3.one
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.CastShadow = false
	anchor.Position = at
	anchor.Parent = parent
	local a = Instance.new("Attachment")
	a.Name = "Sparks"
	a.Parent = anchor
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	e.Color = ColorSequence.new(Color3.fromRGB(255, 210, 120), Color3.fromRGB(255, 120, 40))
	e.LightEmission = 1
	e.Size = NumberSequence.new(1.6, 0)
	e.Lifetime = NumberRange.new(0.5, 1.1)
	e.Speed = NumberRange.new(18, 36)
	e.SpreadAngle = Vector2.new(70, 70)
	e.Acceleration = Vector3.new(0, -60, 0)
	e.Rate = 35
	e.Parent = a
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 170, 90)
	light.Range = 30
	light.Brightness = 2.5
	light.Parent = a
end

local function clutter(dock, hub)
	local old = dock:FindFirstChild("Clutter")
	if old then
		old:Destroy()
	end
	local spot = dock:FindFirstChild("MechSpot", true)
	local rig = dock:FindFirstChild("Rig", true)
	local floor = spot.Position.Y
	local deep = Vector3.new(spot.Position.X - hub.X, 0, spot.Position.Z - hub.Z).Unit
	local side = Vector3.yAxis:Cross(deep)
	local center = Vector3.new(spot.Position.X, floor, spot.Position.Z)
	local r = Random.new(#dock.Name * 97 + string.byte(dock.Name, -1))
	local model = Instance.new("Model")
	model.Name = "Clutter"
	model.Parent = dock
	local ignore = { model }
	local function at(s, d)
		return CFrame.lookAt(center + side * s + deep * d, center + side * s + deep * (d + 1))
	end
	for _, s in { -1, 1 } do
		drums(model, ignore, at(s * 112, -30), r)
		scrap(model, ignore, at(s * 118, 28), r)
		crates(model, ignore, at(s * 100, 62))
	end
	if rig then
		local foot = Vector3.new(rig.Position.X, floor, rig.Position.Z)
		cable(model, foot, center + side * 130 + deep * (foot - center):Dot(deep), r)
	end
	-- The hook block is the lowest piece of the crane dressing.
	local hook
	for _, p in (dock:FindFirstChild("Dressing") or model):GetChildren() do
		if p:IsA("BasePart") and (not hook or p.Position.Y < hook.Position.Y) then
			hook = p
		end
	end
	sparks(if hook then hook.Position - Vector3.yAxis * (hook.Size.Y / 2 + 1) else center + Vector3.yAxis * 100, model)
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
		total += clutter(dock, hub)
		if i % 4 == 0 then
			task.wait()
		end
	end
	return `{total} props in {#docks:GetChildren()} docks`
end
