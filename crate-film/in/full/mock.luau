-- Tries the player outside Studio: real tracks, made-up world. lune run mock.luau
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local V = roblox.Vector3
local D = "/tmp/w/rb/data/"
local function fakeWorld(class, extra)
	local real = roblox.Instance.new(class)
	return setmetatable({}, { __index = function(_, key)
		if extra[key] ~= nil then return extra[key] end
		local value = real[key]
		if type(value) == "function" then return function(_, ...) return value(real, ...) end end
		return value
	end, __newindex = function(_, key, value) if extra[key] ~= nil then extra[key] = value else real[key] = value end end }), real
end
local moves, clones = 0, 0
local last = {}
local lighting, realLighting = fakeWorld("Folder", { ClockTime = 12, GeographicLatitude = 0, Brightness = 1, Ambient = roblox.Color3.new(), OutdoorAmbient = roblox.Color3.new(), ColorShift_Top = roblox.Color3.new(), EnvironmentSpecularScale = 1, EnvironmentDiffuseScale = 1, ExposureCompensation = 0, GlobalShadows = true, ShadowSoftness = 0.2, FogEnd = 1e5, FogStart = 0, FogColor = roblox.Color3.new(), GetSunDirection = function() return V.new(0, 1, 0) end })
local view = { ViewportSize = roblox.Vector2.new(1280, 720), CFrame = roblox.CFrame.new(), Focus = roblox.CFrame.new(), FieldOfView = 70, CameraType = roblox.Enum.CameraType.Fixed }
local terrain = roblox.Instance.new("Folder")
local space, realSpace = fakeWorld("Folder", { CurrentCamera = view, Terrain = terrain, BulkMoveTo = function(_, parts, cfs)
	assert(#parts == #cfs); moves = #parts
	for i, cf in cfs do assert(cf.Position.X == cf.Position.X and cf.Position.Magnitude < 1e6, "bad place"); last[parts[i]] = cf end
end })
local Instance = { new = function(class) local it = roblox.Instance.new(class); return it end }
local env = { game = { GetService = function(_, name) return if name == "Lighting" then lighting else nil end }, workspace = space, Vector3 = V, CFrame = roblox.CFrame, Color3 = roblox.Color3, Vector2 = roblox.Vector2, UDim2 = roblox.UDim2, Enum = roblox.Enum, NumberSequence = roblox.NumberSequence, NumberSequenceKeypoint = roblox.NumberSequenceKeypoint, Font = roblox.Font }
-- parents that are stand-ins
env.Instance = { new = function(class)
	local real = roblox.Instance.new(class)
	return real
end }
local source = fs.readFile("/tmp/w/rb/luau/full/player.luau")
source = source:gsub("it%.Parent = parent", "it.Parent = REAL(parent)"):gsub("sky%.Parent = if key == shot%.mirror then Lighting else nil", "sky.Parent = if key == shot.mirror then REAL(Lighting) else nil"):gsub("math%.noise", "NOISE"):gsub("grade%.AbsoluteSize%.X", "80"):gsub("Vector3%.zero", "Vector3.new()"):gsub("Vector2%.zero", "Vector2.new()")
source = source:gsub("CFrame%.lookAlong%(Vector3%.new%(%), (.-), V%(1, 0, 0%)%)", "CFrame.lookAt(Vector3.new(), %1, V(1, 0, 0))")
env.REAL = function(p) if p == space then return realSpace elseif p == lighting then return realLighting end; return p end
env.NOISE = function() return 0 end
source = source:gsub("CFrame%.lookAlong%(Vector3%.new%(%), pane%.f%)", "CFrame.lookAt(Vector3.new(), pane.f)")
local Player = luau.load(source, { environment = env, debugName = "player", injectGlobals = true })()
local json = function(n) return serde.decode("json", fs.readFile(D .. n .. ".txt")) end
local list, known = json("list"), {}
for _, one in list do known[one.name] = true end
local sizes = {}
local function walk(t) if type(t) == 'table' then if type(t[1]) == 'string' and known[t[1]] and type(t[3]) == 'table' then sizes[t[1]] = t[3] else for _, x in t do walk(x) end end end end
walk(json('table'))
local mesh = roblox.Instance.new("MeshPart")
local clear = { air = { density = .3, haze = 1, color = roblox.Color3.new(), decay = roblox.Color3.new() }, grade = { contrast = 0, saturation = 0, tint = roblox.Color3.new(1, 1, 1) } }
local kit = { mesh = function(n) assert(known[n], n); clones += 1; local m = mesh:Clone(); m.Size = V.new(table.unpack(sizes[n])); return m end, surface = function() return roblox.Instance.new("SurfaceAppearance") end, picture = function(n) return n end,
	table = json("table"), plates = json("plates"), heads = json("heads"), tracks = buffer.fromstring(fs.readFile("/tmp/w/rb/solid/out/tracks.bin")), day = { air = clear.air, grade = clear.grade, ambient = roblox.Color3.new(), outdoors = roblox.Color3.new(), sun = 3, specular = 1, diffuse = 1, exposure = 0 },
	half = 0.5, frame = roblox.CFrame.new(100, 5, 2642), gui = roblox.Instance.new("Folder"), color = roblox.Color3.fromRGB(255, 59, 59), groundColor = roblox.Color3.fromRGB(130, 125, 116), label = { grade = "Calamity", type = "Weapon", name = "Null Lance" } }
local began = os.clock()
local film = Player.new(kit)
print("made", clones, "pieces in", os.clock() - began)
local worst = 0
for _, T in { 0, 1.4, 2.79, 2.8, 3.4, 5.1, 5.3, 6.4, 6.5, 7.4, 7.52, 7.88, 7.9, 8.6, 9.6, 9.65, 10.4, 11.5, 12.7, 12.8, 13.3, 14.0, 14.1, 15, 16.2, 17, 17.44, 17.5, 18.2, 18.9, 19.4, 19.8, 19.9, 20.5, 21.2, 21.9, 22.46, 22.9, 23.5, 25, 27.6, 27.65 } do
	local at = os.clock(); film.draw(T); local took = os.clock() - at; worst = math.max(worst, took)
	print(string.format("%5.2f  moved %4d  %4.1f ms  fov %.1f  camera %s", T, moves, took * 1000, view.FieldOfView, tostring(view.CFrame.Position)))
end
-- where everything stands at some moments, for look.py
local out = {}
local function dump(T)
	table.clear(last); film.draw(T)
	local parts = {}
	for _, part in realSpace:GetDescendants() do
		if part:IsA("MeshPart") then
			local cf = last[part] or part.CFrame
			table.insert(parts, { part.Name, { cf:GetComponents() }, { part.Size.X, part.Size.Y, part.Size.Z }, { part.Color.R, part.Color.G, part.Color.B }, part.Material.Name })
		end
	end
	table.insert(out, { T = T, cam = { view.CFrame:GetComponents() }, fov = view.FieldOfView, parts = parts })
end
for _, T in { 3.2, 7.6, 8.6, 10.6, 11.6, 13.2, 15.2, 18.6, 20.4, 21.8, 25 } do dump(T) end
fs.writeFile("/tmp/w/rb/dump.json", serde.encode("json", out))
local study = luau.load(fs.readFile("/tmp/w/rb/luau/full/study.luau"), { debugName = "study" })()
fs.writeFile("/tmp/w/rb/study.json", serde.encode("json", study.list()))
fs.writeFile("/tmp/w/rb/colors.json", serde.encode("json", study.colors()))
print(#study.list(), "setups; middle at 8.6", film.center(8.6).Position, "20.4", film.center(20.4).Position, "24.1", film.center(24.1).Position)
film.clear()
