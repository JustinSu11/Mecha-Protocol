-- For a local copy only, in Edit. Which kinds of a see-through ball Roblox still draws far away at a low graphics level.
-- Run it with `workspace:SetAttribute("FarAt", 300)` set to the distance in studs. Ten kinds, 110 studs wide like the
-- bubble of a mech, stand around the camera at exactly that distance, each with its name above it.
local AssetService = game:GetService("AssetService")
local AT = CFrame.new(0, 6000, 24000)
local COLOR = Color3.fromRGB(50, 120, 255)
local distance = workspace:GetAttribute("FarAt") or 300

local old = workspace:FindFirstChild("FarStage")
if old then
	old:Destroy()
end
local folder = Instance.new("Folder")
folder.Name = "FarStage"
folder.Archivable = false
folder.Parent = workspace

local options = { RenderFidelity = Enum.RenderFidelity.Precise, CollisionFidelity = Enum.CollisionFidelity.Box }
local function mesh(uri: string): BasePart
	return AssetService:CreateMeshPartAsync(Content.fromUri(uri), options)
end
local BALL, TILE = "rbxassetid://86791219605287", "rbxassetid://129212034074620"
local force, neon, plastic = Enum.Material.ForceField, Enum.Material.Neon, Enum.Material.SmoothPlastic

local function special(): BasePart
	local part = Instance.new("Part")
	local own = Instance.new("SpecialMesh")
	own.MeshType, own.MeshId = Enum.MeshType.FileMesh, BALL
	own.Scale = Vector3.one * 55
	own.Parent = part
	return part
end
local function round(): BasePart
	local part = Instance.new("Part")
	part.Shape = Enum.PartType.Ball
	return part
end

type Kind = { name: string, make: () -> BasePart, material: Enum.Material, clear: number, tile: boolean? }
local kinds: { Kind } = {
	{
		name = "1 mesh ForceField 0.5",
		make = function()
			return mesh(BALL)
		end,
		material = force,
		clear = 0.5,
	},
	{
		name = "2 mesh ForceField 0",
		make = function()
			return mesh(BALL)
		end,
		material = force,
		clear = 0,
	},
	{
		name = "3 mesh Neon 0.7",
		make = function()
			return mesh(BALL)
		end,
		material = neon,
		clear = 0.7,
	},
	{
		name = "4 mesh Plastic 0",
		make = function()
			return mesh(BALL)
		end,
		material = plastic,
		clear = 0,
	},
	{
		name = "5 mesh Plastic 0.5",
		make = function()
			return mesh(BALL)
		end,
		material = plastic,
		clear = 0.5,
	},
	{ name = "6 Part ForceField 0.5", make = round, material = force, clear = 0.5 },
	{ name = "7 SpecialMesh ForceField", make = special, material = force, clear = 0.5 },
	{ name = "8 SpecialMesh Neon 0.7", make = special, material = neon, clear = 0.7 },
	{
		name = "9 big tile Neon 0.3",
		make = function()
			return mesh(TILE)
		end,
		material = neon,
		clear = 0.3,
		tile = true,
	},
	{
		name = "10 small tiles Neon 0.3",
		make = function()
			return mesh(TILE)
		end,
		material = neon,
		clear = 0.3,
		tile = true,
	},
}
for i, kind in kinds do
	local column, row = (i - 1) % 5, (i - 1) // 5
	local way = AT * CFrame.Angles(0, math.rad(40 - column * 20), 0) * CFrame.Angles(math.rad(11 - row * 22), 0, 0)
	local place = way * CFrame.new(0, 0, -distance)
	local count = if i == 10 then 19 else 1
	local first = kind.make()
	for k = 1, count do
		local part = if k == 1 then first else first:Clone()
		part.Anchored, part.CanCollide, part.CastShadow = true, false, false
		part.Material, part.Color, part.Transparency = kind.material, COLOR, kind.clear
		if i == 10 then
			part.Size *= 4.7
			part.CFrame = place * CFrame.new(((k - 1) % 5 - 2) * 9, ((k - 1) // 5 - 2) * 9, 0)
		elseif kind.tile then
			part.Size *= 50
			part.CFrame = place
		else
			part.Size = Vector3.one * 110
			part.CFrame = place
		end
		part.Parent = folder
	end
	local sign = Instance.new("BillboardGui")
	sign.Size, sign.StudsOffsetWorldSpace = UDim2.fromOffset(260, 26), Vector3.new(0, 66, 0)
	sign.AlwaysOnTop, sign.MaxDistance = true, math.huge
	sign.Adornee = first
	local text = Instance.new("TextLabel")
	text.Size, text.BackgroundTransparency, text.Text = UDim2.fromScale(1, 1), 1, kind.name
	text.TextScaled, text.TextColor3, text.TextStrokeTransparency = true, Color3.new(1, 1, 1), 0
	text.Parent = sign
	sign.Parent = first
end
local camera = workspace.CurrentCamera
camera.CameraType = Enum.CameraType.Scriptable
camera.FieldOfView = 60
camera.CFrame = AT
print(`FAR ready: ten kinds at {distance} studs`)
