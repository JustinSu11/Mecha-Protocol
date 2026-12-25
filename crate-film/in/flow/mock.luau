-- Runs the package's own scripts outside Studio in a made-up world: finds mistakes before the PC does.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local V = roblox.Vector3
roblox.implementMethod("Instance", "WaitForChild", function(it, name) return assert(it:FindFirstChild(name), name) end)
local top = roblox.deserializeModel(fs.readFile("KingpinTest.rbxm"))[1]
local function text(name) local all, f = {}, top.Data[name]; for i = 1, #f:GetChildren() do all[i] = f[tostring(i)].Value end; return table.concat(all) end
local function fakeWorld(class, extra)
	local real = roblox.Instance.new(class)
	return setmetatable({}, { __index = function(_, key)
		if extra[key] ~= nil then return extra[key] end
		local value = real[key]
		if type(value) == "function" then return function(_, ...) return value(real, ...) end end
		return value
	end, __newindex = function(_, key, value) if extra[key] ~= nil then extra[key] = value else real[key] = value end end }), real
end
local C = roblox.Color3
local lighting, realLighting = fakeWorld("Folder", { GetSunDirection = function() return V.new(0.34, 0.3, 0.891) end, ClockTime = 12, GeographicLatitude = 0, Brightness = 1, Ambient = C.new(), OutdoorAmbient = C.new(), ColorShift_Top = C.new(), EnvironmentSpecularScale = 1, EnvironmentDiffuseScale = 1, ExposureCompensation = 0, GlobalShadows = true, ShadowSoftness = 0.2, FogEnd = 1e5, FogStart = 0, FogColor = C.new() })
local view = { ViewportSize = roblox.Vector2.new(1280, 720), CFrame = roblox.CFrame.new(), Focus = roblox.CFrame.new(), FieldOfView = 70, CameraType = roblox.Enum.CameraType.Fixed }
local moves = 0
local space, realSpace = fakeWorld("Folder", { CurrentCamera = view, Terrain = roblox.Instance.new("Folder"), BulkMoveTo = function(_, parts, cfs)
	assert(#parts == #cfs); moves = #parts
	for i, cf in cfs do assert(cf.Position.X == cf.Position.X and cf.Position.Magnitude < 1e6, "bad place " .. parts[i].Name) end
end })
local gui, realGui = fakeWorld("Folder", {})
local env = { workspace = space, Vector3 = V, CFrame = roblox.CFrame, Color3 = C, Vector2 = roblox.Vector2, UDim2 = roblox.UDim2, UDim = roblox.UDim, Enum = roblox.Enum, NumberSequence = roblox.NumberSequence, NumberSequenceKeypoint = roblox.NumberSequenceKeypoint, ColorSequence = roblox.ColorSequence, ColorSequenceKeypoint = roblox.ColorSequenceKeypoint, Font = roblox.Font, Instance = roblox.Instance, task = require("@lune/task"), REAL = function(p) return if p == space then realSpace elseif p == lighting then realLighting elseif p == gui then realGui else p end, NOISE = function() return 0 end,
	LOOKAT = function(at, way, ...) local up = ...; assert(select("#", ...) == 0 or up, "lookAlong got nil"); if up then return roblox.CFrame.lookAt(at, at + way, up) end; return roblox.CFrame.lookAt(at, at + way) end }
local storage = { WaitForChild = function(_, n) return top[n] end, FindFirstChild = function() return nil end, Shared = { Skies = "Skies" } }
env.game = { GetService = function(_, name)
	if name == "Lighting" then return lighting elseif name == "ReplicatedStorage" then return storage elseif name == "StarterGui" then return realGui
	elseif name == "RunService" then return { IsRunning = function() return false end } elseif name == "GuiService" then return { ViewportDisplaySize = "Medium" } end
	return {} end }
local cache = {}
local list = serde.decode("json", text("list"))
local known, sizes = {}, {}
for _, one in list do known[one.name] = true end
local pieces = serde.decode("json", text("Pieces"))
local function walk(t) if type(t) == "table" then if type(t[1]) == "string" and known[t[1]] and type(t[3]) == "table" then sizes[t[1]] = t[3] else for _, x in t do walk(x) end end end end
walk(pieces)
local day = { grade = { contrast = 0, saturation = 0, tint = C.new(1, 1, 1) }, ambient = C.new(), outdoors = C.new(), sun = 3, specular = 1, diffuse = 1, exposure = 0 }
local mesh = roblox.Instance.new("MeshPart")
local asked = {}
local function makeKit(frame, _, home, plain)
	return { said = "mock", mesh = function(n) assert(known[n], n); local m = mesh:Clone(); m.Size = V.new(table.unpack(sizes[n] or { 1, 1, 1 })); return m end, surface = function() return roblox.Instance.new("SurfaceAppearance") end,
		picture = function(n) asked[n] = true; return if plain then "" else n end, pieces = pieces, plates = serde.decode("json", text("Plates")), digits = serde.decode("json", text("Digits")), number = 14, pane = function() return roblox.Instance.new('SpecialMesh') end, heads = serde.decode("json", text("Heads")),
		tracks = buffer.fromstring(serde.decompress("zstd", serde.decode and fs.readFile("/tmp/w/flowkit/tracks.zst"))), day = day, frame = roblox.CFrame.new(100, 5, 2642), gui = home, color = C.fromRGB(255, 59, 59), groundColor = C.fromRGB(130, 125, 116), label = { grade = "Calamity", type = "Weapon", name = "Null Lance" } }
end
local function load(script)
	if cache[script] then return cache[script] end
	if script.Name == "make" then return makeKit end
	if script.Name == "TvScale" then return { at = function(v) return v end, size = function(v) return v end, fit = function() end, now = function() return 1 end, of = function() return 1 end } end
	local source = script.Source
	local isGame = script.Parent.Name == "Client"
	if isGame then source = source:gsub("%.Parent = ([^\n;]+)", function(rest)
		if rest:find("^=") then return nil end
		return ".Parent = REAL(" .. rest:gsub("%s*$", ""):gsub(" end$", ")~end") .. ")"
	end):gsub("%)~end%)", ") end") end
	source = source:gsub("math%.noise", "NOISE"):gsub("CFrame%.lookAlong", "LOOKAT"):gsub("CFrame%.identity", "CFrame.new()"):gsub("Vector3%.zero", "Vector3.new()"):gsub("Vector3%.yAxis", "Vector3.new(0, 1, 0)"):gsub("Vector2%.zero", "Vector2.new()"):gsub("Vector2%.one", "Vector2.new(1, 1)"):gsub("Vector3%.one", "Vector3.new(1, 1, 1)"):gsub("[%w_%.]+%.AbsoluteSize", "Vector2.new(80, 80)")
	source = source:gsub("doesGlow%(surface: SurfaceAppearance%): boolean\n[^\n]+", "doesGlow(surface): boolean\n return false")
	local own = table.clone(env); own.script, own.require = script, load
	local ok, chunk = pcall(luau.load, source, { environment = own, debugName = script.Name, injectGlobals = true })
	if not ok then fs.writeFile("/tmp/w/flowkit/bad.luau", source); error(`{script.Name}: {chunk}`) end
	cache[script] = chunk()
	return cache[script]
end
local run = load(top.run)
for _, T in { 0, 1.4, 2.79, 2.8, 2.85, 3.4, 5.1, 5.3, 6.4, 6.5, 7.4, 7.52, 7.9, 8.6, 9.65, 10.4, 11.5, 12.8, 13.3, 14.1, 15, 16.2, 17.44, 17.5, 18.2, 19.4, 19.9, 20.5, 21.2, 22.46, 22.9, 23.5, 25, 27.6, 27.65 } do
	local at = os.clock(); local said = run.still(T)
	print(string.format("%5.2f moved %4d  %4.0f ms  fov %.1f %s", T, moves, (os.clock() - at - 0.3) * 500, view.FieldOfView, said:match("Camera (.*), view")))
end
local study = load(top.study)
local all = study.list()
fs.writeFile("/tmp/w/flowkit/study.json", serde.encode("json", all))
local long = 0
for _, one in all do long += one.hold end
print(#all, "setups,", long, "s")
-- a few setups for real
local KF, KL = load(top.Client.KingpinFilm), load(top.Client.KingpinLooks)
run.off()
local film = KF.new(makeKit(nil, nil, realGui, true)); film.gui = roblox.Instance.new("ScreenGui"); film.gui.Parent = realGui
for i = 1, #all, 7 do print(study.show(film, KL.LOOKS, all[i], i)) end
study.over(film, KL.LOOKS); film.clear()
