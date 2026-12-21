--!nocheck
-- Moves the docks that share a bay with a practice entrance to the far side of that bay, so the entrance can be seen
-- from the walkway (entrances.luau has the rule), and closes the old test track behind Dock01, which could only be
-- reached through that dock. The practice arenas do the same job.
--
-- Run it once in Studio: `require(place)(workspace.SoloYard)`, or with "Bay03" as well to try a single bay first. It also
-- hangs a sign over the walkway in front of every practice door, closes the gaps that show the sky, and lifts the lamps of
-- every dock out of the pilot's view. Nothing is deleted: what goes is in
-- ServerStorage.HangarLeftovers. Export docs/maps/hangar-layout.json again afterwards.

local ServerStorage = game:GetService("ServerStorage")

-- Along the bay, in studs. The doorway is on the right, from 138 to 338.
local DOCK = -210
-- The pilot rig and the builder go to the other side of their dock, or a mech that heads for its airlock walks into
-- them.
local STATION = -196
-- The sign with the bay number stands left of the dock, where the rig goes now.
local SIGN = -24

local STATION_PARTS = { "PilotRig", "BuilderControls", "Rig", "PilotSpawn", "Guide", "Standing zone", "Pad edge" }
local SIGN_PARTS = { "Signpost", "SignLamp", "Bay no", "Wayfinding" }
-- Pieces of the bay that mark its dock.
local WITH_DOCK = { "CellID", "Locator" }

local function shift(item, move)
	if item:IsA("Model") then
		item:PivotTo(item:GetPivot() + move)
	elseif item:IsA("BasePart") then
		item.CFrame += move
	else
		for _, child in item:GetChildren() do
			shift(child, move)
		end
	end
end

local function shiftNamed(parent, names, move)
	for _, child in parent:GetChildren() do
		if table.find(names, child.Name) then
			shift(child, move)
		end
	end
end

-- What makes the opening to the test track, and what goes in its place: the wall that every bay without a door has.
local GATE_PARTS = { "PracticePier", "PracticeSpan", "PracticeSpan backing", "Link", "PracticeLight" }
local WALL_PARTS = { "Containment", "Dado", "Stripe", "CellID" }
-- One bay to the next around the ring, in radians.
local TURN = math.pi / 16

-- The sign over the walkway in front of a practice door. Its bottom is at 140, so a 120-stud mech walks under it, and
-- the beams that carry it start at 198. In studs: along the bay, up, and away from the middle.
local SIGN_AT = Vector3.new(238, 154, 3464)
local SIGN_SIZE = Vector3.new(150, 28, 2)
local ROD_TOP = 199

local function park(item, name, leftovers)
	item.Name = name
	item.Parent = leftovers
end

local function closeTestTrack(yard, leftovers)
	local bay, from = yard.HangarRing.Concourse.Bay01, yard.HangarRing.Concourse.Bay02
	if not bay:FindFirstChild("Containment") then
		local gate = Instance.new("Folder")
		gate.Name = "Test track gate"
		gate.Parent = leftovers
		for _, child in bay:GetChildren() do
			if table.find(GATE_PARTS, child.Name) then
				child.Parent = gate
			end
		end
		local middle = yard:GetPivot().Position
		local back = CFrame.new(middle) * CFrame.Angles(0, -TURN, 0) * CFrame.new(-middle)
		for _, name in WALL_PARTS do
			local copy = from[name]:Clone()
			copy.CFrame = back * copy.CFrame
			if name == "CellID" then
				copy:FindFirstChildWhichIsA("TextLabel", true).Text = "01"
			end
			copy.Parent = bay
		end
	end
	local track = yard:FindFirstChild("Practice")
	if track then
		park(track, "Test track", leftovers)
	end
end

local function rod(at, sign)
	local part = Instance.new("Part")
	part.Name = "Hanger"
	part.Anchored, part.CanCollide, part.CanQuery = true, false, false
	part.Material, part.Color = Enum.Material.Metal, sign.Color
	local bottom = SIGN_AT.Y + SIGN_SIZE.Y / 2
	part.Size = Vector3.new(4, ROD_TOP - bottom, 4)
	part.CFrame = at
	part.Parent = sign
end

-- One plate across the walkway with a face on both sides, made from the plate that already hangs at the door.
local function hangSign(arena, slot, middle)
	if arena:FindFirstChild("Walkway sign") then
		return
	end
	local plate
	for _, part in arena:GetDescendants() do
		local label = part.Name == "Stencilled plate" and part:FindFirstChildWhichIsA("TextLabel", true)
		if label and string.find(label.Text, "^PRACTICE") then
			plate = part
		end
	end
	local frame = CFrame.new(middle) * CFrame.Angles(0, TURN * (slot - 1), 0)
	local sign = plate:Clone()
	sign.Name = "Walkway sign"
	sign.CanCollide = false
	sign.Size = SIGN_SIZE
	-- The front looks along the walkway toward the lower bay numbers.
	sign.CFrame = frame * CFrame.new(SIGN_AT) * CFrame.Angles(0, math.pi / 2, 0)
	local number = string.sub(arena.Name, -2)
	local front = sign:FindFirstChildWhichIsA("SurfaceGui")
	front.CanvasSize = Vector2.new(1024, math.round(1024 * SIGN_SIZE.Y / SIGN_SIZE.X))
	local back = front:Clone()
	front.Face, back.Face = Enum.NormalId.Front, Enum.NormalId.Back
	back.Parent = sign
	-- The door is away from the middle: on the right for someone who sees the front, on the left for the other way.
	front:FindFirstChildWhichIsA("TextLabel").Text = `PRACTICE {number}  >`
	back:FindFirstChildWhichIsA("TextLabel").Text = `<  PRACTICE {number}`
	local height = (SIGN_AT.Y + SIGN_SIZE.Y / 2 + ROD_TOP) / 2
	for _, side in { -1, 1 } do
		rod(frame * CFrame.new(SIGN_AT.X, height, SIGN_AT.Z + side * SIGN_SIZE.X * 0.4), sign)
	end
	sign.Parent = arena
end

-- A thin plate that only blocks the view.
local function plate(name, size, cframe, like, parent)
	if parent:FindFirstChild(name) then
		return
	end
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Material, part.Color = like.Material, like.Color
	part.Size, part.CFrame = size, cframe
	part.Parent = parent
end

-- The slabs, roofs and walls have cut corners, so the sky shows through along the foot of the walls, where two bays meet
-- and at the top of the practice doors.
local function closeGaps(yard)
	local ring, middle = yard.HangarRing, CFrame.new(yard:GetPivot().Position)
	for slot = 1, 32 do
		local bay = ring.Concourse[string.format("Bay%02d", slot)]
		local frame = middle * CFrame.Angles(0, TURN * (slot - 1), 0)
		local joint = frame * CFrame.Angles(0, TURN / 2, 0)
		local slab, roof = bay["Hangar slab"], bay.Canopy:FindFirstChild("Armor roof", true)
		-- Two neighbors overlap, so they lie at two heights.
		plate("Floor backing", Vector3.new(780, 2, 450), frame * CFrame.new(0, -1.4 - slot % 2 * 0.2, 3585), slab, bay)
		plate("Joint backing", Vector3.new(60, 90, 2), joint * CFrame.new(0, 195, 3803), roof, bay)
		plate("Joint cap", Vector3.new(200, 2, 200), joint * CFrame.new(0, 240, 3700), roof, bay)
	end
	for _, arena in ring.PracticeArenas:GetChildren() do
		local slot = tonumber(string.sub(arena:GetAttribute("Bay"), -2))
		local frame = middle * CFrame.Angles(0, TURN * (slot - 1), 0)
		local wall = arena:FindFirstChild("Containment", true)
		plate("Door backing", Vector3.new(300, 50, 2), frame * CFrame.new(238, 207, 3780), wall, arena)
		plate("Door cap", Vector3.new(260, 2, 150), frame * CFrame.new(238, 184, 3835), wall, arena)
	end
end

-- The four lamps of a dock hang at the height of a pilot's camera. They go up by this many studs, and their light stays
-- where it was: it only reaches 120 studs, so from higher up it would miss the floor.
local LAMP_UP = 40
local LAMP, LENS, HANGER = Vector3.new(10, 8, 8), Vector3.new(0.6, 6.4, 6.4), Vector3.new(81.8, 1.4, 1.4)

local function raiseLamps(dock)
	if dock:GetAttribute("LampsRaised") then
		return
	end
	local up = Vector3.yAxis * LAMP_UP
	for _, part in dock.Dressing:GetDescendants() do
		if not part:IsA("MeshPart") then
			continue
		end
		if part.Size:FuzzyEq(LAMP, 0.05) then
			-- The far ends of the light beams stay down at the mech.
			local ends = {}
			for _, child in part:GetChildren() do
				if child:IsA("Attachment") and child.WorldPosition.Y < 60 then
					ends[child] = child.WorldCFrame
				end
			end
			part.CFrame += up
			for attachment, at in ends do
				attachment.WorldCFrame = at
			end
		elseif part.Size:FuzzyEq(LENS, 0.05) then
			local light, source = part:FindFirstChildWhichIsA("SpotLight"), Instance.new("Attachment")
			local at = part.CFrame
			part.CFrame += up
			source.Name = "Source"
			source.Parent = part
			source.WorldCFrame = at
			light.Parent = source
		elseif part.Size:FuzzyEq(HANGER, 0.05) then
			part.Size -= Vector3.new(LAMP_UP, 0, 0)
			part.CFrame += up / 2
		end
	end
	dock:SetAttribute("LampsRaised", true)
end

return function(yard, only)
	local ring = yard.HangarRing
	local leftovers = ServerStorage:FindFirstChild("HangarLeftovers") or Instance.new("Folder")
	leftovers.Name = "HangarLeftovers"
	leftovers.Parent = ServerStorage
	local moved = 0
	for _, arena in ring.PracticeArenas:GetChildren() do
		local bay = ring.Concourse[arena:GetAttribute("Bay")]
		local dock = ring.Docks[(string.gsub(bay.Name, "Bay", "Dock"))]
		if dock:GetAttribute("Aside") or (only and only ~= bay.Name) then
			continue
		end
		local along = dock.MechSpot.CFrame.RightVector
		shift(dock, along * DOCK)
		shiftNamed(dock, STATION_PARTS, along * STATION)
		shiftNamed(bay, SIGN_PARTS, along * SIGN)
		shiftNamed(bay, WITH_DOCK, along * DOCK)
		local reserve = bay:FindFirstChild("Reserve")
		if reserve then
			park(reserve, `{bay.Name} Reserve`, leftovers)
		end
		dock:SetAttribute("Aside", true)
		hangSign(arena, tonumber(string.sub(bay.Name, -2)), yard:GetPivot().Position)
		moved += 1
	end
	if not only then
		closeTestTrack(yard, leftovers)
		closeGaps(yard)
		for _, dock in ring.Docks:GetChildren() do
			raiseLamps(dock)
		end
	end
	return `{moved} docks moved`
end
