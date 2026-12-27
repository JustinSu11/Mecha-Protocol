-- Runs NewLook.luau without Studio, on a made-up slope: lune run try_new.luau <MapNew_dry_dock.rbxmx>. It finds slips in the script and
-- in the packed data, not how it looks.
local fs, luau, process, serde = require("@lune/fs"), require("@lune/luau"), require("@lune/process"), require("@lune/serde")
local roblox, task = require("@lune/roblox"), require("@lune/task")
local Vector3, Vector2, CFrame, Color3, Enum = roblox.Vector3, roblox.Vector2, roblox.CFrame, roblox.Color3, roblox.Enum

local pack = roblox.deserializeModel(fs.readFile(process.args[1]))[1]
local source = string.gsub(pack.Main.Source, "ACROSS, DOWN, FAR, MOST, BLOCK = 800, 450", "ACROSS, DOWN, FAR, MOST, BLOCK = 96, 54")
local plan = luau.load(pack.Plan.Source, { environment = { Vector3 = Vector3 } })()

local function thing(class, values)
	local kids, own = {}, values or {}
	own.ClassName = class
	return setmetatable({}, {
		__index = function(self, key)
			local calls = {
				IsA = function(_, name)
					return name == class or (name == "BasePart" and class == "MeshPart")
				end,
				GetChildren = function()
					return table.clone(kids)
				end,
				GetDescendants = function()
					local all = {}
					for _, kid in kids do
						table.insert(all, kid)
						for _, more in kid:GetDescendants() do
							table.insert(all, more)
						end
					end
					return all
				end,
				FindFirstChild = function(_, name)
					for _, kid in kids do
						if kid.Name == name then
							return kid
						end
					end
					return nil
				end,
				FindFirstChildOfClass = function(_, name)
					for _, kid in kids do
						if kid.ClassName == name then
							return kid
						end
					end
					return nil
				end,
				Clone = function()
					local copy = thing(class, table.clone(own))
					for _, kid in kids do
						kid:Clone().Parent = copy
					end
					return copy
				end,
				Destroy = function(it)
					it.Parent = nil
				end,
				_kids = kids,
			}
			if calls[key] ~= nil then
				return calls[key]
			end
			if own[key] ~= nil then
				return own[key]
			end
			for _, kid in kids do
				if kid.Name == key then
					return kid
				end
			end
			return nil
		end,
		__newindex = function(self, key, value)
			if key == "Parent" then
				if own.Parent then
					local at = table.find(own.Parent._kids, self)
					if at then
						table.remove(own.Parent._kids, at)
					end
				end
				if value then
					table.insert(value._kids, self)
				end
			end
			own[key] = value
		end,
	})
end

local built, corners, faces, images = 0, 0, 0, 0
local assets = {
	CreateEditableImage = function()
		images += 1
		return { WritePixelsBuffer = function(_, _, size, all)
			assert(buffer.len(all) == size.X * size.Y * 4, "wrong picture size")
		end }
	end,
	CreateEditableMesh = function()
		local v, f = 0, 0
		local function add()
			v += 1
			assert(v < 60000 * 3, "too many corners")
			return v
		end
		return {
			AddVertex = function(_, p)
				assert(p.X == p.X and p.Magnitude < 2048, `corner at {p}`)
				corners += 1
				return add()
			end,
			AddNormal = function(_, n)
				assert(math.abs(n.Magnitude - 1) < 0.05, `normal {n}`)
				return add()
			end,
			AddUV = add,
			AddColor = function(_, c)
				assert(c.R >= 0 and c.R <= 1 and c.G == c.G, `color {c}`)
				return add()
			end,
			AddTriangle = function()
				f += 1
				faces += 1
				assert(f < 20000, "too many faces")
				return f
			end,
			SetFaceNormals = function() end,
			SetFaceUVs = function() end,
			SetFaceColors = function() end,
			Destroy = function() end,
		}
	end,
	CreateMeshPartAsync = function()
		built += 1
		return thing("MeshPart", { Size = Vector3.one * 100, Transparency = 0 })
	end,
}
-- Lune has no base64, so python unpacks each piece of data once.
local function unpacked(folder)
	local all = {}
	for index = 1, #folder:GetChildren() do
		all[index] = folder[tostring(index)].Value
	end
	local code = "import sys,base64,zstandard;sys.stdout.buffer.write(zstandard.ZstdDecompressor().decompress(base64.b64decode(open(sys.argv[1]).read())))"
	fs.writeFile("/tmp/try_new.txt", table.concat(all))
	local ran = process.exec("python3", { "-c", code, "/tmp/try_new.txt" })
	assert(ran.ok, ran.stderr)
	return buffer.fromstring(ran.stdout)
end

-- Today's map: one of each rock, a pink stone and a steel beam.
local workspace, attributes, signals = thing("Workspace", { Name = "Workspace" }), { ArenaTrial = true }, {}
local yard, arena, marks = thing("Folder", { Name = "SoloYard" }), thing("Folder", { Name = "Arena" }), thing("Folder", { Name = "Landmarks" })
yard.Parent, arena.Parent, marks.Parent = workspace, yard, arena
for name, look in plan.models do
	if process.args[2] ~= "all" and name ~= "Fin" and name ~= "Boulder1" then
		continue
	end
	local model = thing("Model", { Name = name })
	for part in look.names do
		thing("MeshPart", { Name = part, Size = look.size, CFrame = CFrame.new(100, 0, 50), Transparency = 0, CastShadow = true, Color = Color3.new(0.8, 0.5, 0.5), Material = Enum.Material.Rock, MaterialVariant = "" }).Parent = model
	end
	model.Parent = marks
end
local stone = thing("MeshPart", { Name = "Stone", Size = Vector3.one, Transparency = 0, Color = Color3.new(0.82, 0.49, 0.48), Material = Enum.Material.Rock, MaterialVariant = "" })
local steel = thing("MeshPart", { Name = "Beam", Size = Vector3.one, Transparency = 0, Color = Color3.new(0.4, 0.4, 0.4), Material = Enum.Material.Rock, MaterialVariant = "" })
stone.Parent, steel.Parent = arena, arena
local colors = {}
workspace.Terrain = {
	GetMaterialColor = function(_, m)
		return colors[m.Name] or Color3.new(0.5, 0.4, 0.4)
	end,
	SetMaterialColor = function(_, m, c)
		assert(m and c.R >= 0 and c.R <= 1)
		colors[m.Name] = c
	end,
}
local view = Vector2.new(1600, 900)
local look = CFrame.lookAt(Vector3.new(0, 300, 0), Vector3.new(800, 0, 400))
workspace.CurrentCamera = {
	ViewportSize = view,
	CFrame = look,
	ViewportPointToRay = function(_, x, y)
		local p = Vector3.new((x / view.X - 0.5) * 2 * 1.2, -(y / view.Y - 0.5) * 2 * 0.7, -1)
		return { Origin = look.Position, Direction = look:VectorToWorldSpace(p).Unit }
	end,
}
workspace.Raycast = function(_, from, way, params)
	if params.FilterType == Enum.RaycastFilterType.Exclude then
		return nil
	end
	assert(#params.FilterDescendantsInstances == 1)
	if way.Y >= -1 then
		return nil
	end
	local t = -from.Y / way.Y
	if t > 1 then
		return nil
	end
	local p = from + way * t
	local name = if p.X // 60 % 2 == 0 then "Sand" elseif p.Z // 60 % 2 == 0 then "Snow" else "Rock"
	return { Position = p, Distance = (p - from).Magnitude, Normal = Vector3.new(0, 1, 0), Material = Enum.Material[name] }
end
workspace.GetAttribute = function(_, name)
	return attributes[name]
end
workspace.SetAttribute = function(_, name, value)
	attributes[name] = value
	if signals[name] and value then
		signals[name]()
	end
end
workspace.GetAttributeChangedSignal = function(_, name)
	return { Connect = function(_, call)
		signals[name] = call
	end }
end

local function lines(name)
	return name
end
local environment = {
	workspace = workspace,
	script = { Parent = pack },
	game = { PlaceId = 0, GetService = function(_, name)
		return if name == "AssetService" then assets else {}
	end },
	task = { wait = function() end },
	require = function()
		return plan
	end,
	Vector3 = Vector3, Vector2 = Vector2, CFrame = CFrame, Color3 = Color3, Enum = Enum,
	Content = { fromObject = lines },
	Instance = { new = function(class)
		return thing(class, { Name = class })
	end },
	RaycastParams = { new = function()
		return {}
	end },
	unpacked = unpacked,
}
-- Only the unpacking is swapped for python.
local from = string.find(source, "local function data(name): buffer", 1, true)
local to = select(2, string.find(source, "\nend\n", from, true))
source = string.sub(source, 1, from - 1) .. "local function data(name): buffer return unpacked(HERE[name]) end\n" .. string.sub(source, to)
local said
environment.print = function(text)
	said = text
	print(text)
end
luau.load(source, { environment = environment, debugName = "NewLook" })()
for _, word in { "on", "ground", "ground 0.9 0.9 0.8", "rock 0.9 0.9 0.9", "off" } do
	built, corners, faces, images = 0, 0, 0, 0
	workspace:SetAttribute("MapNew", word)
	assert(string.find(said, "NEWLOOK OK"), word)
	print(`  {built} meshes, {corners} corners, {faces} faces, {images} pictures; stone {stone.Color}, steel {steel.Color}`)
end
assert(not workspace:FindFirstChild("NewGround"), "the ground is still there after off")
assert(math.abs(stone.Color.R - 0.82) < 0.01, "the stone kept its new color")
print("OK")
