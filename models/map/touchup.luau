--!nocheck
-- What Danny's agent asked for after judging the arena from the cockpit (D112 and D171 in docs/HANDOFF.md), added to the
-- fill and the props that already stand:
--
-- - the top of each car stack gets a buckled roof, and one side two wheels, so it reads as crushed cars and not as blocks
-- - each pylon gets a light torn flange near its top, turned a different way each time, so it doesn't read as a post when
--   its arm disappears against the sky
-- - each scrap heap gets an uneven skirt of sheets and girders, so the same mound doesn't show from above
--
-- Run it once in Studio, after dressing.luau and cover.luau: `require(...)(seed)`. Running it again replaces its pieces.
-- Mechs drive through them. The sizes are Claude's choice, for Danny's agent to judge.

local AssetService = game:GetService("AssetService")

local MARK = "Touchup"
-- Light enough to stand out against the night sky and the brown hills.
local TORN = Color3.fromRGB(176, 166, 148)
local RUBBER = Color3.fromRGB(38, 38, 40)

return function(seed)
	local arena = workspace.SoloYard.Arena
	local random = Random.new(seed or 1)
	local ids = game:GetService("ServerStorage").ModulePieces
	local cache = {}
	local function put(model, name, size, frame, like, color)
		cache[name] = cache[name]
			or AssetService:CreateMeshPartAsync(Content.fromAssetId(ids:GetAttribute(name)), {
				CollisionFidelity = Enum.CollisionFidelity.Box,
				RenderFidelity = Enum.RenderFidelity.Automatic,
			})
		local part = cache[name]:Clone()
		part.Name = name
		part.Size = size
		part.CFrame = frame
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
		part.Color = color or like.Color
		part.Material = like.Material
		part.MaterialVariant = like.MaterialVariant
		part:SetAttribute("YardPiece", name)
		part:SetAttribute(MARK, true)
		part.Parent = model
	end

	for _, d in arena:GetDescendants() do
		if d:GetAttribute(MARK) then
			d:Destroy()
		end
	end

	local down = RaycastParams.new()
	down.FilterType = Enum.RaycastFilterType.Include
	down.FilterDescendantsInstances = { workspace.Terrain }

	local counts = { stack = 0, pylon = 0, heap = 0 }
	local build = {}
	function build.stack(model)
		local parts = model:GetChildren()
		table.sort(parts, function(a, b)
			return a.Position.Y < b.Position.Y
		end)
		local top, side = parts[#parts], parts[math.max(1, #parts - 1)]
		-- Two sheets that meet in a crumpled ridge.
		for _, way in { -1, 1 } do
			put(
				model,
				if way > 0 then "SheetA" else "SheetB",
				Vector3.new(top.Size.X * 0.62, 7, top.Size.Z * 1.08),
				top.CFrame
					* CFrame.new(way * top.Size.X * 0.24, top.Size.Y / 2 + 4, 0)
					* CFrame.Angles(random:NextNumber(-0.12, 0.12), 0, -way * random:NextNumber(0.2, 0.45)),
				top
			)
		end
		-- A pair of wheels, half sunk into the long side. A tire's axle is its X.
		local wheel = math.min(side.Size.Y * 0.7, 17)
		for _, way in { -1, 1 } do
			put(
				model,
				"Tire",
				Vector3.new(wheel * 0.45, wheel, wheel),
				side.CFrame
					* CFrame.new(way * side.Size.X * 0.29, -side.Size.Y * 0.12, side.Size.Z / 2)
					* CFrame.Angles(0, math.pi / 2, 0),
				side,
				RUBBER
			)
		end
	end
	function build.pylon(model)
		local mast = model:FindFirstChild("Beam")
		-- The mast's long side is its X, and its top is the end that points up.
		local up = if mast.CFrame.XVector.Y > 0 then 1 else -1
		local s = random:NextNumber(34, 52)
		put(
			model,
			if random:NextNumber() < 0.5 then "SheetA" else "SheetB",
			Vector3.new(s, s * 0.22, s * 0.55),
			mast.CFrame
				* CFrame.new(up * mast.Size.X * random:NextNumber(0.3, 0.46), 0, 0)
				* CFrame.Angles(random:NextNumber(0, 2 * math.pi), 0, 0)
				* CFrame.new(0, 0, s * 0.3)
				* CFrame.Angles(random:NextNumber(-0.5, 0.5), 0, random:NextNumber(-0.7, 0.7)),
			mast,
			TORN
		)
	end
	function build.heap(model)
		local mound = model:FindFirstChild("Lump")
		local reach = mound.Size.X * 0.5
		-- Most of the skirt lies on one side, so no two mounds have the same outline.
		local toward = random:NextNumber(0, 2 * math.pi)
		for _ = 1, random:NextInteger(3, 6) do
			local a = toward + random:NextNumber(-1.3, 1.3)
			local r = reach * random:NextNumber(0.9, 1.5)
			local x, z = mound.Position.X + math.cos(a) * r, mound.Position.Z + math.sin(a) * r
			local hit = workspace:Raycast(Vector3.new(x, mound.Position.Y + 300, z), Vector3.new(0, -900, 0), down)
			if hit then
				local s = random:NextNumber(35, 70)
				local girder = random:NextNumber() < 0.3
				put(
					model,
					if girder then "Girder" elseif random:NextNumber() < 0.5 then "SheetA" else "SheetB",
					Vector3.new(s, s * (if girder then 0.35 else 0.2), s * (if girder then 0.45 else 0.7)),
					CFrame.new(hit.Position + Vector3.new(0, s * 0.05, 0))
						* CFrame.Angles(
							random:NextNumber(-0.35, 0.35),
							random:NextNumber(0, 2 * math.pi),
							random:NextNumber(-0.35, 0.35)
						),
					mound
				)
			end
		end
	end

	local models = arena.Dressing:GetChildren()
	table.move(arena.Cover.Props:GetChildren(), 1, #arena.Cover.Props:GetChildren(), #models + 1, models)
	for index, model in models do
		if model:IsA("Model") and build[model.Name] then
			build[model.Name](model)
			counts[model.Name] += 1
		end
		if index % 100 == 0 then
			task.wait()
		end
	end
	return `{counts.stack} stacks, {counts.pylon} pylons and {counts.heap} heaps touched up`
end
