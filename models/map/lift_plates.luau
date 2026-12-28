--!strict
-- Dresses the floor and the lid of every lift in the arena with the picture of lift_plate.py, and writes the lift's number into the
-- ring on it. A bare plate was the brightest thing on the map. Run it in Studio once the lifts have their size:
-- require(lift_plates)(workspace.SoloYard, <the ID of LiftPlate>, { <LiftSand1>, <LiftSand2> }). Each place where a lift can come
-- up gets a lid with the same picture. The two pictures of sand are optional, and so is their color, which other maps have: without
-- them all lifts look alike from above. The frames around them showed bare ground, and players took them for building plots, or for pits on weak phones.
local CollectionService = game:GetService("CollectionService")

-- The steel that shows at the sides, where the picture doesn't reach.
local STEEL = Color3.fromRGB(50, 55, 61)
-- How wide the number's square is, as a share of the plate, and from how far away it can be read, in studs.
local SHARE, FAR = 0.39, 1500
-- Where the number stands, in studs from the middle of the lift: to the pilot's right, and toward the pilot. A mech looks along
-- the platform's -Z and hides the middle. The camera that starts behind it sees only about 30 studs of floor behind the middle,
-- so the number stands beside the mech, not farther back.
local RIGHT, BACK = 110, -18
-- The line under a number that could be read upside down: how long and how thick, and how far under the middle of the number.
local LINE, THICK, UNDER = 70, 9, 40
local TURNS_OVER: { [number]: boolean? } = { [6] = true, [9] = true }
-- A lid is as wide as a lift, and its top is this far over the ground: under the lift that comes up there, and under the edge of
-- its frame. Sand and sun made it paler than a lift that is in use.
-- Metal mirrored the sun: it burned a white spot into the plate beside the mech in the first second of a match (2026-12-26).
-- Concrete is rough and no metal. The picture is also a little darker on the plate, so that its lit lines stay short of white.
local PLATE_MATERIAL, DIM = Enum.Material.Concrete, Color3.fromRGB(218, 220, 224)
local LID, OVER, BLOWN = Vector3.new(362, 4, 362), 0.8, Color3.fromRGB(236, 210, 176)
-- Its marks are worn: this share of them is gone, and the steel shows through. From the air ten lids with clean lines and arrows
-- were a stronger pattern than the places (2026-12-26).
local WORN = 0.45
-- The sand on a lid is on a clear sheet of its own, so that it can lie there in four directions while the plate keeps its own. It is
-- this thick and this far over the lid. It belongs to the lid, so src/server/Lifts.luau takes both out of the way of a lift.
local SHEET, HOVER = 0.05, 0.06
-- The pictures of the sand are drawn in a gray of 85% of white, PALE in lift_plate.py, and take the color of what lies around the
-- lifts of each map: sand, snow or ash. The first arena's is darker than the sand around its lifts (lift_frame in wrecks.py),
-- because a picture on the plate shows paler than the same color on the ground: from the air the drifts in the corners were the
-- brightest spots of the arena.
local SAND, PALE = Color3.fromRGB(120, 88, 56), 0.85

local function tinted(color: Color3): Color3
	return Color3.new(math.min(color.R / PALE, 1), math.min(color.G / PALE, 1), math.min(color.B / PALE, 1))
end

-- The game takes loose scrap out of the way where a lift comes up, and puts it back later (src/server/Lifts.luau). A lid is part of
-- that scrap: nothing collides with it, and it lies in Arena.Dressing.
local function closed(yard: Instance, picture: number, sand: { number }?, dust: Color3?)
	local arena = yard:FindFirstChild("Arena")
	assert(arena, "The yard has no Arena")
	local dressing = arena:FindFirstChild("Dressing")
	if not dressing then
		dressing = Instance.new("Folder")
		assert(dressing).Name = "Dressing"
		assert(dressing).Parent = arena
	end
	local old = assert(dressing):FindFirstChild("LiftLids")
	if old then
		old:Destroy()
	end
	local lids = Instance.new("Model")
	lids.Name = "LiftLids"
	lids.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	-- In the order of their places, so that every build gives each lid the same sand.
	local pads: { BasePart } = {}
	for _, pad in CollectionService:GetTagged("LiftPad") do
		if pad:IsA("BasePart") and pad:IsDescendantOf(arena) then
			table.insert(pads, pad)
		end
	end
	table.sort(pads, function(a: BasePart, b: BasePart): boolean
		local p, q = a.CFrame.Position, b.CFrame.Position
		return if p.X ~= q.X then p.X < q.X else p.Z < q.Z
	end)
	for count, pad in pads do
		local lid = Instance.new("Part")
		lid.Name = "LiftLid"
		lid.Anchored = true
		lid.CanCollide, lid.CanQuery, lid.CanTouch, lid.CastShadow = false, false, false, false
		lid.Size = LID
		lid.CFrame = pad.CFrame * CFrame.new(0, OVER - LID.Y / 2, 0)
		lid.Material = PLATE_MATERIAL
		lid.Color = STEEL
		local top = Instance.new("Decal")
		top.Name = "LiftPlate"
		top.Texture = `rbxassetid://{picture}`
		top.Color3 = if dust then Color3.new(1, 1, 1):Lerp(tinted(dust), 0.35) else BLOWN
		top.Transparency = WORN
		top.Face = Enum.NormalId.Top
		top.Parent = lid
		lid.Parent = lids
		if sand then
			local sheet = Instance.new("Part")
			sheet.Name = "LiftSand"
			sheet.Anchored = true
			sheet.CanCollide, sheet.CanQuery, sheet.CanTouch, sheet.CastShadow = false, false, false, false
			sheet.Size = Vector3.new(LID.X, SHEET, LID.Z)
			-- Two pictures in four directions: neighbors never look the same, and it takes eight lids until one comes back.
			local turned = CFrame.Angles(0, math.rad(90 * ((count * 3 + count // 4) % 4)), 0)
			sheet.CFrame = pad.CFrame * CFrame.new(0, OVER + HOVER + SHEET / 2, 0) * turned
			sheet.Material, sheet.Transparency = Enum.Material.Sand, 1
			local blown = Instance.new("Decal")
			blown.Name = "Sand"
			blown.Texture = `rbxassetid://{sand[count % #sand + 1]}`
			blown.Color3 = tinted(dust or SAND)
			blown.Face = Enum.NormalId.Top
			blown.Parent = sheet
			sheet.Parent = lid
		end
	end
	lids.Parent = dressing
end

return function(yard: Instance, picture: number, sand: { number }?, dust: Color3?): number
	local points = yard:FindFirstChild("SpawnPoints")
	assert(points, "The yard has no SpawnPoints")
	local lifts = points:GetChildren()
	table.sort(lifts, function(a, b)
		return a.Name < b.Name
	end)
	for index, lift in lifts do
		for _, name in { "Platform", "Hatch" } do
			local plate = lift:FindFirstChild(name)
			assert(plate and plate:IsA("BasePart"), `{lift.Name} has no {name}`)
			assert(plate.CFrame.UpVector.Y > 0.999, `{lift.Name}.{name} doesn't lie flat`)
			for _, old in plate:GetChildren() do
				if old:IsA("Decal") or old:IsA("SurfaceGui") then
					old:Destroy()
				end
			end
			plate.Material = PLATE_MATERIAL
			plate.Color = STEEL
			local top = Instance.new("Decal")
			top.Name = "LiftPlate"
			top.Texture = `rbxassetid://{picture}`
			top.Color3 = DIM
			top.Face = Enum.NormalId.Top
			top.Parent = plate
			if sand then
				-- Only the first picture: it leaves the places free where a number can stand.
				local blown = Instance.new("Decal")
				blown.Name = "LiftSand"
				blown.Texture = `rbxassetid://{sand[1]}`
				blown.Color3 = tinted(dust or SAND)
				-- From none to a lot: eleven critics saw the same patch of sand on every lift.
				blown.Transparency = ({ 0.55, 1, 0, 0.75 })[index % 4 + 1]
				blown.Face = Enum.NormalId.Top
				blown.ZIndex = 2
				blown.Parent = plate
			end

			local sign = Instance.new("SurfaceGui")
			sign.Name = "LiftNumber"
			sign.Face = Enum.NormalId.Top
			sign.CanvasSize = Vector2.new(400, 400)
			sign.MaxDistance = FAR
			-- It takes the light of the arena, like the paint around it.
			sign.LightInfluence = 1
			local number = Instance.new("TextLabel")
			number.AnchorPoint = Vector2.new(0.5, 0.5)
			-- On the top of a part the canvas's right is the part's -Z, and its bottom is the part's +X. A quarter turn stands the
			-- number upright for a pilot who looks along -Z, however the lift is turned.
			local wide, deep = plate.Size.X, plate.Size.Z
			number.Position = UDim2.fromScale(0.5 - BACK / deep, 0.5 + RIGHT / wide)
			number.Rotation = 90
			number.Size = UDim2.fromScale(SHARE, SHARE)
			number.BackgroundTransparency = 1
			number.Font = Enum.Font.Oswald
			number.Text = string.format("%02d", index)
			number.TextColor3 = Color3.fromRGB(168, 122, 34)
			number.TextScaled = true
			number.TextTransparency = 0.15
			number.Parent = sign
			if TURNS_OVER[index] then
				-- Under the number for that pilot is to the canvas's left.
				local line = Instance.new("Frame")
				line.Name = "Line"
				line.AnchorPoint = Vector2.new(0.5, 0.5)
				line.Position = UDim2.fromScale(0.5 - (BACK + UNDER) / deep, 0.5 + RIGHT / wide)
				line.Size = UDim2.fromScale(THICK / deep, LINE / wide)
				line.BorderSizePixel = 0
				line.BackgroundColor3 = number.TextColor3
				line.BackgroundTransparency = number.TextTransparency
				line.Parent = sign
			end
			sign.Parent = plate
		end
	end
	closed(yard, picture, sand, dust)
	return #lifts
end
