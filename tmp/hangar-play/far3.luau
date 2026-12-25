--!nocheck
-- Test only, in the Edit session after the third look: two small flaws of the yard at low graphics levels, without a new upload.
-- `digits(how)` shows the numbers over the gates in another way, because at level 1 the modeled digits are too far away to be drawn:
-- "big" puts each digit's mesh on an unseen part of 2,048 studs, "text" writes the number on a flat part, "off" takes both away.
-- `ground(material)` gives the far backdrop another material, because its ground mirrors the sun.
local Trial = script.Parent
local Plan = require(Trial.giant_plan)
local ids, list = require(Trial.ids), require(Trial.bay_pieces)
local V = Vector3.new
local PLATE = Color3.fromHex("#4a4f55")

local far = {}

local function flat(part)
	part.Anchored, part.CastShadow = true, false
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.Material = Enum.Material.SmoothPlastic
end

function far.digits(how)
	local old = workspace:FindFirstChild("FarDigits")
	if old then
		old:Destroy()
	end
	local yard, folder = workspace.SoloYard, Instance.new("Folder")
	folder.Name = "FarDigits"
	for slot = 1, Plan.BAYS do
		local two = string.format("%02d", slot)
		-- A little in front of the modeled digits, looking at the middle of the yard.
		local sign = Plan.axes(yard, slot) * CFrame.new(0, 412, 3141.5) * CFrame.Angles(0, math.pi, 0)
		if how == "text" then
			local part = Instance.new("Part")
			flat(part)
			part.Size, part.CFrame, part.Transparency = V(150, 60, 0.2), sign, 1
			local gui = Instance.new("SurfaceGui")
			-- The sign looks at the yard with its back, as +z.
			gui.Face, gui.SizingMode = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.PixelsPerStud
			gui.PixelsPerStud, gui.LightInfluence, gui.MaxDistance = 100 / 80, 0, 0
			local label = Instance.new("TextLabel")
			label.Size, label.BackgroundTransparency = UDim2.fromScale(1, 1), 1
			label.FontFace, label.TextSize = Font.fromEnum(Enum.Font.GothamBlack), 90
			label.TextColor3, label.Text = Color3.fromHex("#DFE7EA"), two
			label.Parent, gui.Parent, part.Parent = gui, part, folder
		elseif how == "big" then
			for index = 1, 2 do
				local name = "Mark" .. string.sub(two, index, index)
				local part = Instance.new("Part")
				flat(part)
				part.Size, part.Color = V(2048, 2048, 2048), PLATE
				part.CFrame = sign * CFrame.new(if index == 1 then -33 else 33, 0, 0)
				local mesh = Instance.new("SpecialMesh")
				mesh.MeshType, mesh.MeshId = Enum.MeshType.FileMesh, `rbxassetid://{ids[name]}`
				mesh.TextureId = `rbxassetid://{ids["BayMarks.Color"]}`
				mesh.Scale = Vector3.one * 0.82
				mesh.Offset = V(table.unpack(list.pieces[name].middle)) * 0.82
				mesh.Parent, part.Parent = part, folder
			end
		end
	end
	folder.Parent = workspace
	return `{how}: {#folder:GetChildren()} parts`
end

function far.ground(material)
	local count = 0
	for _, part in workspace.SoloYard.HangarRing.YardLook:GetChildren() do
		if string.match(part.Name, "^YardFar") then
			part.Material = Enum.Material[material]
			count += 1
		end
	end
	return `{material} on {count} parts`
end

return far
