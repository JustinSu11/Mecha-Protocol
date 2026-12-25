--!nocheck
--!native
-- The Kingpin film in Roblox. Every camera, crate, stone and gun piece moves as in the film that Justin approved, copied from it moment
-- by moment (tracks). Crate, broken ground, gun, letters and yard are real 3D. Fire, smoke, dust and the black hole are pictures that were
-- taken out of the film with the same camera, 10 to 30 a second, in front of the 3D or behind it.
-- Player.new(kit) -> { draw(T), clear(), lasts }     kit: see make.luau
local Lighting = game:GetService("Lighting")
local V, CF, A, hex = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromHex
local Player = {}

local function mix(a, b, t) return a + (b - a) * t end
local function clamp(x) return math.clamp(x, 0, 1) end
local function io(x) x = clamp(x); return x * x * (3 - 2 * x) end
local function ss(a, b, x) return io((x - a) / (b - a)) end
local function pulse(t, at, long) return if t < at then 0 else math.max(0, 1 - (t - at) / long) ^ 2 end
local function make(class, props, parent)
	local it = Instance.new(class)
	for key, value in props do it[key] = value end
	it.Parent = parent
	return it
end

-- The shots of the film: when each starts, how long it is, where it plays, and its layers of pictures, front to back.
-- place: "yard" = around the spot where the crate lands, "sky" = high above it, "void" = far above that, where nothing else is
local LIFT = 2.6 -- the broken ground stands this much higher than the yard's floor, so the floor needs no hole
Player.SHOTS = {
	{ name = "day", at = 0, long = 2.8, place = "yard", pane = "day", mirror = "gold", front = { "glint" } },
	{ name = "fall", at = 2.8, long = 2.4, place = "sky", pane = "fall", mirror = "gold", front = { "fall" } },
	{ name = "punch", at = 5.2, long = 1.25, place = "sky", pane = "punch", mirror = "gold", front = { "punch" } },
	{ name = "wide", at = 6.45, long = 1.45, place = "yard", pane = "wide", mirror = "gold", front = { "wide" } },
	{ name = "land", at = 7.9, long = 1.75, place = "yard", pane = "wide", mirror = "gold", front = { "land" } },
	{ name = "lock", at = 9.65, long = 3.1, place = "yard", pane = "wide", mirror = "gold", front = { "lock" } },
	{ name = "open", at = 12.75, long = 1.3, place = "yard", pane = "wide", mirror = "gold", front = { "open" } },
	{ name = "rise", at = 14.05, long = 3.4, place = "yard", pane = "wide", mirror = "gold", front = { "rise", "rise2" } },
	{ name = "build", at = 17.45, long = 2.4, place = "void", mirror = "gun", front = { "buildx" }, back = { "build" } },
	{ name = "m1", at = 19.85, long = 1.3, place = "void", mirror = "gun", front = { "m1x" }, back = { "m1" } },
	{ name = "m2", at = 21.15, long = 1.3, place = "void", mirror = "gun", front = { "m2x" }, back = { "m2" } },
	{ name = "show", at = 22.45, long = 5.2, place = "yard", pane = "show", mirror = "gold", front = { "show" } },
}
-- The skies of the film as flat pictures far behind everything. f = the way it faces, l r b t = its edges one step away
local PANES = {
	day = { f = V(0.1475, 0.4733, 0.8684), l = -1.1669, r = 1.1907, b = -0.3692, t = 0.5691, steps = 8 },
	fall = { f = V(-0.23, 0.134, 0.9639), l = -1.2643, r = 1.1977, b = -0.6150, t = 0.6113 },
	punch = { f = V(0.0735, 0.9344, 0.3486), l = -1.4095, r = 1.2514, b = -0.6496, t = 0.6983 },
	wide = { f = V(0.1058, 0.5468, 0.8305), l = -1.2077, r = 1.2098, b = -0.4663, t = 0.5657 },
	show = { f = V(-0.0033, 0.2105, 0.9776), l = -0.7810, r = 0.7827, b = -0.1811, t = 0.2891 },
}
-- where the sun was cut out of the day's sky, in pixels, and the step of the sky at every 0.09 s
local SUN_CUT = Vector2.new(787, 197)
local SKY_STEPS = { 0, 0, 0, 0, 0.3, 0.83, 1.13, 1.41, 1.67, 1.86, 2, 2.29, 2.53, 2.75, 2.93, 3.13, 3.37, 3.59, 3.82, 4.04, 4.41, 4.68, 4.89, 5.1, 5.5, 5.84, 6.18, 6.46, 6.64, 6.85, 6.98, 7 }
-- the pictures on cards are drawn for this brightness at exposure 0, so that Roblox's tone curve gives back the film's colors
local CARD = 3
-- how the metal's surroundings turn in the shots of the gun, as the film turns them
local MIRROR_TURN = { build = -0.25, m1 = 0, m2 = 0.7 }
-- the giant letters stand this much farther from the gate than the crate, so that the sky is open over them
local OUT = 1500
local HIT = 6.45 + 1.05 -- the crate strikes the ground
local LASTS = 27.65

-- The light of each shot. sun = where it comes from in the shot's own axes. lamps = { where, color, brightness, reach, follows }, seen
-- from the crate or the gun. `follows` = what it rises and falls with: a lamp of the film ("warm", "gem1", "inside" ...) or "fire"
local LOOKS = {
	day = { bloom = { 0.3, 30, 1.6 } },
	fall = { ambient = "2A2A48", outdoor = "343A6A", sun = 3, tint = "8F7CFF", from = V(0.16, 0.30, 0.94), spec = 1, diffuse = 0.8, exposure = 0.2, bloom = { 0.6, 32, 1 }, lamps = { { V(-6, -26, -26), "fire", 14, 60, "fire" }, { V(34, 30, -34), "FFD9A0", 6, 60 }, { V(-34, 20, -30), "9FA8FF", 5, 60 } } },
	yard = { ambient = "20294C", outdoor = "2C3A70", sun = 2, tint = "C8D6FF", from = V(28, 24, 17), spec = 0.6, diffuse = 0.4, exposure = 0.2, glow = 0.4, bloom = { 0.8, 36, 1 }, lamps = { { V(-26, 34, -30), "FFE2B8", 7, 60 }, { V(34, 26, -26), "8F9CFF", 5, 60 }, { V(0, 6, -28), "FF3B3B", 7, 60, "heat" }, { V(-30, 6, 6), "FF3B3B", 6, 60, "heat" }, { V(30, 6, 6), "FF3B3B", 6, 60, "heat" } } },
	void = { ambient = "14101F", outdoor = "14101F", sun = 2.2, tint = "9FC4FF", from = V(0.5, 0.75, 0.45), spec = 1, diffuse = 0.3, exposure = 0.25, bloom = { 0.8, 30, 0.95 }, lamps = { { V(6, 9, 14), "7A3CFF", 8, 60 }, { V(10, 6, -8), "FFE6D0", 3, 60 }, { V(14, -8, -4), "9F7CFF", 4, 60 } } },
	show = { ambient = "20294C", outdoor = "2C3A70", sun = 1.6, tint = "C8D6FF", from = V(0.55, 0.7, 0.45), spec = 0.7, diffuse = 0.4, exposure = 0.2, bloom = { 0.8, 36, 1 }, lamps = {} },
}
local LOOK_OF = { day = "day", fall = "fall", punch = "fall", wide = "yard", land = "yard", lock = "yard", open = "yard", rise = "yard", build = "void", m1 = "void", m2 = "void", show = "show" }
Player.LOOKS = LOOKS

-- the eclipse's clock of the film, one value every 0.05 s, and from it: where the black disc stands (in sun radii), how dark it is, the rays
local DUSK = { 0.140,0.147,0.167,0.199,0.241,0.288,0.334,0.375,0.406,0.426,0.440,0.454,0.466,0.478,0.489,0.500,0.509,0.518,0.526,0.533,0.540,0.547,0.553,0.560,0.566,0.573,0.579,0.585,0.591,0.598,0.605,0.613,0.622,0.633,0.643,0.654,0.665,0.675,0.685,0.696,0.705,0.715,0.725,0.735,0.747,0.759,0.774,0.792,0.813,0.838,0.864,0.891,0.918,0.944,0.966,0.983,1.000 }
local function eclipse(t)
	local x = math.clamp(t / 0.05, 0, #DUSK - 1.001)
	local u = mix(DUSK[x // 1 + 1], DUSK[x // 1 + 2], x % 1)
	return 2.3 * (1 - io(u / 0.80)), clamp((u - 0.12) / 0.74) ^ 1.5, ss(0.72, 0.90, u)
end

-- ---- the copied movements. tracks.json says what lies where in the buffer; whole numbers are stored as steps from one moment to the next
local Track = {}
Track.__index = Track
local function openTrack(blob, group)
	local e = group
	if e.k then
		local out = buffer.create(e.n * e.w * 2)
		for c = 0, e.w - 1 do
			local at, sum = e.at + c * e.n * 2, 0
			for i = 0, e.n - 1 do
				sum = (sum + buffer.readi16(blob, at + i * 2) + 32768) % 65536 - 32768
				buffer.writei16(out, (i * e.w + c) * 2, sum)
			end
		end
		return setmetatable({ b = out, n = e.n, w = e.w, k = e.k, base = 0 }, Track)
	end
	return setmetatable({ b = blob, n = e.n, w = e.w, base = e.at }, Track)
end
function Track:get(i, c) -- one stored number: moment i from 0, column c from 0
	if self.k then return buffer.readi16(self.b, (i * self.w + c) * 2) * self.k end
	return buffer.readf32(self.b, self.base + (i * self.w + c) * 4)
end
function Track:at(x, c) -- in between two moments
	local i = math.clamp(x // 1, 0, self.n - 1)
	local j = math.min(i + 1, self.n - 1)
	return mix(self:get(i, c), self:get(j, c), clamp(x - i))
end
function Track:vec(x, c) return V(self:at(x, c), self:at(x, c + 1), self:at(x, c + 2)) end
function Track:turn(x, c)
	local a, b, d, e = self:at(x, c), self:at(x, c + 1), self:at(x, c + 2), self:at(x, c + 3)
	return a, b, d, e
end
local function pose(p, a, b, c, d) return CF(p.X, p.Y, p.Z, a, b, c, d) end

function Player.new(kit)
	local table_, plates, heads = kit.table, kit.plates, kit.heads
	local camera = workspace.CurrentCamera
	local undo = {}
	local function set(item, key, value)
		local was = item[key]
		table.insert(undo, function() item[key] = was end)
		item[key] = value
	end
	local folder = make("Folder", { Name = "KingpinFilm" }, workspace)
	table.insert(undo, function() folder:Destroy() end)
	local gui = make("ScreenGui", { Name = "KingpinFilm", IgnoreGuiInset = true, DisplayOrder = 1000, ResetOnSpawn = false, ZIndexBehavior = Enum.ZIndexBehavior.Global }, kit.gui)
	table.insert(undo, function() gui:Destroy() end)

	-- where the shots play
	local F = kit.frame
	local SHOW = F * CF(0, 0, -OUT)
	local PLACE = { yard = F, sky = CF(F.Position + V(0, 8000, 0)) * F.Rotation, void = CF(F.Position + V(0, 14000, 0)) }

	-- ---- tracks
	local tracks = {}
	for name, shot in heads do
		if type(shot) == "table" and shot.g then
			tracks[name] = { a = shot.a, rate = shot.rate }
			for key, group in shot.g do tracks[name][key] = openTrack(kit.tracks, group) end
		end
	end

	-- ---- the pieces
	local STILL = { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Locked = true }
	local function piece(name, look, color, parent)
		local part = kit.mesh(name):Clone()
		for key, value in STILL do part[key] = value end
		part.Name = name
		part.Color = color or Color3.new(1, 1, 1)
		if look == "neon" then part.Material = Enum.Material.Neon; part.CastShadow = false
		elseif look == "metal" then part.Material = Enum.Material.Metal; part.Reflectance = 0.12
		elseif look then part.Material = Enum.Material.Metal; kit.surface(look):Clone().Parent = part end
		part.Parent = parent
		return part
	end
	local moveParts, moveTo = {}, {}
	local function move(part, cf) table.insert(moveParts, part); table.insert(moveTo, cf) end
	local AWAY = CF(0, -5000, 0) + F.Position
	local shown = {}
	local function show(group, yes) -- hidden groups leave the world, so they cost nothing
		if shown[group] ~= yes then shown[group] = yes; group.Parent = if yes then folder else nil end
	end
	local function group(name) local g = make("Folder", { Name = name }, nil); table.insert(undo, function() g:Destroy() end); return g end
	local function at3(list) return V(list[1], list[2], list[3]) end

	-- the crate that opens
	local crateGroup, crate, glows = group("Crate"), {}, {}
	local PIV = heads.PIV
	local pivot = {}
	for i, name in PIV do pivot[name] = i end
	for _, one in table_.rig do
		local part = piece(one.m[1], if one.look == "Case" then "case" else "neon", nil, crateGroup)
		table.insert(crate, { part = part, at = one.at, mid = at3(one.m[2]), size = at3(one.m[3]) })
		if one.look ~= "Case" then table.insert(glows, { part = part, at = one.at, gem = one.look == "Gem" }) end
	end
	local hard = table_.hard
	local GOLD, STEEL, DARK, BLACK = hex("E8AD48"), hex("C2C6D0"), hex("2B2D36"), hex("33363E")
	local pistons = {}
	for _, one in hard.pist do
		table.insert(pistons, { sleeve = piece(one.m[1][1], "metal", DARK, crateGroup), rod = piece(one.m[2][1], "metal", STEEL, crateGroup), one = one, s = { at3(one.m[1][2]), at3(one.m[1][3]) }, r = { at3(one.m[2][2]), at3(one.m[2][3]) } })
	end
	local cables = {}
	for _, one in hard.cables do
		local links = {}
		for i = 1, 12 do links[i] = make("Part", { Shape = Enum.PartType.Cylinder, Material = Enum.Material.Metal, Color = hex("4A4C58"), CastShadow = false, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Locked = true }, crateGroup) end
		table.insert(cables, { one = one, links = links, ends = { piece(hard.ferrule[1], "metal", GOLD, crateGroup), piece(hard.ferrule[1], "metal", GOLD, crateGroup) } })
	end
	local gas = {}
	for side = 1, 2 do
		local st = {}
		for i, m in hard.st do st[i] = { piece(m[1], "metal", BLACK, crateGroup), at3(m[2]), at3(m[3]) } end
		gas[side] = { st = st, eyes = { piece(hard.eye[1], "metal", BLACK, crateGroup), piece(hard.eye[1], "metal", BLACK, crateGroup) } }
	end
	local UP = V(0, 1, 0)
	local function along(from, way) -- a piece that was made along +y
		way = way.Unit
		local axis = UP:Cross(way)
		if axis.Magnitude < 1e-5 then return CF(from) * (if way.Y < 0 then A(math.pi, 0, 0) else CF()) end
		return CF(from) * CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(way.Y, -1, 1)))
	end

	-- the broken ground
	local ground = group("Ground")
	local slabs = {}
	for i, one in table_.slabs do
		slabs[i] = {}
		for _, half in { "top", "side" } do
			local m = one[half]
			table.insert(slabs[i], { piece(m[1], if half == "top" then "ground" else "side", kit.groundColor, ground), at3(m[2]) })
		end
	end
	for i, m in table_.rim do local part = piece(m[1], if i == 1 then "ground" else "side", kit.groundColor, ground); part.CFrame = F * CF(at3(m[2])) end
	local rocks, loose, rising = {}, {}, {}
	local ROCK = hex("8D8580")
	for i = 0, 239 do local m = table_.rocks[i // 80 + 1]; rocks[i + 1] = { part = piece(m[1], "ground", ROCK, ground), mid = at3(m[2]), size = at3(m[3]) } end
	for i = 1, 14 do local m = table_.loose[(i - 1) % #table_.loose + 1]; loose[i] = { part = piece(m[1], "metal", hex("3A2A24"), ground), mid = at3(m[2]), size = at3(m[3]) } end
	local riseGroup = group("Rising")
	for i = 1, 130 do local m = table_.rocks[2]; rising[i] = { part = piece(m[1], "ground", hex("4A4648"), riseGroup), mid = at3(m[2]), size = at3(m[3]) } end
	-- under the slabs: dark, with light in the cracks
	local function floorCard(name, y, bright)
		local wall = make("Part", { Transparency = 1, CastShadow = false, Size = V(104, 0.05, 104), CFrame = F * CF(0, y, 0), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Locked = true }, ground)
		local face = make("SurfaceGui", { Face = Enum.NormalId.Top, LightInfluence = 0, Brightness = bright, MaxDistance = 1e5, SizingMode = Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize = Vector2.new(1024, 1024) }, wall)
		return make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = kit.picture(name) }, face), face
	end
	local under, underFace = floorCard("crater-heat", 0.55, 2)

	-- the gun: every piece in its own colors, black until the light runs over it
	local gunGroup, gun = group("Gun"), {}
	local GUN = { Accent = hex("C9A76A"), Primary = hex("55527A"), Hardware = hex("2A2C3A") }
	for _, one in table_.gun do
		local look = one.look
		local part = piece(one.m[1], if look == "Glow" then "neon" elseif look == "Void" then "void" else "steel", if look == "Glow" then hex("9A6BFF") else GUN[look], gunGroup)
		table.insert(gun, { part = part, i = one.at - 1, mid = at3(one.m[2]), size = at3(one.m[3]), lit = one.lit, look = look, skin = part:FindFirstChildOfClass("SurfaceAppearance"), color = part.Color, on = true })
	end

	-- the letters
	local words, tubes, tubeLamps = group("Letters"), {}, {}
	local LETTER = { Body = hex("3D404C"), Dark = hex("23252E"), Plate = hex("8D929E"), Bolt = hex("C4C8D0") }
	for i, one in table_.letters do
		tubes[i] = {}
		for kind, list in table_.glyphs[one.ch] do for _, m in list do
			local part = piece(m[1], if kind == "Tube" then "neon" elseif kind == "Bolt" then "metal" else "steel", LETTER[kind], words)
			part.CFrame = SHOW * A(0, math.pi, 0) * CF(at3(m[2]) + V(one.x, 4, 0))
			if kind == "Tube" then table.insert(tubes[i], part) end
		end end
		local spot = make("Part", { Transparency = 1, Size = V(1, 1, 1), CFrame = SHOW * CF(-one.cx, 8, -26), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Locked = true }, words)
		tubeLamps[i] = make("PointLight", { Color = kit.color, Range = 55, Brightness = 0 }, spot)
	end

	-- ---- lamps that travel with the crate or the gun
	local lamps = {}
	local function lampSet(look)
		if lamps.of == look then return end
		for _, one in lamps do if type(one) == "table" and one.holder then one.holder:Destroy() end end
		lamps = { of = look }
		for i, one in look.lamps or {} do
			local holder = make("Part", { Transparency = 1, Size = V(1, 1, 1), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Locked = true }, folder)
			lamps[i] = { holder = holder, light = make("PointLight", { Color = if one[2] == "fire" then Color3.new(1, 1, 1) else hex(one[2]), Brightness = one[3], Range = one[4] }, holder), one = one }
		end
	end

	-- ---- layers of pictures
	local function sheets(name, parent, z)
		local p = plates[name]
		local out = { p = p, labels = {}, name = name }
		for i = 1, math.ceil(#p.t / (p.cols * p.rows)) do
			out.labels[i] = make("ImageLabel", { BackgroundTransparency = 1, Image = kit.picture(`{name}-{i}`), ImageRectSize = Vector2.new(p.w, p.h) * kit.half, ZIndex = z, Size = UDim2.fromOffset(1, 1) }, parent)
		end
		return out
	end
	local front, back = {}, {}
	-- the picture behind the gun: a wall that fills the view, far behind it
	local wall = make("Part", { Transparency = 1, CastShadow = false, Size = V(1, 1, 0.2), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Locked = true }, nil)
	table.insert(undo, function() wall:Destroy() end)
	local wallFace = make("SurfaceGui", { Face = Enum.NormalId.Back, LightInfluence = 0, Brightness = 1, MaxDistance = 1e6, SizingMode = Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize = Vector2.new(1020, 463) }, wall)
	make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(), BorderSizePixel = 0, ZIndex = 0 }, wallFace)
	-- Only the pictures of this shot and the next two are in memory, or all of them with Player.KEEP (for a recording)
	local loaded = 0
	local function load(number)
		if loaded == number then return end
		loaded = number
		local wanted = {}
		for i = number, math.min(number + 2, #Player.SHOTS) do
			for _, name in Player.SHOTS[i].front or {} do wanted[name] = true; front[name] = front[name] or sheets(name, gui, 2) end
			for _, name in Player.SHOTS[i].back or {} do wanted[name] = true; back[name] = back[name] or sheets(name, wallFace, 1) end
		end
		if Player.KEEP then return end
		for _, set_ in { front, back } do for name, one in set_ do if not wanted[name] then
			for _, label in one.labels do label:Destroy() end
			set_[name] = nil
		end end end
	end
	local function flip(set_, T, live, size, middle)
		local p = set_.p
		local cell = -1
		if live and T >= p.t[1] - p.step then
			local lo, hi = 1, #p.t
			while lo < hi do local m = (lo + hi + 1) // 2; if p.t[m] <= T then lo = m else hi = m - 1 end end
			if not (lo == #p.t and T > p.t[lo] + p.step + 0.02) then cell = lo - 1 end
		end
		local per = p.cols * p.rows
		for i, label in set_.labels do
			local mine = cell >= 0 and cell // per + 1 == i
			-- a sheet that waits is one dot in the corner, so it stays loaded
			label.Size = if mine then size else UDim2.fromOffset(1, 1)
			label.AnchorPoint = if mine then Vector2.new(0.5, 0.5) else Vector2.zero
			label.Position = if mine then middle else UDim2.fromScale(0, 0)
			if mine then local own = cell % per; label.ImageRectOffset = Vector2.new(own % p.cols * p.px + 2, own // p.cols * p.py + 2) * kit.half end
		end
	end

	-- ---- over everything: dark corners, a flash, bars beside the picture on a very wide screen, the name
	local CENTER = UDim2.fromScale(0.5, 0.5)
	local corners = make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = kit.picture("vignette"), ZIndex = 5 }, gui)
	local flash = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 6 }, gui)
	local bars = {}
	for side = 0, 1 do bars[side + 1] = make("Frame", { AnchorPoint = Vector2.new(side, 0), Position = UDim2.fromScale(side, 0), Size = UDim2.new(0, 0, 1, 0), BackgroundColor3 = Color3.new(), BorderSizePixel = 0, ZIndex = 8 }, gui) end
	local name = make("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 7, Visible = false }, gui)
	local shade = make("Frame", { BackgroundColor3 = hex("04060A"), BorderSizePixel = 0, ZIndex = 7 }, name)
	make("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(0.7, 0.55), NumberSequenceKeypoint.new(1, 1) }) }, shade)
	local stripe = make("Frame", { BackgroundColor3 = kit.color, BorderSizePixel = 0, ZIndex = 8 }, name)
	local function text(font, color, words_) return make("TextLabel", { BackgroundTransparency = 1, FontFace = font, TextColor3 = color, Text = words_, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Center, AutomaticSize = Enum.AutomaticSize.X, ZIndex = 9 }, name) end
	local OSWALD, PLAIN = Font.fromEnum(Enum.Font.Oswald), Font.fromEnum(Enum.Font.TitilliumWeb)
	OSWALD.Weight = Enum.FontWeight.SemiBold
	local grade, kind, title = text(OSWALD, kit.color, kit.label.grade:upper()), text(PLAIN, hex("C9D2DE"), kit.label.type), text(OSWALD, Color3.new(1, 1, 1), kit.label.name:upper())
	local pips = {}
	for i = 1, 12 do pips[i] = make("Frame", { BorderSizePixel = 0, BackgroundColor3 = hex("4A4F5A"), ZIndex = 9 }, name); local K = NumberSequenceKeypoint.new; make("UIGradient", { Rotation = 16.7, Transparency = NumberSequence.new({ K(0, 1), K(0.12, 1), K(0.15, 0), K(0.85, 0), K(0.88, 1), K(1, 1) }) }, pips[i]) end
	local function nameCard(t, high, left)
		name.Visible = t > 0
		if t <= 0 then return end
		local u = high / 720
		local x, y, q, a = left + 70 * u, high * 0.115, 1 - (1 - clamp(t / 0.35)) ^ 3, clamp(t / 0.2)
		local slide = (1 - q) * -40 * u
		shade.Position, shade.Size, shade.BackgroundTransparency = UDim2.fromOffset(left, y - 34 * u), UDim2.fromOffset(high * 16 / 9 * 0.46 * q, 168 * u), 1 - a
		stripe.Position, stripe.Size, stripe.BackgroundTransparency = UDim2.fromOffset(x - 24 * u, y - 34 * u), UDim2.fromOffset(6 * u, 168 * u * q), 1 - a
		for label, spec in { [grade] = { 0, -7, 28, 1 }, [title] = { 0, 37, 70, 1.6 } } do
			label.TextSize, label.TextTransparency = spec[3] * u * 1.25, 1 - a
			label.Size, label.Position = UDim2.fromOffset(0, spec[3] * u * 1.3), UDim2.fromOffset(x + slide * spec[4], y + (spec[2] - spec[3] * 0.65) * u)
		end
		kind.TextSize, kind.TextTransparency, kind.Size = 29 * u, 1 - a, UDim2.fromOffset(0, 24 * u * 1.3)
		kind.Position = UDim2.fromOffset(x + slide + grade.AbsoluteSize.X + 14 * u, y + (-7 - 24 * 0.65) * u)
		for i, pip in pips do
			local on = clamp((t - 0.3 - i * 0.06) / 0.08)
			pip.Position, pip.Size = UDim2.fromOffset(x + (i - 1) * 31 * u, y + 88 * u), UDim2.fromOffset(29.5 * u, 15 * u)
			pip.BackgroundColor3 = hex("4A4F5A"):Lerp(kit.color, on)
			pip.BackgroundTransparency = mix(1, mix(0.45, 0, on), a)
		end
	end

	-- ---- the sky and the light
	local parked = {}
	for _, item in Lighting:GetChildren() do
		if item:IsA("Sky") or item:IsA("Atmosphere") or item:IsA("PostEffect") then table.insert(parked, item); item.Parent = nil end
	end
	table.insert(undo, function() for _, item in parked do item.Parent = Lighting end end)
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds")
	if clouds then set(clouds, "Enabled", clouds.Enabled) end
	for _, key in { "ClockTime", "GeographicLatitude", "Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top", "EnvironmentSpecularScale", "EnvironmentDiffuseScale", "ExposureCompensation", "GlobalShadows", "ShadowSoftness", "FogColor", "FogStart", "FogEnd" } do set(Lighting, key, Lighting[key]) end
	Lighting.FogColor, Lighting.FogStart, Lighting.FogEnd = Color3.new(), 99000, 100000 -- without an Atmosphere the old fog works, and it would cover the skies
	set(camera, "CameraType", Enum.CameraType.Scriptable)
	set(camera, "FieldOfView", camera.FieldOfView)
	set(camera, "CFrame", camera.CFrame)
	local _, yaw = F:ToOrientation()
	local mirrors = {}
	for _, key in { "gold", "gun" } do
		local sky = make("Sky", { Name = "Film-" .. key, CelestialBodiesShown = false, StarCount = 0 }, nil)
		for _, side in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do sky["Skybox" .. side] = kit.picture(`{key}-{side}`) end
		mirrors[key] = sky
		table.insert(undo, function() sky:Destroy() end)
	end
		local paint = make("ColorCorrectionEffect", {}, Lighting)
	local bloom = make("BloomEffect", {}, Lighting)
	for _, it in { paint, bloom } do table.insert(undo, function() it:Destroy() end) end
	local suns = {}
	local function sunFrom(way) -- which clock and latitude let the light come from there
		local key = tostring(way)
		if not suns[key] then
			local best, hour, tilt = -math.huge, 9, 0
			for one = 6.4, 17.6, 0.2 do for other = -80, 80, 5 do
				Lighting.ClockTime, Lighting.GeographicLatitude = one, other
				local close = Lighting:GetSunDirection():Dot(way)
				if close > best then best, hour, tilt = close, one, other end
			end end
			suns[key] = { hour, tilt }
		end
		Lighting.ClockTime, Lighting.GeographicLatitude = suns[key][1], suns[key][2]
	end

	-- the skies: each a wall of 6 by 2 cards, its left half one picture and its right half another
	local FAR = 4096
	local panes = {}
	for key, pane in PANES do
		local out = { group = group("Sky-" .. key), cards = {}, faces = {}, pictures = {} }
		local steps = pane.steps or 1
		for i = 1, steps do out.pictures[i] = {} end
		local w, h = (pane.r - pane.l) * FAR / 6, (pane.t - pane.b) * FAR / 3
		for i = 0, 5 do for j = 0, 2 do
			local part = make("Part", { CastShadow = false, Transparency = 1, Size = V(w, h, 0.2), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Locked = true }, out.group)
			local face = make("SurfaceGui", { Face = Enum.NormalId.Back, LightInfluence = 0, MaxDistance = 1e6, SizingMode = Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize = Vector2.new(512, 512), ZOffset = -1, ZIndexBehavior = Enum.ZIndexBehavior.Global }, part)
			table.insert(out.faces, face)
			local place = CFrame.lookAlong(Vector3.zero, pane.f) * CF(pane.l * FAR + (i + 0.5) * w, pane.t * FAR - (j + 0.5) * h, -FAR)
			table.insert(out.cards, { part, place })
			for step = 1, steps do
				local name = if pane.steps then `sky-{key}{step}-{i // 3 + 1}` else `sky-{key}-{i // 3 + 1}`
				table.insert(out.pictures[step], make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = kit.picture(name), ImageRectOffset = Vector2.new(i % 3, j) * 1024 / 3, ImageRectSize = Vector2.new(1024, 1024) / 3, ZIndex = step }, face))
			end
		end end
		panes[key] = out
	end
	-- the yard's own lamps: they go dim and warm with the dark
	local yardGlow, yardNeon, yardSigns = {}, {}, {}
	if kit.yard then
		for _, item in kit.yard:GetDescendants() do
			if item:IsA("SurfaceAppearance") and item.EmissiveMaskContent.SourceType ~= Enum.ContentSourceType.None then table.insert(yardGlow, { item, item.EmissiveStrength, item.EmissiveTint })
			elseif item:IsA("BasePart") and item.Material == Enum.Material.Neon then table.insert(yardNeon, { item, item.Color })
			elseif item:IsA("SurfaceGui") then table.insert(yardSigns, { item, item.Brightness, item.LightInfluence }) end
		end
	end
	-- what stands where the letters stand, or where the crate lands, is unseen while the film is there
	if kit.yard then
		for _, item in kit.yard:GetDescendants() do
			if item:IsA("BasePart") and item.Transparency < 1 and item.Position.Y + item.ExtentsSize.Y / 2 > F.Y + 12 then
				for _, spot in { { F, -300, 300, -330, 300 }, { SHOW, -1100, 1100, -380, 900 } } do
					local own = spot[1]:PointToObjectSpace(item.Position)
					if own.X > spot[2] and own.X < spot[3] and own.Z > spot[4] and own.Z < spot[5] and own.Y > 0 and own.Y < 400 then set(item, "Transparency", 1); break end
				end
			end
		end
	end
	local glowIs = -1
	local function yardLamps(strength, warm) -- in steps, because it touches thousands of pieces
		local key = math.round(strength * 12) / 12
		if key == glowIs then return end
		glowIs = key
		local tint = Color3.new(1, 1, 1):Lerp(hex("FFB46A"), warm)
		for _, one in yardGlow do one[1].EmissiveStrength = one[2] * key; one[1].EmissiveTint = if key == 1 then one[3] else tint end
		for _, one in yardSigns do one[1].Brightness = one[2] * key end
		for _, one in yardNeon do local c = one[2]; one[1].Color = if key == 1 then c else Color3.new(c.R * tint.R * math.min(key, 1), c.G * tint.G * math.min(key, 1), c.B * tint.B * math.min(key, 1)) end
	end
	table.insert(undo, function() yardLamps(1, 0) end)
	-- the sun on the day's sky: 32 small pictures of how the black disc slides over it, each fading into the next
	local dusk = {}
	do
		local pane, own = PANES.day, SUN_CUT
		local w, h = (pane.r - pane.l) * FAR / 2048 * 508, (pane.t - pane.b) * FAR / 1024 * 508
		local part = make("Part", { CastShadow = false, Transparency = 1, Size = V(w, h, 0.2), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Locked = true }, panes.day.group)
		local face = make("SurfaceGui", { Face = Enum.NormalId.Back, LightInfluence = 0, MaxDistance = 1e6, SizingMode = Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize = Vector2.new(512, 512), ZOffset = -1, ZIndexBehavior = Enum.ZIndexBehavior.Global }, part)
		table.insert(panes.day.faces, face)
		table.insert(panes.day.cards, { part, CFrame.lookAlong(Vector3.zero, pane.f) * CF(pane.l * FAR + (own.X + 256) * (pane.r - pane.l) * FAR / 2048, pane.t * FAR - (own.Y + 256) * (pane.t - pane.b) * FAR / 1024, 4 - FAR) })
		for layer = 1, 2 do
			dusk[layer] = {}
			for sheet = 1, 2 do dusk[layer][sheet] = make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = kit.picture(`dusk-{sheet}`), ImageRectSize = Vector2.new(508, 508) * kit.half, ZIndex = layer }, face) end
		end
	end
	local function drawSun(t) -- t = seconds of the day shot
		local x = math.clamp(t / 0.09, 0, 31)
		for layer = 1, 2 do
			local cell = math.min(x // 1 + layer - 1, 31)
			for sheet = 1, 2 do
				local label, mine = dusk[layer][sheet], cell // 16 + 1 == sheet
				label.ImageTransparency = if not mine then 1 elseif layer == 1 then 0 else 1 - x % 1
				if mine then label.ImageRectOffset = Vector2.new(cell % 4 * 512 + 2, cell % 16 // 4 * 512 + 2) * kit.half end
			end
		end
	end

	local FIRE_COLD, FIRE_HOT, TOT = hex("DFE8FF"), hex("FF2D2D"), 0.56
	local lastShot
	local function draw(T)
		T = math.clamp(T, 0, LASTS - 1e-3)
		local shot, number = Player.SHOTS[1], 1
		for i, one in Player.SHOTS do if T >= one.at then shot, number = one, i end end
		load(number)
		local t, id, place = T - shot.at, shot.name, PLACE[shot.place]
		local tr = tracks[id]
		local x = t * tr.rate
		local base = if id == "wide" or id == "land" or id == "lock" or id == "open" or id == "rise" then place * CF(0, LIFT, 0) elseif id == "show" then SHOW else place
		table.clear(moveParts); table.clear(moveTo)

		-- the camera
		camera.CameraType = Enum.CameraType.Scriptable -- Studio takes it back in Edit and drops the roll
		camera.FieldOfView = tr.cam:at(x, 7)
		camera.CFrame = base * pose(tr.cam:vec(x, 0), tr.cam:turn(x, 3))
		camera.Focus = camera.CFrame * CF(0, 0, -60)
		local eye = camera.CFrame.Position

		-- light
		local look = LOOKS[id] or LOOKS[LOOK_OF[id]]
		local day, prog, dark, rays = kit.day, 0, 1, 0
		if id == "day" then prog, dark, rays = eclipse(t) end
		if lastShot ~= id then
			lastShot = id
			for key, sky in mirrors do sky.Parent = if key == shot.mirror then Lighting else nil end
			mirrors[shot.mirror].SkyboxOrientation = V(0, math.deg(if shot.mirror == "gun" then MIRROR_TURN[id] else yaw), 0)
			for key, pane in panes do show(pane.group, key == shot.pane) end
			if clouds then clouds.Enabled = false end
			lampSet(look)
			if look.from then sunFrom(place:VectorToWorldSpace(look.from.Unit)) else sunFrom(F:VectorToWorldSpace(V(0.50, 0.66, -0.56).Unit)) end
			Lighting.GlobalShadows, Lighting.ShadowSoftness = true, 0.2
			show(crateGroup, tr.crate ~= nil); show(gunGroup, tr.gunp ~= nil); show(words, id == "show")
			show(riseGroup, id == "rise")
			wall.Parent = if shot.back then folder else nil
		end
		show(ground, T >= HIT and T < 17.45)
		local P = tr.P
		if id == "day" then
			local n = LOOKS.yard
			paint.Contrast, paint.Saturation, paint.TintColor = mix(day.grade.contrast, 0, dark), mix(day.grade.saturation, 0, dark), day.grade.tint:Lerp(Color3.new(1, 1, 1), dark)
			bloom.Intensity, bloom.Size, bloom.Threshold = mix(0.3, n.bloom[1], dark), 30, mix(1.6, n.bloom[3], dark)
			Lighting.Ambient, Lighting.OutdoorAmbient = day.ambient:Lerp(hex(n.ambient), dark), day.outdoors:Lerp(hex(n.outdoor), dark)
			Lighting.Brightness, Lighting.ColorShift_Top = mix(day.sun, 0.25, dark), Color3.new():Lerp(hex(n.tint), dark)
			Lighting.EnvironmentSpecularScale, Lighting.EnvironmentDiffuseScale = mix(day.specular, n.spec, dark), mix(day.diffuse, n.diffuse, dark)
			Lighting.ExposureCompensation = mix(day.exposure, n.exposure, dark)
		else
			paint.Contrast, paint.Saturation, paint.TintColor = 0, 0, Color3.new(1, 1, 1)
			bloom.Intensity, bloom.Size, bloom.Threshold = look.bloom[1] * P:at(x, 4) / 0.45, look.bloom[2], look.bloom[3]
			Lighting.Ambient, Lighting.OutdoorAmbient, Lighting.Brightness, Lighting.ColorShift_Top = hex(look.ambient), hex(look.outdoor), look.sun, hex(look.tint)
			Lighting.EnvironmentSpecularScale, Lighting.EnvironmentDiffuseScale = look.spec, look.diffuse
			Lighting.ExposureCompensation = look.exposure + math.log(P:at(x, 5), 2)
		end
		if id == "day" then
			-- how far each step of the sky has come over the one before it
			local at = math.clamp(t / 0.09, 0, #SKY_STEPS - 1.001)
			local step = mix(SKY_STEPS[at // 1 + 1], SKY_STEPS[at // 1 + 2], at % 1)
			for i, pictures in panes.day.pictures do
				for _, picture in pictures do picture.ImageTransparency = 1 - clamp(step - i + 2) end
			end
			drawSun(t)
		end

		local bright = CARD / 2 ^ Lighting.ExposureCompensation
		if shot.pane then
			for _, one in panes[shot.pane].cards do one[1].CFrame = CF(eye) * F.Rotation * one[2] end
			for _, face in panes[shot.pane].faces do face.Brightness = bright end
		end
		wallFace.Brightness = bright
		yardLamps(if id == "day" then mix(1, LOOKS.yard.glow, dark) else look.glow or LOOKS.yard.glow, if id == "day" then dark else 1)

		-- the crate
		local around = base
		if tr.crate then
			local from = base * pose(tr.crate:vec(x, 0), tr.crate:turn(x, 3))
			local size = tr.crate:at(x, 7)
			around = CF(from.Position) * base.Rotation
			local rig, rx = tr, x
			if not tr.pivp then rig, rx = tracks.lock, 0 end
			local joints = { body = CF() }
			for i, key in PIV do joints[key] = pose(rig.pivp:vec(rx, (i - 1) * 3), rig.pivq:turn(rx, (i - 1) * 4)) end
			local function spot(key, p) return joints[key] * p end
			for _, one in crate do
				local j = joints[one.at]
				if one.was ~= size then one.was = size; one.part.Size = one.size * size end
				move(one.part, from * CF(j.Position * size) * j.Rotation * CF(one.mid * size))
			end
			local function put(part, mid, big, cf) -- cf in the crate's own small size
				if part.Size ~= big * size then part.Size = big * size end
				move(part, from * CF(cf.Position * size) * cf.Rotation * CF(mid * size))
			end
			for _, one in pistons do
				local a, b = spot(one.one.o0, at3(one.one.p0)), spot(one.one.o1, at3(one.one.p1))
				put(one.sleeve, one.s[1], one.s[2], along(a, b - a)); put(one.rod, one.r[1], one.r[2], along(b, a - b))
			end
			for _, one in cables do
				local c = one.one
				local a, c1, c2, b = spot(c.a[1], at3(c.a[2])), spot(c.c1[1], at3(c.c1[2])), spot(c.c2[1], at3(c.c2[2])), spot(c.b[1], at3(c.b[2]))
				local function on(u) local w = 1 - u; return a * (w * w * w) + c1 * (3 * w * w * u) + c2 * (3 * w * u * u) + b * (u * u * u) end
				for i, link in one.links do
					local p, q = on((i - 1) / 12), on(i / 12)
					link.Size = V((q - p).Magnitude * size * 1.15, 0.1 * size, 0.1 * size)
					move(link, from * CF((p + q) / 2 * size) * CFrame.lookAlong(Vector3.zero, q - p, V(1, 0, 0)) * A(0, math.pi / 2, 0))
				end
				put(one.ends[1], at3(hard.ferrule[2]), at3(hard.ferrule[3]), along(a, c1 - a)); put(one.ends[2], at3(hard.ferrule[2]), at3(hard.ferrule[3]), along(b, c2 - b))
			end
			local lidRest = pose(tracks.lock.pivp:vec(0, (pivot.lid - 1) * 3), tracks.lock.pivq:turn(0, (pivot.lid - 1) * 4))
			for side, one in gas do
				local a, b = at3(hard.gas.P[side]), joints.lid * (lidRest:Inverse() * at3(hard.gas.Q[side]))
				local way, long = (b - a).Unit, (b - a).Magnitude
				put(one.st[1][1], one.st[1][2], one.st[1][3], along(a, way)); put(one.st[2][1], one.st[2][2], one.st[2][3], along(a + way * math.max(0, long - hard.gas.LP) / 2, way)); put(one.st[3][1], one.st[3][2], one.st[3][3], along(b, -way))
				for i, p in { a, b } do put(one.eyes[i], at3(hard.eye[2]), at3(hard.eye[3]), CF(p) * A(0, 0, math.pi / 2)) end
			end
			-- its light: body, lid, then the stone on each finger
			local order = { body = 0, lid = 1, finger0 = 3, finger1 = 4, finger2 = 5, finger3 = 6, bar0 = 2, bar1 = 2 }
			for _, one in glows do
				local c = if one.gem then order[one.at:sub(1, 7)] or 2 else (if one.at == "lid" then 1 else 0)
				local on = clamp(tr.glow:at(x, c))
				one.part.Color = hex("2A0608"):Lerp(if shot.place == "sky" then hex("FFC460") else hex("FF2A2A"), on)
				one.part.Material = if on > 0.12 then Enum.Material.Neon else Enum.Material.Glass
			end
		end

		-- the broken ground and the stones
		local heat = 0
		if T >= HIT and T < 17.45 then
			local a = T - HIT
			heat = 0.16 + 1.05 * math.exp(-a * 1.7) + 0.03 * math.sin(a * 5.3)
			local s = tracks["s_" .. id]
			local sx
			if id == "wide" then sx = (T - HIT) * s.rate
			elseif s and s.slabsp then sx = (T - s.a) * s.rate
			else s = tracks.s_lock; sx = s.slabsp.n - 1 end
			for i, one in slabs do
				local cf = base * pose(s.slabsp:vec(sx, (i - 1) * 3), s.slabsq:turn(sx, (i - 1) * 4))
				for _, half in one do move(half[1], cf * CF(half[2])) end
			end
			for list, key in { [rocks] = "rocks", [loose] = "loose" } do
				for i, one in list do
					local size = s[key .. "s"]:at(sx, i - 1)
					if size < 0.02 then move(one.part, AWAY) else
						if math.abs((one.was or 0) - size) > 0.01 then one.was = size; one.part.Size = one.size * size end
						move(one.part, base * pose(s[key .. "p"]:vec(sx, (i - 1) * 3), s[key .. "q"]:turn(sx, (i - 1) * 4)) * CF(one.mid * size))
					end
				end
			end
			under.ImageColor3 = Color3.new(1, 1, 1):Lerp(Color3.new(0.25, 0.2, 0.2), clamp(1 - heat))
			underFace.Brightness = 0.6 + 2.4 * heat
		end
		if id == "rise" then
			local s = tracks.s_rise
			for i, one in rising do
				local size = s.rises:at(x, i - 1)
				if size < 0.02 then move(one.part, AWAY) else
					if math.abs((one.was or 0) - size) > 0.02 then one.was = size; one.part.Size = one.size * size end
					move(one.part, base * pose(s.risep:vec(x, (i - 1) * 3), s.riseq:turn(x, (i - 1) * 4)) * CF(one.mid * size))
				end
			end
		end

		-- the gun
		if tr.gunp then
			for _, one in gun do
				local size = tr.guns:at(x, one.i)
				local near = tr.guns:get(math.clamp(x // 1, 0, tr.guns.n - 1), one.i)
				if near < 0.01 then move(one.part, AWAY) else
					if math.abs((one.was or 0) - size) > 0.002 then one.was = size; one.part.Size = one.size * size end
					move(one.part, base * pose(tr.gunp:vec(x, one.i * 3), tr.gunq:turn(x, one.i * 4)) * CF(one.mid * size))
				end
				local on = id ~= "build" or t >= one.lit
				if one.on ~= on then
					one.on = on
					if one.skin then one.skin.Parent = if on then one.part else nil end
					one.part.Color = if on then one.color else hex("020204")
					one.part.Material = if not on then Enum.Material.SmoothPlastic elseif one.look == "Glow" then Enum.Material.Neon else Enum.Material.Metal
				end
			end
			if id == "show" then around = base * CF(tr.gunp:vec(x, 0)) end
		end

		-- the letters light up one after the other
		if id == "show" then
			local rows = table_.tubes.v
			local row = rows[math.clamp(math.floor(t * 30) + 1, 1, #rows)]
			for i, one in tubes do
				local k = clamp((row[i] - 0.1) / 2)
				for _, part in one do part.Color = hex("2A0A0C"):Lerp(kit.color, clamp(k * 1.2)); part.Material = if k > 0.05 then Enum.Material.Neon else Enum.Material.Glass end
				tubeLamps[i].Brightness = 5 * k
			end
		end

		-- lamps
		local fire = FIRE_COLD:Lerp(FIRE_HOT, if id == "fall" then io((t - TOT) / 0.12) else 1)
		local flicker = 1 + 0.18 * math.noise(T * 14, 3) + (if id == "fall" and t > TOT then 0.7 * math.max(0, 1 - (t - TOT) / 0.5) else 0)
		for _, lamp in lamps do
			if type(lamp) == "table" and lamp.holder then
				local follows = lamp.one[5]
				lamp.holder.CFrame = around * CF(lamp.one[1])
				local k = 1
				if follows == "fire" then lamp.light.Color = fire; k = flicker elseif follows == "heat" then k = 0.35 + 0.9 * heat end
				lamp.light.Brightness = lamp.one[3] * k
			end
		end
		workspace:BulkMoveTo(moveParts, moveTo, Enum.BulkMoveMode.FireCFrameChanged)

		-- pictures
		local screen = camera.ViewportSize
		local high = screen.Y
		local wide = high * 678 / 308
		local side = math.max(0, (screen.X - wide) / 2)
		for i = 1, 2 do bars[i].Size = UDim2.new(0, math.ceil(side), 1, 0) end
		local size = UDim2.fromOffset(wide, high)
		for key, one in front do flip(one, T, shot.front and table.find(shot.front, key) ~= nil, size, CENTER) end
		for key, one in back do flip(one, T, shot.back and table.find(shot.back, key) ~= nil, UDim2.fromScale(1, 1), CENTER) end
		if shot.back then
			local FAR = 400
			local tall = 2 * FAR * math.tan(math.rad(camera.FieldOfView) / 2)
			wall.Size = V(tall * 678 / 308, tall, 0.2)
			wall.CFrame = camera.CFrame * CF(0, 0, -FAR)
		end
		corners.ImageTransparency = 1 - clamp(P:at(x, 6) / 0.45)
		flash.BackgroundColor3 = Color3.new(P:at(x, 1), P:at(x, 2), P:at(x, 3))
		flash.BackgroundTransparency = 1 - clamp(P:at(x, 0))
		nameCard(if id == "show" then t - 0.45 else 0, high, side)
	end

	local film = { draw = draw, load = load, lasts = LASTS, looks = LOOKS, gui = gui, wall = wall, folder = folder, panes = panes, mirrors = mirrors, under = underFace, paint = paint, bloom = bloom, yaw = yaw, sunFrom = sunFrom, place = PLACE, show_ = SHOW, yardGlow = yardGlow, yardNeon = yardNeon, glows = glows, gun = gun, tubes = tubes, tubeLamps = tubeLamps }
	function film.lampsOff() lampSet({ lamps = {} }) end
	function film.center(T) -- where the lamps of a moment stand around
		local id
		for _, one in Player.SHOTS do if T >= one.at then id = one end end
		local tr, x = tracks[id.name], (T - id.at) * tracks[id.name].rate
		local base = if id.name == "show" then SHOW elseif id.place == "yard" then F * CF(0, LIFT, 0) else PLACE[id.place]
		if id.name == "show" then return base * CF(tr.gunp:vec(x, 0)) end
		if tr.crate then return CF((base * pose(tr.crate:vec(x, 0), tr.crate:turn(x, 3))).Position) * base.Rotation end
		return base
	end
	function film.glowSet(strength)
		for _, one in yardGlow do one[1].EmissiveStrength = one[2] * strength end
		for _, one in yardSigns do one[1].Brightness = one[2] * strength end
		for _, one in yardNeon do local c = one[2]; one[1].Color = Color3.new(c.R * strength, c.G * strength, c.B * strength) end
		glowIs = -1
	end
	function film.relight() lastShot = nil end
	function film.clear()
		for i = #undo, 1, -1 do pcall(undo[i]) end
		table.clear(undo)
		for _, one in lamps do if type(one) == "table" and one.holder then one.holder:Destroy() end end
	end
	return film
end
return Player
