-- Test only. Shows the new pictures of rock and ground in the view that the camera has right now, from memory, so nothing gets uploaded.
-- Roblox's ground materials only take uploaded pictures, but a mesh takes one from memory. So this lays thin sheets over what the camera
-- sees: it follows the terrain and the rocks, keeps their colors, and gets the same light and shadows.
-- workspace:SetAttribute("MapSheet", "rock") covers the rock, "all" the ground too, and "off" takes the sheets away. It says SHEET OK
-- when it is done. The camera has to stay where it is in between.
-- "over" is the same relief with hand-painted color and edges on top, "paint" is all hand-painted: painted pictures without relief, and
-- brush light on the edges of the rock. Both cover rock and ground.
local AssetService, EncodingService = game:GetService("AssetService"), game:GetService("EncodingService")
local HERE, SHARED = script.Parent, 125952188173765
local SIZE = Vector2.new(1024, 1024)
-- The picture of each material, its normal map, and how many studs it covers.
local ROCK = { "color", "normal" }
local EARTH, SNOW, MEADOW = { "earth", "earthnormal" }, { "snow", "snownormal" }, { "meadow", "meadownormal" }
local KINDS = {
	[Enum.Material.Rock] = { ROCK, 320 },
	[Enum.Material.Slate] = { ROCK, 272 },
	[Enum.Material.Basalt] = { ROCK, 288 },
	[Enum.Material.Limestone] = { ROCK, 300 },
	[Enum.Material.Sand] = { EARTH, 240 },
	[Enum.Material.Ground] = { EARTH, 290 },
	[Enum.Material.Mud] = { EARTH, 260 },
	[Enum.Material.Salt] = { EARTH, 250 },
	[Enum.Material.Sandstone] = { EARTH, 230 },
	[Enum.Material.Cobblestone] = { EARTH, 220 },
	[Enum.Material.Snow] = { SNOW, 240 },
	[Enum.Material.LeafyGrass] = { MEADOW, 240 },
	[Enum.Material.Grass] = { MEADOW, 250 },
}
-- The hand-painted pictures for the looks "over" and "paint", and how strong the painter's light on the edges is.
local PAINTED = {
	over = { [ROCK] = { "overrock", "softrock" }, [EARTH] = { "overearth", "softearth" }, strong = 0.6 },
	paint = { [ROCK] = { "paintrock" }, [EARTH] = { "paintearth" }, strong = 1 },
}
-- Colors on the corners of a mesh only make it darker, so the edges get their extra light from the tint.
local BRIGHTER = 1.3
local ACROSS, DOWN, FAR, MOST = 384, 216, 9000, 18000
local BLOCK = 1000
-- White all over (FxImages.Glow), so nothing shines.
local WHITE = "rbxassetid://79931591872664"
local made = {}

local function picture(name)
	if not made[name] then
		local all = {}
		for index = 1, #HERE[name]:GetChildren() do
			all[index] = HERE[name][tostring(index)].Value
		end
		local image = AssetService:CreateEditableImage({ Size = SIZE })
		local packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(all)))
		image:WritePixelsBuffer(
			Vector2.zero,
			SIZE,
			EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
		)
		made[name] = image
	end
	return Content.fromObject(made[name])
end

-- What a ray hits, if it is ground or rock.
local function seen(camera, x, y, word, params)
	local view = camera.ViewportSize
	local ray = camera:ViewportPointToRay(x / ACROSS * view.X, y / DOWN * view.Y)
	local hit = workspace:Raycast(ray.Origin, ray.Direction * FAR, params)
	if not hit then
		return nil
	end
	local isTerrain = hit.Instance == workspace.Terrain
	local kind = KINDS[hit.Material]
	if not kind or not (isTerrain or hit.Instance:IsA("MeshPart")) or (word == "rock" and kind[1] ~= ROCK) then
		return nil
	end
	local color = if isTerrain then workspace.Terrain:GetMaterialColor(hit.Material) else hit.Instance.Color
	return {
		at = hit.Position - ray.Direction * math.max(0.3, hit.Distance * 0.0016),
		far = hit.Distance,
		normal = hit.Normal,
		color = color,
		material = hit.Material,
	}
end

-- What a painter adds at a corner that sticks out (bent is 1) or lies in a hollow (-1): warm light, or cool shade.
local function brushed(bent, strong)
	local edge, hollow = math.clamp(bent, 0, 1) * strong, math.clamp(-bent, 0, 1) * strong
	local function channel(light, shade)
		return ((1 + light * edge) * (1 - shade * hollow) / BRIGHTER) ^ (1 / 2.2)
	end
	return Color3.new(channel(0.3, 0.42), channel(0.28, 0.4), channel(0.2, 0.28))
end

local function brighter(color)
	local up = BRIGHTER ^ (1 / 2.2)
	return Color3.new(math.min(color.R * up, 1), math.min(color.G * up, 1), math.min(color.B * up, 1))
end

local function sheet(folder, group, look)
	local mesh = AssetService:CreateEditableMesh()
	local number, middle = 0, group.corners[1][1].at
	-- Neighboring squares share their corners: with four of its own for each, a sheet had too many normals for Roblox.
	local known: { [any]: { number } } = {}
	local function corner(it): { number }
		local ids = known[it]
		if not ids then
			local p = it.at
			local uv = if group.axis == 2
				then Vector2.new(p.X, p.Z)
				elseif group.axis == 1 then Vector2.new(p.Z, -p.Y)
				else Vector2.new(p.X, -p.Y)
			ids = {
				mesh:AddVertex(p - middle),
				mesh:AddNormal(it.smooth or it.normal),
				mesh:AddUV(uv / group.studs),
				if look then mesh:AddColor(brushed(it.bent, look.strong), 1) else 0,
			}
			known[it] = ids
		end
		return ids
	end
	for _, four in group.corners do
		for _, three in { { 1, 2, 3 }, { 1, 3, 4 } } do
			local a, b, c = corner(four[three[1]]), corner(four[three[2]]), corner(four[three[3]])
			local face = mesh:AddTriangle(a[1], b[1], c[1])
			mesh:SetFaceNormals(face, { a[2], b[2], c[2] })
			mesh:SetFaceUVs(face, { a[3], b[3], c[3] })
			if look then
				mesh:SetFaceColors(face, { a[4], b[4], c[4] })
			end
			number += 1
		end
	end
	local part = AssetService:CreateMeshPartAsync(Content.fromObject(mesh), {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	part.Anchored, part.CastShadow = true, false
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.Material, part.Color = Enum.Material.Rock, Color3.new(1, 1, 1)
	-- A part stands on the middle of its mesh.
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, four in group.corners do
		for _, corner in four do
			low, high = low:Min(corner.at), high:Max(corner.at)
		end
	end
	part.Position = (low + high) / 2
	local pictures = if look then look[group.pictures] or group.pictures else group.pictures
	local skin = Instance.new("SurfaceAppearance")
	skin.ColorMapContent = picture(pictures[1])
	if pictures[2] then
		skin.NormalMapContent = picture(pictures[2])
	end
	skin.AlphaMode = Enum.AlphaMode.TintMask
	skin.Color = if look then brighter(group.color) else group.color
	skin.RoughnessMap = WHITE
	skin.Parent = part
	part.Parent = folder
	return number
end

local function cover(word)
	local camera, params = workspace.CurrentCamera, RaycastParams.new()
	params.FilterType, params.IgnoreWater = Enum.RaycastFilterType.Exclude, true
	local grid = table.create(DOWN + 1)
	for y = 0, DOWN do
		grid[y] = table.create(ACROSS + 1)
		for x = 0, ACROSS do
			grid[y][x] = seen(camera, x, y, word, params) or false
		end
		if y % 20 == 0 then
			task.wait()
		end
	end
	-- Roblox shades the terrain softly from cell to cell, and a ray only tells the slope of one triangle.
	for y = 0, DOWN do
		for x = 0, ACROSS do
			local corner = grid[y][x]
			if corner then
				local sum, bent, count = Vector3.zero, 0, 0
				for b = math.max(y - 2, 0), math.min(y + 2, DOWN) do
					for a = math.max(x - 2, 0), math.min(x + 2, ACROSS) do
						local other = grid[b][a]
						if
							other
							and (other.at - corner.at).Magnitude < 40
							and other.normal:Dot(corner.normal) > 0.7
						then
							sum += other.normal
						end
						-- Neighbors that lie below its own slope: the corner sticks out. Only rock gets brush light.
						local way = other and other.at - corner.at
						if way and way.Magnitude > 0.1 and way.Magnitude < 60 then
							bent -= way.Unit:Dot(corner.normal)
							count += 1
						end
					end
				end
				local isRock = KINDS[corner.material][1] == ROCK
				corner.bent = if isRock and count > 4 then bent / count * 3 else 0
				corner.smooth = if sum.Magnitude > 0 then sum.Unit else corner.normal
			end
		end
	end
	local groups, squares = {}, 0
	for y = 0, DOWN - 1 do
		for x = 0, ACROSS - 1 do
			local a, b, c, d = grid[y][x], grid[y + 1][x], grid[y + 1][x + 1], grid[y][x + 1]
			if not (a and b and c and d) then
				continue
			end
			-- Not across the edge of something that stands in front.
			local near, far = math.min(a.far, b.far, c.far, d.far), math.max(a.far, b.far, c.far, d.far)
			local up = (a.normal + b.normal + c.normal + d.normal) / 4
			if far - near > 30 + near * 0.14 / math.max(0.12, math.abs(up:Dot(camera.CFrame.LookVector))) then
				continue
			end
			local axis = if math.abs(up.Y) > 0.62 then 2 elseif math.abs(up.X) > math.abs(up.Z) then 1 else 3
			local kind = KINDS[a.material]
			-- A mesh may be 2,048 studs long at most, so each block of the map gets sheets of its own.
			local most = a.at:Max(b.at):Max(c.at):Max(d.at) - a.at:Min(b.at):Min(c.at):Min(d.at)
			if math.max(most.X, most.Y, most.Z) > 500 then
				continue
			end
			local block = Vector3.new(a.at.X // BLOCK, a.at.Y // BLOCK, a.at.Z // BLOCK)
			local key = `{a.material.Name} {axis} {a.color:ToHex()} {block}`
			local group = groups[key]
			if not group or #group.corners * 2 >= MOST then
				group = { corners = {}, axis = axis, studs = kind[2], pictures = kind[1], color = a.color }
				groups[key] = group
				table.insert(groups, group)
			end
			table.insert(group.corners, { a, b, c, d })
			squares += 1
		end
	end
	assert(squares > 0, "the camera sees no ground and no rock")
	local folder = Instance.new("Folder")
	folder.Name = "MapSheets"
	local count = 0
	for _, group in ipairs(groups) do
		if #group.corners >= 4 then
			sheet(folder, group, PAINTED[word])
			count += 1
			task.wait()
		end
	end
	folder.Parent = workspace
	return squares, count
end

workspace:GetAttributeChangedSignal("MapSheet"):Connect(function()
	local word = workspace:GetAttribute("MapSheet")
	if not word or game.PlaceId == SHARED or not workspace:GetAttribute("ArenaTrial") then
		return
	end
	workspace:SetAttribute("MapSheet", nil)
	local before = workspace:FindFirstChild("MapSheets")
	if before then
		before:Destroy()
	end
	if word == "off" then
		print("SHEET OK off")
		return
	end
	local started = os.clock()
	local ok, squares, count = pcall(cover, word)
	if ok then
		print(`SHEET OK {word}, {squares} squares in {count} sheets, {math.round(os.clock() - started)} s`)
	else
		print(`SHEET WRONG {squares}`)
	end
end)
print("SHEET is there and waits")
