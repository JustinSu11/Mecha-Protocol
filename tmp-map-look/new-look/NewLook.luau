-- Test only. The new sand and rock on Dry Dock after `MapLook` built it, all from memory, so nothing gets uploaded. pack_new.py makes
-- the data. The attribute MapNew of Workspace:
-- "on"                  the rocks get their own pictures with bumps, and the stones and the terrain their new colors
-- "ground <r> <g> <b>"  lays the new pictures over the ground that the camera sees, for a picture. Again for each view, after the camera
--                       stands where it stays. The three numbers are optional and say how light the ground is, each from 0 to 1.
-- "rock <r> <g> <b>"    how light the rocks are
-- "off"                 takes all of that away
-- Each run ends with a line NEWLOOK OK or NEWLOOK WRONG.
local AssetService, EncodingService = game:GetService("AssetService"), game:GetService("EncodingService")
local HERE, SHARED = script.Parent, 125952188173765
local made: { [string]: { { part: MeshPart, middle: Vector3 } } }, pictures, undo = {}, {}, {}
local skins: { SurfaceAppearance }, meshes: { EditableMesh } = {}, {}
-- Points of the view to the side and down, how far a ray goes, squares in one sheet, and studs in one block.
local ACROSS, DOWN, FAR, MOST, BLOCK = 800, 450, 9000, 4900, 1000
local RING = {
	{ 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 0.7, 0.7 }, { -0.7, 0.7 }, { 0.7, -0.7 }, { -0.7, -0.7 },
	{ 0.5, 0 }, { -0.5, 0 }, { 0, 0.5 }, { 0, -0.5 },
}

local function data(name): buffer
	local all = {}
	for index = 1, #HERE[name]:GetChildren() do
		all[index] = HERE[name][tostring(index)].Value
	end
	local packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(all)))
	return EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
end

-- The three colors lie one after the other in the data, which packs much smaller.
-- A picture from memory has no smaller copies for far away, as an uploaded one has, so thin cracks turn into dots there. With `less`, each point
-- is the mean of that many points across and down.
local function picture(name, size, less: number?): any
	local by = less or 1
	local key = `{name} {by}`
	if not pictures[key] then
		local from, side = data(name), size // by
		local all = buffer.create(side * side * 4)
		buffer.fill(all, 0, 255)
		for channel = 0, 2 do
			local start = channel * size * size
			for row = 0, side - 1 do
				for column = 0, side - 1 do
					local first, sum = start + row * by * size + column * by, 0
					for down = 0, by - 1 do
						for across = 0, by - 1 do
							sum += buffer.readu8(from, first + down * size + across)
						end
					end
					buffer.writeu8(all, (row * side + column) * 4 + channel, sum // (by * by))
				end
			end
		end
		local image = AssetService:CreateEditableImage({ Size = Vector2.new(side, side) })
		image:WritePixelsBuffer(Vector2.zero, Vector2.new(side, side), all)
		pictures[key] = image
	end
	return Content.fromObject(pictures[key])
end

-- A mesh part with its middle at the middle of its corners.
-- White is fully rough. From an uploaded picture some rocks shone like wet clay.
local function matte()
	if not pictures.matte then
		local image = AssetService:CreateEditableImage({ Size = Vector2.new(16, 16) })
		local all = buffer.create(16 * 16 * 4)
		buffer.fill(all, 0, 255)
		image:WritePixelsBuffer(Vector2.zero, Vector2.new(16, 16), all)
		pictures.matte = image
	end
	return Content.fromObject(pictures.matte)
end

local function shaped(name, size): (MeshPart, Vector3)
	local from = data(`mesh_{name}`)
	local corners, faces = buffer.readu32(from, 0), buffer.readu32(from, 4)
	local mesh = AssetService:CreateEditableMesh()
	local places, normals, spots = table.create(corners), table.create(corners), table.create(corners)
	-- Studio draws the mesh around its own zero, so the corners have to lie around the middle of the piece.
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for index = 0, corners - 1 do
		local at = 8 + index * 32
		local place = Vector3.new(buffer.readf32(from, at), buffer.readf32(from, at + 4), buffer.readf32(from, at + 8))
		low, high = low:Min(place), high:Max(place)
	end
	local middle = (low + high) / 2
	for index = 1, corners do
		local at = 8 + (index - 1) * 32
		local function read(skip)
			return buffer.readf32(from, at + skip * 4)
		end
		places[index] = mesh:AddVertex(Vector3.new(read(0), read(1), read(2)) - middle)
		normals[index] = mesh:AddNormal(Vector3.new(read(3), read(4), read(5)))
		spots[index] = mesh:AddUV(Vector2.new(read(6), read(7)))
	end
	for index = 1, faces do
		local at = 8 + corners * 32 + (index - 1) * 6
		local a = buffer.readu16(from, at) + 1
		local b = buffer.readu16(from, at + 2) + 1
		local c = buffer.readu16(from, at + 4) + 1
		if a ~= b and b ~= c and a ~= c then
			local face = mesh:AddTriangle(places[a], places[b], places[c])
			mesh:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
			mesh:SetFaceUVs(face, { spots[a], spots[b], spots[c] })
		end
	end
	local part = AssetService:CreateMeshPartAsync(Content.fromObject(mesh), {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	part.Name = "NewRock"
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.Material, part.Color = Enum.Material.Plastic, Color3.new(1, 1, 1)
	local skin = Instance.new("SurfaceAppearance")
	skin.ColorMapContent = picture(`image_{name}`, size)
	skin.NormalMapContent = picture(`bumps_{name}`, size)
	skin.RoughnessMapContent = matte()
	skin.Parent = part
	return part, middle
end

local function set(thing, values)
	local before = {}
	for key, value in values do
		before[key] = thing[key]
		thing[key] = value
	end
	table.insert(undo, function()
		for key, value in before do
			thing[key] = value
		end
	end)
end

local function rocks(plan, folder): number
	local count, waited, kinds = 0, os.clock(), {}
	for name, look in plan.models do
		kinds[look.mesh] = name
	end
	-- By the name of the mesh, because a rock can also be a piece of something larger.
	for _, like in folder:GetDescendants() do
		local name = if like:IsA("MeshPart") then kinds[like.Name] else nil
		if not name then
			continue
		end
		local model, look = like.Parent, plan.models[name]
		if not made[name] then
			made[name] = {}
			for _, page in look.pages do
				local part, middle = shaped(page[1], page[2])
				table.insert(made[name], { part = part, middle = middle })
				task.wait()
			end
		end
		-- How large this one stands there, from the mesh that it had before.
		local scale = like.Size / look.size
		local home = like.CFrame * CFrame.new(look.middle * -scale)
		for _, part in model:GetChildren() do
			if part:IsA("MeshPart") and look.names[part.Name] and part.Transparency < 1 then
				set(part, { Transparency = 1, CastShadow = false })
			end
		end
		for _, piece in made[name] do
			local part = piece.part:Clone()
			part.Size *= scale
			-- The caps of the rocks lie on them with an open edge.
			part.DoubleSided = true
			part.CFrame = home * CFrame.new(piece.middle * scale)
			part.Parent = model
			table.insert(skins, part:FindFirstChildOfClass("SurfaceAppearance"))
			table.insert(undo, function()
				part:Destroy()
			end)
			count += 1
		end
		if os.clock() - waited > 0.5 then
			task.wait()
			waited = os.clock()
		end
	end
	return count
end

local function coded(value): number
	value = math.clamp(value, 0, 1)
	return if value <= 0.0031308 then value * 12.92 else 1.055 * value ^ (1 / 2.4) - 0.055
end

local function linear(value): number
	return if value <= 0.04045 then value / 12.92 else ((value + 0.055) / 1.055) ^ 2.4
end

-- The terrain under the sheets: about their color, because it still shows in the thin gaps and far away.
local function under(plan)
	for name, look in plan.ground do
		local material = (Enum.Material :: any)[name]
		local before = workspace.Terrain:GetMaterialColor(material)
		table.insert(undo, function()
			workspace.Terrain:SetMaterialColor(material, before)
		end)
		workspace.Terrain:SetMaterialColor(material, Color3.new(coded(look.under[1]), coded(look.under[2]), coded(look.under[3])))
	end
end

-- The camera's view as a grid of points on the terrain, also behind whatever stands in front of it.
local function points(): { { any } }
	local camera, params = workspace.CurrentCamera, RaycastParams.new()
	params.FilterType, params.IgnoreWater = Enum.RaycastFilterType.Include, true
	params.FilterDescendantsInstances = { workspace.Terrain }
	local others = RaycastParams.new()
	others.FilterType, others.IgnoreWater = Enum.RaycastFilterType.Exclude, true
	-- The mechs stand on what counts here, and a ray through their legs would miss it.
	others.FilterDescendantsInstances = { workspace.Terrain, workspace:FindFirstChild("LookCast") or workspace.Terrain }
	local view, grid = camera.ViewportSize, table.create(DOWN + 1)
	for y = 0, DOWN do
		local row = table.create(ACROSS + 1)
		for x = 0, ACROSS do
			local ray = camera:ViewportPointToRay(x / ACROSS * view.X, y / DOWN * view.Y)
			local hit = workspace:Raycast(ray.Origin, ray.Direction * FAR, params)
			if not hit then
				row[x] = false
				continue
			end
			-- What lies on the ground, such as a platform, stays in front of the sheet.
			local on = workspace:Raycast(ray.Origin, ray.Direction.Unit * hit.Distance, others)
			row[x] = {
				at = hit.Position,
				up = hit.Position,
				way = ray.Direction.Unit,
				room = if on then math.max((hit.Distance - on.Distance) / 2, 0.02) else math.huge,
				far = hit.Distance,
				normal = hit.Normal,
				smooth = hit.Normal,
				name = hit.Material.Name,
				x = x,
				y = y,
			}
		end
		grid[y] = row
		if y % 10 == 0 then
			task.wait()
		end
	end
	return grid
end

-- The sheet lies about half a stud over the ground, more far away. A look along the ground needs a longer step to the camera for that. A point
-- beside a platform has no more room than its neighbor under it, or the square between them comes up through the edge.
local function raise(grid)
	for y = 0, DOWN do
		for x = 0, ACROSS do
			local here = grid[y][x]
			if here then
				local along = math.max(-here.way:Dot(here.normal), 0.04)
				local lift = math.min((0.6 + here.far * 0.0007) / along, 0.8 + here.far * 0.013)
				for b = math.max(y - 2, 0), math.min(y + 2, DOWN) do
					for a = math.max(x - 2, 0), math.min(x + 2, ACROSS) do
						local other = grid[b][a]
						-- Something far in front of the ground, such as a wall, doesn't lie on it.
						if other and other.room < 40 then
							lift = math.min(lift, other.room)
						end
					end
				end
				here.up = here.at - here.way * lift
			end
		end
		if y % 10 == 0 then
			task.wait()
		end
	end
end

-- How many points further `studs` are, to the side and down.
local function steps(grid, x, y, studs): (number, number)
	local here = grid[y][x]
	local side = grid[y][if x < ACROSS then x + 1 else x - 1]
	local below = grid[if y < DOWN then y + 1 else y - 1][x]
	local a = if side then (side.at - here.at).Magnitude else studs
	local b = if below then (below.at - here.at).Magnitude else studs
	return math.clamp(math.round(studs / math.max(a, 0.01)), 1, 80), math.clamp(math.round(studs / math.max(b, 0.01)), 1, 80)
end

-- Roblox shades the terrain softly from cell to cell, and a ray only tells the slope of one triangle.
local function soften(grid, studs)
	for y = 0, DOWN do
		for x = 0, ACROSS do
			local here = grid[y][x]
			if here then
				local across, down = steps(grid, x, y, studs)
				local sum = here.normal
				for _, way in RING do
					local row = grid[y + math.round(way[2] * down)]
					local other = row and row[x + math.round(way[1] * across)]
					if other and (other.at - here.at).Magnitude < studs * 3 + 1 and other.normal:Dot(here.normal) > 0.6 then
						sum += other.normal
					end
				end
				here.smooth = sum.Unit
			end
		end
		if y % 10 == 0 then
			task.wait()
		end
	end
	for y = 0, DOWN do
		for x = 0, ACROSS do
			if grid[y][x] then
				grid[y][x].normal = grid[y][x].smooth
			end
		end
	end
end

-- How many points one stud is, to the side and down.
local function rate(grid, x, y): (number, number)
	local here = grid[y][x]
	local side = grid[y][if x < ACROSS then x + 1 else x - 1]
	local below = grid[if y < DOWN then y + 1 else y - 1][x]
	local a = if side then (side.at - here.at).Magnitude else 1
	local b = if below then (below.at - here.at).Magnitude else 1
	return 1 / math.max(a, 0.01), 1 / math.max(b, 0.01)
end

-- Which materials lie within about SOFT studs of each point, and how much of each. Cells of the terrain are 4 studs wide. Roblox blends them
-- into each other, a sheet can't, so the border between two sheets runs where both have the same share: a smooth line without steps.
local SOFT = 14
-- The border frays: stones, tufts and tongues of one kind lie in the other. How large they are in studs, and how much each size counts.
local FRAYS = { { 17, 0.7 }, { 6.5, 0.8 }, { 2.6, 0.6 } }
local function vote(grid, plan)
	for y = 0, DOWN do
		for x = 0, ACROSS do
			local here = grid[y][x]
			if not here then
				continue
			end
			local across, down = rate(grid, x, y)
			local p = here.at
			local a = x + math.noise(p.X / 19, p.Z / 19, 0.5) * 7 * across
			local b = y + math.noise(p.X / 19, p.Z / 19, 9.5) * 7 * down
			local wide, high = math.clamp(SOFT * across, 1, 80), math.clamp(SOFT * down, 1, 80)
			local shares, all = {}, 0
			for _, reach in { 0.45, 1 } do
				for _, way in RING do
					local row = grid[math.round(b + way[2] * high * reach)]
					local other = row and row[math.round(a + way[1] * wide * reach)]
					if other and plan.ground[other.name] and (other.at - p).Magnitude < 30 + here.far * 0.03 then
						shares[other.name] = (shares[other.name] or 0) + 1
						all += 1
					end
				end
			end
			if all == 0 then
				shares[here.name], all = 1, 1
			end
			here.shares, here.all = shares, all
			-- Where the points are too far apart for a size, it would only show as speckle.
			local gap, fray = math.max(1 / across, 1 / down), 0
			for index, size in FRAYS do
				local clear = math.clamp(size[1] / (gap * 3) - 0.6, 0, 1)
				if clear > 0 then
					fray += math.noise(p.X / size[1], p.Z / size[1], 20.5 + index) * size[2] * clear
				end
			end
			here.fray = fray
		end
		if y % 10 == 0 then
			task.wait()
		end
	end
end

local function between(a, b, by)
	return {
		at = a.at:Lerp(b.at, by),
		up = a.up:Lerp(b.up, by),
		smooth = a.smooth:Lerp(b.smooth, by),
		x = if by < 0.5 then a.x else b.x,
		y = if by < 0.5 then a.y else b.y,
	}
end

-- The square between four points in one piece, or cut along the border of its two main materials: calls take(name, corners).
local function cut(four, take)
	local sums = {}
	for _, it in four do
		for name, count in it.shares do
			sums[name] = (sums[name] or 0) + count / it.all
		end
	end
	local first, second
	for name, sum in sums do
		if not first or sum > sums[first] or (sum == sums[first] and name < first) then
			first, second = name, first
		elseif not second or sum > sums[second] or (sum == sums[second] and name < second) then
			second = name
		end
	end
	if not second then
		take(first, four)
		return
	end
	-- The same order in every square, so two neighbors cut their common edge at the same place.
	if second < first then
		first, second = second, first
	end
	local lead = {}
	for index, it in four do
		lead[index] = ((it.shares[first] or 0) - (it.shares[second] or 0)) / it.all + it.fray + 0.0001
	end
	local ones, others = {}, {}
	for index, it in four do
		local after = index % 4 + 1
		table.insert(if lead[index] > 0 then ones else others, it)
		if (lead[index] > 0) ~= (lead[after] > 0) then
			local edge = between(it, four[after], lead[index] / (lead[index] - lead[after]))
			table.insert(ones, edge)
			table.insert(others, edge)
		end
	end
	if #ones > 2 then
		take(first, ones)
	end
	if #others == 6 then
		-- Two opposite corners: each has a triangle of its own, and the first material runs between them.
		local at = if lead[1] > 0 then { 1, 2, 3, 4, 5, 6 } else { 6, 1, 2, 3, 4, 5 }
		take(second, { others[at[1]], others[at[2]], others[at[3]] })
		take(second, { others[at[4]], others[at[5]], others[at[6]] })
	elseif #others > 2 then
		take(second, others)
	end
end

-- How dark the picture gets at this corner, so that a light material fades into the dark one beside it instead of ending in a line.
local function faded(grid, plan, x, y, name): Color3
	local here, own = grid[y][x], plan.ground[name].mean
	local across, down = steps(grid, x, y, 14)
	local sum, count = Vector3.zero, 0
	for _, way in RING do
		local row = grid[y + math.round(way[2] * down)]
		local other = row and row[x + math.round(way[1] * across)]
		if other and (other.at - here.at).Magnitude < 45 and plan.ground[other.name] then
			local mean = plan.ground[other.name].mean
			sum += Vector3.new(
				math.min(mean[1] / own[1], 1),
				math.min(mean[2] / own[2], 1),
				math.min(mean[3] / own[3], 1)
			)
			count += 1
		end
	end
	-- At the border half of the neighbors are the other material, so twice the difference reaches its color.
	local by = if count > 0 then Vector3.one - (Vector3.one - sum / count) * 1.8 else Vector3.one
	return Color3.new(coded(math.max(by.X, 0.05)), coded(math.max(by.Y, 0.05)), coded(math.max(by.Z, 0.05)))
end

local function sheet(folder, group, grid, plan, light: Vector3)
	local look, studs = plan.ground[group.name], plan.studs
	local mesh = AssetService:CreateEditableMesh()
	table.insert(meshes, mesh)
	local known: { [any]: { number } } = {}
	-- Studio draws the mesh around its own zero, so the corners have to lie around the middle of the sheet.
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, four in group.corners do
		for _, it in four do
			low, high = low:Min(it.up), high:Max(it.up)
		end
	end
	local middle = (low + high) / 2
	local function corner(it): { number }
		local ids = known[it]
		if not ids then
			local p = it.at
			local uv = if group.axis == 2
				then Vector2.new(p.X, p.Z)
				elseif group.axis == 1 then Vector2.new(p.Z, -p.Y)
				else Vector2.new(p.X, -p.Y)
			ids = {
				mesh:AddVertex(it.up - middle),
				mesh:AddNormal(it.smooth),
				mesh:AddUV(uv / studs),
				mesh:AddColor(faded(grid, plan, it.x, it.y, group.name), 1),
			}
			known[it] = ids
		end
		return ids
	end
	for _, piece in group.corners do
		for last = 3, #piece do
			local a, b, c = corner(piece[1]), corner(piece[last - 1]), corner(piece[last])
			local face = mesh:AddTriangle(a[1], b[1], c[1])
			mesh:SetFaceNormals(face, { a[2], b[2], c[2] })
			mesh:SetFaceUVs(face, { a[3], b[3], c[3] })
			mesh:SetFaceColors(face, { a[4], b[4], c[4] })
		end
	end
	local part = AssetService:CreateMeshPartAsync(Content.fromObject(mesh), {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	part.Name = look.tile
	part.Anchored, part.CastShadow = true, false
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.Material, part.Color = Enum.Material.Plastic, Color3.new(1, 1, 1)
	part.Position = middle
	local skin = Instance.new("SurfaceAppearance")
	skin.ColorMapContent = picture(`tile_{look.tile}`, 1024, group.less)
	skin.NormalMapContent = picture(`tilebumps_{look.tile}`, 1024, group.less)
	skin.RoughnessMapContent = matte()
	skin.AlphaMode = Enum.AlphaMode.TintMask
	skin.Color = Color3.new(coded(look.color[1] * light.X), coded(look.color[2] * light.Y), coded(look.color[3] * light.Z))
	skin.Parent = part
	part.Parent = folder
end

local function bare()
	local before = workspace:FindFirstChild("NewGround")
	if before then
		before:Destroy()
	end
	for _, mesh in meshes do
		mesh:Destroy()
	end
	table.clear(meshes)
end

-- Thin sheets with the new pictures over the ground that the camera sees. Roblox's ground materials only take uploaded pictures
-- (a file of the PC doesn't work either), a mesh takes one from memory.
local function cover(plan, light: Vector3): (number, number)
	bare()
	local grid = points()
	raise(grid)
	soften(grid, 4)
	soften(grid, 8) -- the steps that a slope has in the terrain
	vote(grid, plan)
	local groups, list, squares = {}, {}, 0
	for y = 0, DOWN - 1 do
		for x = 0, ACROSS - 1 do
			local a, b, c, d = grid[y][x], grid[y + 1][x], grid[y + 1][x + 1], grid[y][x + 1]
			if not (a and b and c and d) then
				continue
			end
			-- Not across the edge of a hill that stands in front.
			local near, far = math.min(a.far, b.far, c.far, d.far), math.max(a.far, b.far, c.far, d.far)
			local up = (a.normal + b.normal + c.normal + d.normal) / 4
			if far - near > 20 + near * 0.09 / math.max(0.08, math.abs(up:Dot(workspace.CurrentCamera.CFrame.LookVector))) then
				continue
			end
			local wide = a.at:Max(b.at):Max(c.at):Max(d.at) - a.at:Min(b.at):Min(c.at):Min(d.at)
			if math.max(wide.X, wide.Y, wide.Z) > 500 then
				continue
			end
			local axis = if math.abs(up.Y) > 0.62 then 2 elseif math.abs(up.X) > math.abs(up.Z) then 1 else 3
			-- How many studs one point of the screen covers there: a point of the grid is two of them.
			local seen = ((b.at - a.at).Magnitude * 2 + (d.at - a.at).Magnitude) / 6
			local less = if seen < 0.6 then 1 elseif seen < 3 then 4 else 16
			cut({ a, b, c, d }, function(name, corners)
				if not plan.ground[name] then
					return
				end
				-- A mesh may be 2,048 studs wide at most, so each block of the map gets sheets of its own.
				local key = `{name} {axis} {less} {a.at.X // BLOCK} {a.at.Y // BLOCK} {a.at.Z // BLOCK}`
				local group = groups[key]
				if not group or #group.corners >= MOST then
					group = { corners = {}, axis = axis, name = name, less = less }
					groups[key] = group
					table.insert(list, group)
				end
				table.insert(group.corners, corners)
			end)
			squares += 1
		end
		if y % 20 == 0 then
			task.wait()
		end
	end
	assert(squares > 0, "the camera sees no ground")
	local folder = Instance.new("Folder")
	folder.Name = "NewGround"
	for _, group in list do
		sheet(folder, group, grid, plan, light)
		task.wait()
	end
	folder.Parent = workspace
	return squares, #list
end

-- Stones, banks and rubble that keep their mesh: their color moves as far as that of the rock or of the sand did.
local function colors(plan, folder): number
	local count = 0
	local stone, sand = Vector3.new(table.unpack(plan.stone)), Vector3.new(table.unpack(plan.sand))
	for _, part in folder:GetDescendants() do
		if not part:IsA("BasePart") or part.Name == "NewRock" or part.Transparency == 1 then
			continue
		end
		if part:FindFirstChildOfClass("SurfaceAppearance") or part.MaterialVariant == "ArenaStone" then
			continue
		end
		local by = if plan.stones[part.Material.Name]
			then stone
			elseif plan.loose[part.Material.Name] then sand
			else nil
		local c = part.Color
		-- Only what is as pink as today's rock and sand: steel, concrete and the stadium stay.
		if by and c.R > c.G * 1.15 and c.R > c.B * 1.08 then
			set(part, {
				Color = Color3.new(
					coded(linear(c.R) * by.X),
					coded(linear(c.G) * by.Y),
					coded(linear(c.B) * by.Z)
				),
			})
			count += 1
		end
	end
	return count
end

local function off()
	for index = #undo, 1, -1 do
		undo[index]()
	end
	table.clear(undo)
	table.clear(skins)
	bare()
end

workspace:GetAttributeChangedSignal("MapNew"):Connect(function()
	local all = workspace:GetAttribute("MapNew")
	if not all or game.PlaceId == SHARED or not workspace:GetAttribute("ArenaTrial") then
		return
	end
	workspace:SetAttribute("MapNew", nil)
	local started = os.clock()
	local ok, text = pcall(function(): string
		local words = string.split(all, " ")
		local plan = require(HERE.Plan)
		local by = Vector3.new(tonumber(words[2]) or 1, tonumber(words[3]) or 1, tonumber(words[4]) or 1)
		if words[1] == "ground" then
			local squares, sheets = cover(plan, by)
			return `{all}: {squares} squares in {sheets} sheets`
		elseif words[1] == "rock" then
			for _, skin in skins do
				skin.Color = Color3.new(coded(by.X), coded(by.Y), coded(by.Z))
			end
		elseif words[1] == "off" then
			off()
		elseif words[1] == "on" then
			off()
			local arena = workspace.SoloYard.Arena
			local folder = arena:FindFirstChild("Landmarks") or arena:FindFirstChild("Landmarks", true)
			assert(folder, "no map stands there")
			under(plan)
			local tinted, painted = colors(plan, arena), rocks(plan, folder)
			assert(painted > 0, "none of its rocks: this is another map")
			return `on: {painted} pieces of rock, {tinted} parts in new colors`
		else
			error("the words are on, off, ground and rock")
		end
		return all
	end)
	print(`NEWLOOK {if ok then "OK" else "WRONG"} {text}, {math.round(os.clock() - started)} s`)
end)
print("NEWLOOK is there and waits")
