-- A trial of the ground, far away from the arena: run it once in Studio (Edit) after the last map's pictures. It takes about a minute, prints
-- TRIAL lines and sets the attribute Trial6 of the workspace to "done". Then Trial6View = "far", "near", "edges" or "low" moves the camera.
-- Question 1: are the stripes on far hills there because the ground is only a crust of 32 studs over nothing?
-- Question 2: does a border between two materials look softer when single cells mix along it?
local terrain, CELL, SQUARE = workspace.Terrain, 4, 32
local HILL, HIGH = 1400, 420
local BASE = Vector3.new(0, 0, 40000)

local function memory()
	return game:GetService("Stats"):GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.TerrainVoxels)
end

-- Writes the ground around `middle` from a function for the height and one for the material, as arena_ground.luau does it.
local function write(middle, reach, shell, heightAt, kindAt)
	local side = SQUARE * CELL
	local count, last = 0, os.clock()
	for left = -reach, reach - side, side do
		for back = -reach, reach - side, side do
			local heights, low, high = {}, math.huge, -math.huge
			for a = 1, SQUARE do
				heights[a] = {}
				for b = 1, SQUARE do
					local h = heightAt(left + (a - 0.5) * CELL, back + (b - 0.5) * CELL)
					heights[a][b], low, high = h, math.min(low, h), math.max(high, h)
				end
			end
			local bottom, top = math.floor(low / CELL) * CELL - shell, math.ceil(high / CELL) * CELL + CELL
			local layers = (top - bottom) / CELL
			local materials, fill = table.create(SQUARE), table.create(SQUARE)
			for a = 1, SQUARE do
				materials[a], fill[a] = table.create(layers), table.create(layers)
				for y = 1, layers do
					materials[a][y], fill[a][y] = table.create(SQUARE, Enum.Material.Air), table.create(SQUARE, 0)
				end
				for b = 1, SQUARE do
					local cells = (heights[a][b] - bottom - 2) / CELL
					local full = math.floor(cells)
					local kind = kindAt(left + (a - 0.5) * CELL, back + (b - 0.5) * CELL)
					for y = 1, layers do
						local share = if y <= full then 1 elseif y == full + 1 then cells - full else 0
						if share > 0 then
							fill[a][y][b], materials[a][y][b] = share, kind
						end
					end
				end
			end
			local from = middle + Vector3.new(left, bottom, back)
			terrain:WriteVoxels(Region3.new(from, from + Vector3.new(side, top - bottom, side)), CELL, materials, fill)
			count += 1
			if os.clock() - last > 0.5 then
				task.wait()
				last = os.clock()
			end
		end
	end
	return count
end

terrain:SetMaterialColor(Enum.Material.LeafyGrass, Color3.fromRGB(49, 68, 28))
terrain:SetMaterialColor(Enum.Material.Ground, Color3.fromRGB(78, 70, 49))

local function hill(x, z)
	local far = math.min(math.sqrt(x * x + z * z) / HILL, 1)
	return HIGH * (0.5 + 0.5 * math.cos(far * math.pi))
end
local function grass()
	return Enum.Material.LeafyGrass
end
for index, shell in { 32, 96, 256 } do
	local before, began = memory(), os.clock()
	write(BASE + Vector3.new((index - 2) * 2900, 0, 0), 1408, shell, hill, grass)
	print(
		`TRIAL hill {index}, crust {shell} studs: {math.round(os.clock() - began)} s, {math.round(memory() - before)} MB of voxels`
	)
end

-- Four round patches of bare earth in grass: a hard border, a ragged one, and single cells that mix over 48 and over 112 studs.
local EDGES = BASE + Vector3.new(0, 0, 9000)
local random = Random.new(5)
local function wavy(x, z)
	return math.noise(x / 70, z / 70, 3.5) * 34 + math.noise(x / 22, z / 22, 8.5) * 12
end
write(EDGES, 1408, 32, function(x, z)
	return math.noise(x / 400, z / 400, 1.5) * 14
end, function(x, z)
	local patch = math.clamp(math.floor((x + 1280) / 640), 0, 3)
	local far = math.sqrt((x + 1280 - 640 * patch - 320) ^ 2 + (z / 1.6) ^ 2) - 190
	if patch > 0 then
		far += wavy(x, z)
	end
	local soft = ({ [0] = 0, 0, 48, 112 })[patch]
	local inside = if soft == 0 then far < 0 else random:NextNumber() < 0.5 - far / soft
	return if inside then Enum.Material.Ground else Enum.Material.LeafyGrass
end)
print("TRIAL patches from the left as `edges` sees them: hard, ragged, mixed over 48, mixed over 112 studs")

-- Question 4: which material keeps the color of acid (front row) and of water (back row), whether one looks toward the sun or away from it?
-- From the left: Rubber, Metal, Foil, Neon in a dark color, Plaster, Fabric.
local POOLS = BASE + Vector3.new(0, 60, 16000)
for row, color in { Color3.fromRGB(41, 62, 26), Color3.fromRGB(28, 69, 84) } do
	for index, material in { "Rubber", "Metal", "Foil", "Neon", "Plaster", "Fabric" } do
		local tile = Instance.new("Part")
		tile.Name, tile.Anchored = `Trial{material}`, true
		tile.Size, tile.Material, tile.Color = Vector3.new(290, 4, 290), (Enum.Material :: any)[material], color
		tile.Position = POOLS + Vector3.new((index - 3.5) * 300, 0, (row - 1.5) * -300)
		tile.Parent = workspace
	end
end

-- Question 5: does a geyser made of Roblox's own soft particles still show from the lifts, up to 3,500 studs away?
-- Left: a jet that falls back. Right: the same with steam that drifts off.
local GEYSER = BASE + Vector3.new(0, 0, 24000)
local function jet(x, details)
	local mouth = Instance.new("Part")
	mouth.Name, mouth.Anchored, mouth.CanCollide, mouth.Transparency = "TrialJet", true, false, 1
	mouth.Size, mouth.Position = Vector3.new(16, 1, 16), GEYSER + Vector3.new(x, 0, 0)
	for _, detail in details do
		local emitter = Instance.new("ParticleEmitter")
		emitter.Texture = "rbxasset://textures/particles/smoke_main.dds"
		emitter.EmissionDirection = Enum.NormalId.Top
		emitter.Rotation, emitter.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-30, 30)
		for name, value in detail do
			(emitter :: any)[name] = value
		end
		emitter.Parent = mouth
	end
	mouth.Parent = workspace
end
local water = {
	Color = ColorSequence.new(Color3.fromRGB(150, 230, 60), Color3.fromRGB(225, 245, 205)),
	Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 16),
		NumberSequenceKeypoint.new(0.5, 34),
		NumberSequenceKeypoint.new(1, 60),
	}),
	Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(0.7, 0.45),
		NumberSequenceKeypoint.new(1, 1),
	}),
	Speed = NumberRange.new(125, 150),
	Acceleration = Vector3.new(0, -52, 0),
	Lifetime = NumberRange.new(3, 4.2),
	SpreadAngle = Vector2.new(5, 5),
	Rate = 40,
	LightEmission = 0.25,
	LightInfluence = 0.8,
}
local steam = {
	Color = ColorSequence.new(Color3.fromRGB(235, 245, 225)),
	Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 40), NumberSequenceKeypoint.new(1, 130) }),
	Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1) }),
	Speed = NumberRange.new(50, 70),
	Acceleration = Vector3.new(9, 0, 3),
	Lifetime = NumberRange.new(5, 7),
	SpreadAngle = Vector2.new(9, 9),
	Rate = 7,
	LightInfluence = 0.8,
}
jet(-150, { water })
jet(150, { water, steam })

local VIEWS = {
	geysernear = { GEYSER + Vector3.new(0, 175, 800), GEYSER + Vector3.new(0, 120, 0) },
	geyserfar = { GEYSER + Vector3.new(0, 175, 3500), GEYSER + Vector3.new(0, 120, 0) },
	-- The map's cameras look along -Z in `air` and `hero`, and the sun stands along X.
	poolsnorth = { POOLS + Vector3.new(0, 300, 1300), POOLS },
	poolssouth = { POOLS + Vector3.new(0, 300, -1300), POOLS },
	poolseast = { POOLS + Vector3.new(-1700, 300, 0), POOLS },
	poolswest = { POOLS + Vector3.new(1700, 300, 0), POOLS },
	far = { BASE + Vector3.new(0, 700, 5200), BASE + Vector3.new(0, 150, 0) },
	near = { BASE + Vector3.new(0, 420, 2300), BASE + Vector3.new(0, 250, 0) },
	edges = { EDGES + Vector3.new(0, 420, 1500), EDGES + Vector3.new(0, 0, 0) },
	low = { EDGES + Vector3.new(640, 175, 700), EDGES + Vector3.new(640, 0, 0) },
}
workspace:GetAttributeChangedSignal("Trial6View"):Connect(function()
	local name = workspace:GetAttribute("Trial6View")
	-- Question 3: the pictures of the rock drawn half as large, so its cracks are sharper next to the camera.
	if name == "rock" then
		for _, material in { "Rock", "Slate", "Basalt" } do
			local variant = game:GetService("MaterialService"):FindFirstChild(`YardTerrain{material}`)
			variant.StudsPerTile /= 2
			print(`TRIAL {material} covers {variant.StudsPerTile} studs`)
		end
		return
	end
	local view = VIEWS[name]
	local camera = workspace.CurrentCamera
	camera.CameraType, camera.FieldOfView = Enum.CameraType.Scriptable, 70
	camera.CFrame = CFrame.lookAt(view[1], view[2])
	print(`TRIAL view {workspace:GetAttribute("Trial6View")}`)
end)
workspace:SetAttribute("Trial6", "done")
print("TRIAL done")
