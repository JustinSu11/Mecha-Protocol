--!nocheck
-- The pieces the arena's modules are made of, so that no module shows a plain block or cylinder.
--
-- Studio builds these meshes itself, because the meshes are too big to pass through the agent's tools. Run it in the
-- command bar or through execute_luau as `require(...)(upload, preview)`. With `upload` true it uploads each piece and
-- writes its asset ID as an attribute on ServerStorage.ModulePieces. A `preview` folder gets one MeshPart of each
-- piece that isn't uploaded.
-- Shapes are written in Blender's axes (z up) to match the other scripts in models/, and turned into Roblox axes at
-- the end. Armor, Beam, Slab, Chunk, Disc, Rod and Drum keep the outline of the part they replace, for the landmarks.
-- SheetA, SheetB, Girder, Pipe, Lump, Barrel and Tire are loose scrap. Every piece stays light: a yard has thousands.

-- The uploads in the shared place, as written on ServerStorage.ModulePieces. Rebuilding a piece uploads a new mesh,
-- so change its line here and run swap.luau again.
--   Armor 85824152706295, Beam 79065901826557, Slab 119860925515485, Chunk 80239309741138,
--   Disc 108212597206524, Rod 96746925164472, Drum 122847461091032, SheetA 114710251795354,
--   SheetB 133104191901169, Girder 81261898827363, Pipe 112775094317851, Lump 122862421520506,
--   Barrel 116040766542438, Tire 89672669551470

local SHARP = math.cos(math.rad(35))

local function V(x, y, z)
	return Vector3.new(x, y, z)
end

local function turned(x, y, z, rx, ry, rz)
	return CFrame.new(x, y, z)
		* CFrame.Angles(0, 0, rz or 0)
		* CFrame.Angles(0, ry or 0, 0)
		* CFrame.Angles(rx or 0, 0, 0)
end

-- One mesh being built: points and polygons, in groups that are each wound the same way.
local function Piece(seed)
	local p = { points = {}, groups = {}, r = Random.new(seed) }

	function p.point(v)
		table.insert(p.points, v)
		return #p.points
	end

	function p.group()
		local g = {}
		table.insert(p.groups, g)
		return g
	end

	-- Joins rings of points into a tube. Caps close both ends.
	function p.loft(rings, caps, closed)
		closed = closed ~= false
		local g = p.group()
		local made = {}
		for k, ring in rings do
			made[k] = {}
			for i, v in ring do
				made[k][i] = p.point(v)
			end
		end
		local n = #rings[1]
		for k = 1, #made - 1 do
			local low, high = made[k], made[k + 1]
			for i = 1, (if closed then n else n - 1) do
				local j = i % n + 1
				table.insert(g, { low[i], low[j], high[j], high[i] })
			end
		end
		if caps then
			local first = {}
			for i = n, 1, -1 do
				table.insert(first, made[1][i])
			end
			table.insert(g, first)
			table.insert(g, table.clone(made[#made]))
		end
	end

	-- A chamfered block, w by d, from 0 to h. `cut` takes off its corners.
	function p.slab(place, w, d, h, cut, c)
		c = math.min(c or 0.35, w * 0.2, d * 0.2, h * 0.3)
		cut = cut or 0
		local function outline(k, z)
			local x, y = w / 2 - k, d / 2 - k
			local q = if cut > 0 then math.max(cut - k * 0.4, 0.01) else 0
			local pts = if q == 0
				then { { -x, -y }, { x, -y }, { x, y }, { -x, y } }
				else {
					{ -x + q, -y },
					{ x - q, -y },
					{ x, -y + q },
					{ x, y - q },
					{ x - q, y },
					{ -x + q, y },
					{ -x, y - q },
					{ -x, -y + q },
				}
			local ring = {}
			for _, a in pts do
				table.insert(ring, place * V(a[1], a[2], z))
			end
			return ring
		end
		p.loft({ outline(c, 0), outline(0, c), outline(0, h - c), outline(c, h) }, true)
	end

	function p.along(path, shape)
		local rings = {}
		for i, pt in path do
			local d = (path[math.min(i + 1, #path)] - path[math.max(i - 1, 1)]).Unit
			local side = d:Cross(V(0, 0, 1))
			side = if side.Magnitude > 0.05 then side.Unit else V(0, 1, 0)
			local top = side:Cross(d)
			local ring = {}
			for _, s in shape do
				table.insert(ring, pt + side * s[1] + top * s[2])
			end
			table.insert(rings, ring)
		end
		return rings
	end

	-- A rolled steel section along a path: an I or an angle (L).
	function p.bar(path, w, h, profile, caps)
		local t = math.min(w, h) * 0.17
		local x, y = w / 2, h / 2
		local shape = if profile == "I"
			then {
				{ -x, -y },
				{ x, -y },
				{ x, -y + t },
				{ t / 2, -y + t * 1.5 },
				{ t / 2, y - t * 1.5 },
				{ x, y - t },
				{ x, y },
				{ -x, y },
				{ -x, y - t },
				{ -t / 2, y - t * 1.5 },
				{ -t / 2, -y + t * 1.5 },
				{ -x, -y + t },
			}
			else {
				{ -x, -y },
				{ x, -y },
				{ x, -y + t },
				{ -x + t * 1.4, -y + t },
				{ -x + t, -y + t * 1.4 },
				{ -x + t, y },
				{ -x, y },
			}
		p.loft(p.along(path, shape), caps ~= false)
	end

	-- Turns (radius, height) pairs around the z axis of `place`.
	function p.lathe(place, profile, sides, caps)
		local rings = {}
		for _, a in profile do
			local ring = {}
			for i = 0, sides - 1 do
				local t = 2 * math.pi * i / sides
				table.insert(ring, place * V(math.cos(t) * a[1], math.sin(t) * a[1], a[2]))
			end
			table.insert(rings, ring)
		end
		p.loft(rings, caps)
	end

	-- A buckled plate. bend(x, y) moves a point of it, and tear(i, j) leaves a hole in the grid.
	function p.sheet(w, d, thick, nx, ny, bend, tear)
		local g = p.group()
		local top, low = {}, {}
		local function key(i, j)
			return i * 1000 + j
		end
		for i = 0, nx do
			for j = 0, ny do
				local x, y = (i / nx - 0.5) * w, (j / ny - 0.5) * d
				local e = 0.001 * math.max(w, d)
				local pt, px, py = bend(x, y), bend(x + e, y), bend(x, y + e)
				local n = (px - pt):Cross(py - pt).Unit
				top[key(i, j)] = p.point(pt + n * thick / 2)
				low[key(i, j)] = p.point(pt - n * thick / 2)
			end
		end
		local here = {}
		for i = 0, nx - 1 do
			for j = 0, ny - 1 do
				if not (tear and tear(i, j)) then
					here[key(i, j)] = true
				end
			end
		end
		for i = 0, nx - 1 do
			for j = 0, ny - 1 do
				if here[key(i, j)] then
					local q = { { i, j }, { i + 1, j }, { i + 1, j + 1 }, { i, j + 1 } }
					table.insert(g, { top[key(i, j)], top[key(i + 1, j)], top[key(i + 1, j + 1)], top[key(i, j + 1)] })
					table.insert(g, { low[key(i, j + 1)], low[key(i + 1, j + 1)], low[key(i + 1, j)], low[key(i, j)] })
					local sides = { { i, j - 1 }, { i + 1, j }, { i, j + 1 }, { i - 1, j } }
					for s = 1, 4 do
						local a, b = q[s], q[s % 4 + 1]
						local side = sides[s]
						if
							not here[key(side[1], side[2])]
							or side[1] < 0
							or side[2] < 0
							or side[1] >= nx
							or side[2] >= ny
						then
							table.insert(g, {
								top[key(b[1], b[2])],
								top[key(a[1], a[2])],
								low[key(a[1], a[2])],
								low[key(b[1], b[2])],
							})
						end
					end
				end
			end
		end
	end

	-- Fits the piece into `size` (Blender x, y, z) and makes the mesh in Roblox axes, smooth with hard creases.
	function p.finish(size)
		local lo, hi = V(math.huge, math.huge, math.huge), V(-math.huge, -math.huge, -math.huge)
		for _, v in p.points do
			lo, hi = lo:Min(v), hi:Max(v)
		end
		local mid, span = (lo + hi) / 2, hi - lo
		local pts = {}
		for i, v in p.points do
			local s = (v - mid) / span * V(size[1], size[2], size[3])
			pts[i] = V(s.X, s.Z, -s.Y)
		end
		-- Every group faces outward: flip any whose volume comes out negative.
		local faces = {}
		for _, g in p.groups do
			local volume = 0
			for _, f in g do
				for k = 2, #f - 1 do
					volume += pts[f[1]]:Dot(pts[f[k]]:Cross(pts[f[k + 1]]))
				end
			end
			for _, f in g do
				local poly = f
				if volume < 0 then
					poly = {}
					for k = #f, 1, -1 do
						table.insert(poly, f[k])
					end
				end
				local a, b, c = pts[poly[1]], pts[poly[2]], pts[poly[3]]
				local n = (b - a):Cross(c - a)
				for k = 3, #poly - 1 do
					n += (pts[poly[k]] - a):Cross(pts[poly[k + 1]] - a)
				end
				if n.Magnitude > 1e-9 then
					table.insert(faces, { poly = poly, n = n.Unit, area = n.Magnitude })
				end
			end
		end
		local touching = {}
		for fi, f in faces do
			for _, v in f.poly do
				touching[v] = touching[v] or {}
				table.insert(touching[v], fi)
			end
		end
		local mesh = game:GetService("AssetService"):CreateEditableMesh()
		local ids = {}
		for i, v in pts do
			ids[i] = mesh:AddVertex(v)
		end
		local triangles = 0
		for _, f in faces do
			local normals = {}
			for k, v in f.poly do
				local sum = V(0, 0, 0)
				for _, other in touching[v] do
					local o = faces[other]
					if o.n:Dot(f.n) >= SHARP then
						sum += o.n * o.area
					end
				end
				normals[k] = mesh:AddNormal(if sum.Magnitude > 0 then sum.Unit else f.n)
			end
			for k = 2, #f.poly - 1 do
				local t = mesh:AddTriangle(ids[f.poly[1]], ids[f.poly[k]], ids[f.poly[k + 1]])
				mesh:SetFaceNormals(t, { normals[1], normals[k], normals[k + 1] })
				triangles += 1
			end
		end
		return mesh, V(size[1], size[3], size[2]), triangles
	end

	return p
end

local function buckle(seed, strength, curl, size)
	return function(x, y)
		local n = math.noise(x / size * 1.7 + seed * 7.3, y / size * 1.7, seed * 0.37)
		local m = math.noise(x / size * 4, y / size * 4 + seed * 3.1, seed * 0.37 + 9.5)
		local z = n * strength + m * strength * 0.3 + curl * (x / size) ^ 2
		return V(x - math.abs(n) * 0.6, y + m * 0.8, z)
	end
end

local function bolts(p, points, r, z)
	for _, xy in points do
		p.lathe(turned(xy[1], xy[2], z), { { r * 1.3, -0.1 }, { r * 1.1, r * 0.7 } }, 6, true)
	end
end

local function grid(xs, ys)
	local out = {}
	for _, x in xs do
		for _, y in ys do
			table.insert(out, { x, y })
		end
	end
	return out
end

local PIECES = {}

-- A thick armor plate with a raised middle panel and a row of bolts along each long edge.
PIECES.Armor = {
	size = { 24, 14, 2.4 },
	make = function()
		local p = Piece(1)
		p.slab(CFrame.new(), 24, 14, 1.8, 1.6, 0.35)
		p.slab(turned(0, 0, 1.8), 18.5, 9, 0.6, 1.2, 0.2)
		bolts(p, grid({ -9, 0, 9 }, { -5.6, 5.6 }), 0.45, 1.8)
		return p
	end,
}

-- A rolled I-beam with a bolted splice plate on each end.
PIECES.Beam = {
	size = { 24, 6, 5 },
	make = function()
		local p = Piece(2)
		p.bar({ V(-12, 0, 2.5), V(12, 0, 2.5) }, 6, 5, "I")
		for _, x in { -10.4, 10.4 } do
			for _, side in { -1, 1 } do
				p.slab(turned(x, 0, 2.5 + side * 2.5, if side > 0 then 0 else math.pi), 3.2, 5.6, 0.35, 0.4, 0.1)
			end
		end
		return p
	end,
}

-- A deck plate on a frame: clipped corners, a raised hatch and seams down its sides.
PIECES.Slab = {
	size = { 20, 12, 6 },
	make = function()
		local p = Piece(3)
		p.slab(CFrame.new(), 20, 12, 5, 2.2, 0.5)
		p.slab(turned(-2, 0, 5), 10, 7, 0.8, 1.5, 0.25)
		for _, x in { -6.5, 2, 8 } do
			for _, side in { -1, 1 } do
				p.slab(turned(x, side * 6, 2.5, side * math.pi / 2), 0.9, 4.2, 0.3, 0, 0.1)
			end
		end
		bolts(p, grid({ -8.6, 8.6 }, { -4.4, 4.4 }), 0.5, 5)
		return p
	end,
}

-- A cast machine block: heavy chamfers, a raised panel on top, ribs on two sides and bolts at the corners.
PIECES.Chunk = {
	size = { 12, 11, 10.7 },
	make = function()
		local p = Piece(4)
		p.slab(CFrame.new(), 12, 11, 10, 2.4, 0.9)
		p.slab(turned(0, 0, 10), 8, 7, 0.7, 1.4, 0.25)
		for _, x in { -3, 0, 3 } do
			for _, side in { -1, 1 } do
				p.slab(turned(x, side * 5.5, 5, side * math.pi / 2), 1.1, 7, 0.6, 0, 0.15)
			end
		end
		bolts(p, grid({ -4.6, 4.6 }, { -4.1, 4.1 }), 0.55, 10)
		return p
	end,
}

-- A wheel or bearing: chamfered rim, a groove, a stepped hub and bolts. Its axis is x.
PIECES.Disc = {
	size = { 4, 16, 16 },
	make = function()
		local p = Piece(5)
		p.lathe(turned(0, 0, 0, 0, math.pi / 2), {
			{ 1.2, -2 },
			{ 6.8, -2 },
			{ 7.6, -1.6 },
			{ 8, -0.9 },
			{ 7.6, -0.6 },
			{ 7.6, 0.6 },
			{ 8, 0.9 },
			{ 7.6, 1.6 },
			{ 6.8, 2 },
			{ 1.2, 2 },
		}, 14, false)
		for _, side in { -1, 1 } do
			p.lathe(
				turned(side * 2, 0, 0, 0, side * math.pi / 2),
				{ { 5.6, -0.05 }, { 5.4, 0.35 }, { 3, 0.35 }, { 2.7, 0.9 }, { 1.2, 0.9 } },
				14,
				true
			)
			for i = 0, 3 do
				local a = 2 * math.pi * i / 4 + 0.4
				p.lathe(
					turned(side * 2.35, math.cos(a) * 4.2, math.sin(a) * 4.2, 0, side * math.pi / 2),
					{ { 0.6, 0 }, { 0.45, 0.45 } },
					6,
					true
				)
			end
		end
		return p
	end,
}

-- A shaft or tube: collars at both ends and two turned grooves. Its axis is x.
PIECES.Rod = {
	size = { 24, 8, 8 },
	make = function()
		local p = Piece(6)
		p.lathe(turned(0, 0, 0, 0, math.pi / 2), {
			{ 0.01, -12 },
			{ 3.2, -12 },
			{ 4, -11.4 },
			{ 4, -9.6 },
			{ 3.5, -9.2 },
			{ 3.5, -3.4 },
			{ 3.2, -3 },
			{ 3.5, -2.6 },
			{ 3.5, 2.6 },
			{ 3.2, 3 },
			{ 3.5, 3.4 },
			{ 3.5, 9.2 },
			{ 4, 9.6 },
			{ 4, 11.4 },
			{ 3.2, 12 },
			{ 0.01, 12 },
		}, 16, false)
		return p
	end,
}

-- A barrel or roller about as long as it is wide: rolled ribs and lipped ends. Its axis is x.
PIECES.Drum = {
	size = { 12, 12.3, 12.3 },
	make = function()
		local p = Piece(7)
		p.lathe(turned(0, 0, 0, 0, math.pi / 2), {
			{ 0.01, -6 },
			{ 5.2, -6 },
			{ 6, -5.6 },
			{ 5.8, -5.1 },
			{ 5.8, -2.4 },
			{ 6.15, -2 },
			{ 5.8, -1.6 },
			{ 5.8, 1.6 },
			{ 6.15, 2 },
			{ 5.8, 2.4 },
			{ 5.8, 5.1 },
			{ 6, 5.6 },
			{ 5.2, 6 },
			{ 0.01, 6 },
		}, 18, false)
		return p
	end,
}

-- A torn, buckled sheet of armor with a bent angle iron still on its back.
local function sheet(seed, holes)
	local p = Piece(seed)
	local bend = buckle(seed, 3.0, 2.5, 20)
	p.sheet(24, 14, 0.9, 6, 4, bend, function(i, j)
		return holes[i * 1000 + j] == true
	end)
	local path = {}
	for _, x in { -10, -3, 4, 10 } do
		table.insert(path, bend(x, -1) + V(0, 0, -1.2))
	end
	p.bar(path, 1.6, 1.8, "L")
	return p
end
PIECES.SheetA = {
	size = { 24, 14, 6 },
	make = function()
		return sheet(21, { [0] = true, [5003] = true, [5002] = true })
	end,
}
PIECES.SheetB = {
	size = { 24, 14, 6 },
	make = function()
		return sheet(22, { [3] = true, [1003] = true, [4000] = true })
	end,
}

-- A girder bent in a crash.
PIECES.Girder = {
	size = { 24, 9, 12 },
	make = function()
		local p = Piece(8)
		p.bar({ V(-12, 0, 0), V(-4, 0.3, 0.4), V(3, 0.9, 1.8), V(9, 2.2, 4.4), V(12, 3.6, 6.8) }, 4.5, 5.5, "I")
		return p
	end,
}

-- A dented pipe with a flange at one end and a burst end at the other. Its axis is x.
PIECES.Pipe = {
	size = { 25, 10.4, 10.4 },
	make = function()
		local p = Piece(9)
		local rings = {}
		for k = 0, 6 do
			local x = -12 + k * 4
			local dent = math.exp(-(((k - 4) / 1.3) ^ 2))
			local ring = {}
			for i = 0, 9 do
				local a = 2 * math.pi * i / 10
				local out = if k == 6 and i % 2 == 1 then 1.12 else 1
				table.insert(
					ring,
					V(
						x + (if k == 6 and i % 3 == 0 then 0.9 else 0),
						math.cos(a) * 4 * (1 + 0.25 * dent) * out,
						math.sin(a) * 4 * (1 - 0.45 * dent) * out
					)
				)
			end
			table.insert(rings, ring)
		end
		p.loft(rings, true)
		p.lathe(turned(-12, 0, 0, 0, math.pi / 2), { { 3.9, -0.2 }, { 5.2, 0 }, { 5.2, 1.2 }, { 3.9, 1.4 } }, 10, false)
		return p
	end,
}

-- Crushed scrap pressed into a lump, with a beam end sticking out.
PIECES.Lump = {
	size = { 16, 14, 13 },
	make = function()
		local p = Piece(10)
		local r = p.r
		for k = 0, 3 do
			local place = CFrame.Angles(0, 0, k * 1.7 + r:NextNumber())
				* CFrame.Angles(r:NextNumber(-0.6, 0.6), 0, 0)
				* CFrame.new(0, 0, r:NextNumber(3, 5))
			local bend = buckle(10 + k, 3.0, r:NextNumber(-4, -2), 10)
			p.sheet(r:NextNumber(11, 14), r:NextNumber(9, 12), 0.7, 4, 3, function(x, y)
				return place * bend(x, y)
			end, function(i, j)
				return i == 3 and j == 2
			end)
		end
		p.slab(turned(0, 0, -5, 0.1, -0.1, 0.4), 12, 10, 4.5, 2.5, 0.5)
		p.bar({ V(-3, -1, 0), V(6, 1, 1.5), V(10, 2.5, 3) }, 2.6, 3.2, "I")
		return p
	end,
}

-- A dented oil drum with rolled hoops. Its axis is x.
PIECES.Barrel = {
	size = { 12, 10.6, 10.6 },
	make = function()
		local p = Piece(11)
		local rings = {}
		for _, xr in
			{
				{ -6, 4.6 },
				{ -5.6, 5 },
				{ -3.2, 5 },
				{ -2.8, 5.3 },
				{ -2.4, 5 },
				{ 0.5, 5 },
				{ 2.4, 5 },
				{ 2.8, 5.3 },
				{ 3.2, 5 },
				{ 5.6, 5 },
				{ 6, 4.6 },
			}
		do
			local ring = {}
			for i = 0, 13 do
				local a = 2 * math.pi * i / 14
				local dent = 1 - 0.18 * math.exp(-(((a - 2.2) / 0.5) ^ 2)) * math.exp(-((xr[1] / 3) ^ 2))
				table.insert(ring, V(xr[1], math.cos(a) * xr[2] * dent, math.sin(a) * xr[2] * dent))
			end
			table.insert(rings, ring)
		end
		p.loft(rings, true)
		return p
	end,
}

-- A worn tire with lugs. Its axis is x.
PIECES.Tire = {
	size = { 6, 18, 18 },
	make = function()
		local p = Piece(12)
		p.lathe(turned(0, 0, 0, 0, math.pi / 2), {
			{ 4, -2.6 },
			{ 6, -3 },
			{ 8.2, -2.7 },
			{ 8.9, -1.8 },
			{ 9, 0 },
			{ 8.9, 1.8 },
			{ 8.2, 2.7 },
			{ 6, 3 },
			{ 4, 2.6 },
			{ 3.6, 0 },
			{ 4, -2.6 },
		}, 16, false)
		for i = 0, 9 do
			local a = 2 * math.pi * i / 10
			p.slab(turned(0, math.cos(a) * 8.7, math.sin(a) * 8.7, a - math.pi / 2), 3.6, 1.4, 0.7, 0, 0.2)
		end
		return p
	end,
}

return function(upload, preview)
	local AssetService = game:GetService("AssetService")
	local folder = game.ServerStorage:FindFirstChild("ModulePieces") or Instance.new("Folder")
	folder.Name = "ModulePieces"
	folder.Parent = game.ServerStorage
	local report = {}
	for name, piece in PIECES do
		local mesh, size, triangles = piece.make().finish(piece.size)
		folder:SetAttribute(name .. "Size", size)
		if upload and not folder:GetAttribute(name) then
			local ok, result, asset = pcall(function()
				return AssetService:CreateAssetAsync(mesh, Enum.AssetType.Mesh, {
					CreatorId = game:GetService("StudioService"):GetUserId(),
					CreatorType = Enum.AssetCreatorType.User,
					Name = "Yard" .. name,
					Description = "Mecha Protocol arena module piece, built by models/map/pieces.luau.",
				})
			end)
			if ok and result == Enum.CreateAssetResult.Success then
				folder:SetAttribute(name, asset)
			else
				folder:SetAttribute(name .. "Error", tostring(result) .. " " .. tostring(asset))
			end
		end
		if preview then
			local part = AssetService:CreateMeshPartAsync(Content.fromObject(mesh))
			part.Name = name
			part.Size = size
			part.Anchored = true
			part.Parent = preview
		else
			mesh:Destroy()
		end
		table.insert(report, `{name} {triangles} triangles {folder:GetAttribute(name) or ""}`)
	end
	return table.concat(report, "\n")
end
