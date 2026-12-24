--!nonstrict
-- LOCAL COPY ONLY. Which way loads our own meshes best, and how to make rock glow. Stands far above the map.
local AssetService = game:GetService("AssetService")
local Lighting = game:GetService("Lighting")
local Moon = require(script.Parent:WaitForChild("MoonBreak"))
local DIR = "rbxasset://crate-film/"
local BASE = CFrame.new(0, 12000, 0)
local camera = workspace.CurrentCamera
local home = Instance.new("Folder")
home.Name = "Probe"
home.Parent = workspace
local function holder(at, color)
	local part = Instance.new("Part")
	part.Anchored, part.CanCollide, part.CanQuery, part.CastShadow = true, false, false, false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = color or Color3.new(1, 1, 1)
	part.Size = Vector3.one
	part.CFrame = at
	part.Parent = home
	return part
end
local function special(file, picture, at, size, tint, material)
	local part = holder(at)
	part.Material = material or part.Material
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.FileMesh
	mesh.MeshId = DIR .. file
	mesh.TextureId = picture and DIR .. picture or ""
	mesh.VertexColor = tint or Vector3.one
	mesh.Scale = Vector3.one * size
	mesh.Parent = part
	return part
end
local function full(file, picture, at, size, material)
	local worked, made = pcall(function()
		return AssetService:CreateMeshPartAsync(Content.fromUri(DIR .. file), {
			CollisionFidelity = Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Precise,
		})
	end)
	print("PROBE CreateMeshPartAsync", file, worked, if worked then made.MeshSize else made)
	if not worked then
		return
	end
	made.Anchored, made.CanCollide, made.CastShadow = true, false, false
	made.Material = material or Enum.Material.SmoothPlastic
	made.Color = Color3.new(1, 1, 1)
	made.TextureID = if picture then DIR .. picture else ""
	made.Size = made.MeshSize * size
	made.CFrame = at
	made.Parent = home
	return made
end

-- Row 1, from left to right.
local x = -5 * 60
local function nextSpot(y)
	x += 60
	return BASE * CFrame.new(x, y or 0, -300)
end
special("ball.mesh", "ball.png", nextSpot(), 24) -- 1 white cap up?
special("p02-crust.mesh", "moon-crust.png", nextSpot(), 50) -- 2
special("p02-rock.mesh", "moon-rock-glow.png", nextSpot(), 50) -- 3
special("p02-rock.mesh", "moon-rock-glow.png", nextSpot(), 50, Vector3.new(4, 4, 4)) -- 4 overbright
special("p02-rock.mesh", "moon-rock-glow.png", nextSpot(), 50, Vector3.one, Enum.Material.Neon) -- 5 neon
special("p02-rock.mesh", "moon-rock-glow.png", nextSpot(), 50, Vector3.new(4, 4, 4), Enum.Material.Neon) -- 6 neon, overbright
-- Row 2, below.
x = -5 * 60
full("ball.mesh", "ball.png", nextSpot(-75), 24) -- 1
full("p02-crust.mesh", "moon-crust.png", nextSpot(-75), 50) -- 2
full("p02-rock.mesh", "moon-rock-glow.png", nextSpot(-75), 50) -- 3
full("p02-rock.mesh", "moon-rock-glow.png", nextSpot(-75), 50, Enum.Material.Neon) -- 4
local lit = full("p02-rock.mesh", nil, nextSpot(-75), 50) -- 5: SurfaceAppearance with an emissive mask
if lit then
	local worked, why = pcall(function()
		local surface = Instance.new("SurfaceAppearance")
		surface.ColorMapContent = Content.fromUri(DIR .. "moon-rock.png")
		surface.EmissiveMaskContent = Content.fromUri(DIR .. "moon-rock-glow.png")
		surface.EmissiveStrength = 5
		surface.EmissiveTint = Color3.new(1, 0.6, 0.2)
		surface.Parent = lit
	end)
	print("PROBE SurfaceAppearance", worked, why)
end

-- The real moon in its pieces: 1,320 studs wide, 1,700 studs away.
local R = 660
local MIDDLE = BASE * CFrame.new(0, 0, -6000)
local moving = {}
for _, piece in Moon.pieces do
	local rock = special(piece.name .. "-rock.mesh", "moon-rock-glow.png", MIDDLE, R)
	local crust = piece.crust and special(piece.name .. "-crust.mesh", "moon-crust.png", MIDDLE, R)
	table.insert(moving, { piece = piece, rock = rock, crust = crust })
end
local function moonAt(t)
	for _, one in moving do
		local x, y, z, a, b, c, d = Moon.sample(one.piece, t)
		local at = MIDDLE * CFrame.new(x * R, y * R, z * R, a, b, c, d)
		one.rock.CFrame = at
		if one.crust then
			one.crust.CFrame = at
		end
	end
end

-- The fire on a card: 64 moments on four sheets.
local wall = holder(BASE * CFrame.new(3000, 0, -900))
wall.Transparency, wall.Size = 1, Vector3.new(700, 700, 0.2)
local surface = Instance.new("SurfaceGui")
surface.Face, surface.LightInfluence, surface.Brightness, surface.MaxDistance = Enum.NormalId.Back, 0, 2, 1e6
surface.SizingMode, surface.CanvasSize = Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(1024, 1024)
surface.Parent = wall
local pages = {}
for index = 1, 4 do
	local page = Instance.new("ImageLabel")
	page.Size, page.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	page.Image = DIR .. "fireball-" .. index .. ".png"
	page.ImageRectSize = Vector2.new(256, 256)
	page.Parent = surface
	pages[index] = page
end
local function fireAt(frame)
	for index, page in pages do
		page.ImageTransparency = if index == frame // 16 + 1 then 0 else 1
	end
	pages[frame // 16 + 1].ImageRectOffset = Vector2.new(frame % 16 % 4, frame % 16 // 4) * 256
end

local cameraStep = nil
local function look(from, to)
	if cameraStep then
		cameraStep:Disconnect()
	end
	cameraStep = game:GetService("RunService").RenderStepped:Connect(function()
		camera.CameraType = Enum.CameraType.Scriptable
		camera.FieldOfView = 60
		camera.CFrame = CFrame.lookAt(from, to)
	end)
end
-- workspace attribute ProbeShow: "rows", "whole", "gaps", "burst", "film" (moves for 5 seconds), "fire"
workspace:GetAttributeChangedSignal("ProbeShow"):Connect(function()
	local what = workspace:GetAttribute("ProbeShow")
	Lighting.FogEnd = 1e7
	if what == "rows" then
		look(BASE * Vector3.new(0, -30, 60), BASE * Vector3.new(0, -35, -300))
	elseif what == "fire" then
		look(BASE * Vector3.new(3000, 0, 0), BASE * Vector3.new(3000, 0, -900))
		for frame = 0, 63 do
			fireAt(frame)
			task.wait(1 / 30)
		end
		fireAt(20)
	else
		look(MIDDLE * Vector3.new(0, 0, 1900), MIDDLE.Position)
		if what == "film" then
			local began, count = os.clock(), 0
			while os.clock() - began < 5 do
				moonAt(os.clock() - began - 1)
				count += 1
				task.wait()
			end
			print("PROBE film", count / 5, "frames a second")
		else
			moonAt(if what == "whole" then -1 elseif what == "gaps" then -0.02 else 0.5)
		end
	end
	workspace:SetAttribute("ProbeDone", what)
end)
moonAt(-1)
fireAt(0)
print("PROBE ready")
