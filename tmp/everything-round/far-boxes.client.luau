-- Throwaway try: what does Roblox still draw far away at graphics level 1? Run on the client in Play, by script input.
-- Four rows of cubes of 100 studs, at six distances from the camera:
--   red    a plain part (it should vanish at about 500)
--   green  an unseen small part with a BoxHandleAdornment
--   blue   an unseen part of 2,048 studs with a SpecialMesh scaled down to 100
--   white  as green, but behind a wall of 300 studs that stands 100 studs in front of the camera's side (it must stay hidden)
local cam = workspace.CurrentCamera
local folder = Instance.new("Folder")
folder.Name = "FarBoxes"
folder.Parent = workspace
local from = cam.CFrame.Position
local look = (cam.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit
local base = CFrame.lookAt(from, from + look)
local COLORS = { red = Color3.new(1, 0, 0), green = Color3.new(0, 1, 0), blue = Color3.new(0, 0, 1), white = Color3.new(1, 1, 1) }

local function part(name, size, at)
	local made = Instance.new("Part")
	made.Name, made.Size, made.CFrame = name, size, at
	made.Anchored, made.CanCollide, made.CanQuery, made.CanTouch, made.CastShadow = true, false, false, false, false
	made.Parent = folder
	return made
end
local function box(at, color)
	local holder = part("Holder", Vector3.one, at)
	holder.Transparency = 1
	local adorn = Instance.new("BoxHandleAdornment")
	adorn.Adornee, adorn.Size, adorn.Color3 = holder, Vector3.one * 100, color
	adorn.AlwaysOnTop, adorn.ZIndex, adorn.Transparency = false, 0, 0
	adorn.Parent = holder
end

for step, far in { 400, 700, 1000, 1500, 2500, 4000 } do
	-- Each row goes out to the side as it goes away, so none hides the next one.
	local spread = far * 0.12
	local up = far * (0.05 * step - 0.05)
	part("Plain", Vector3.one * 100, base * CFrame.new(-spread * 3, up, -far)).Color = COLORS.red
	box(base * CFrame.new(-spread, up, -far), COLORS.green)
	local big = part("Big", Vector3.one * 2048, base * CFrame.new(spread, up, -far))
	big.Color = COLORS.blue
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType, mesh.Scale, mesh.Parent = Enum.MeshType.Brick, Vector3.one * (100 / 2048), big
	box(base * CFrame.new(spread * 4, up, -far), COLORS.white)
end
part("Wall", Vector3.new(130, 160, 4), base * CFrame.new(120, 40, -250)).Color = Color3.new(0.2, 0.2, 0.2)
print("FAR BOXES", #folder:GetChildren())
