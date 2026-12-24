--!strict
-- Local copies of real mechs for a film on this player's device. A copy stands in `workspace.Mechs`, so the game's own
-- animations walk its legs and roll its wheels as the film moves it. The real mechs and the server never notice.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Parts = require(Shared:WaitForChild("Parts"))
local MechLooks = require(script.Parent:WaitForChild("MechLooks"))

local FilmMechs = {}

export type Actor = {
	model: Model,
	-- From the soles of its feet to its highest point, in studs.
	height: number,
	-- From the middle of its feet to its root.
	above: CFrame,
	-- Call on every frame, also while it stands. `frame` is where the middle of its feet stands and which way it faces. `sway` moves
	-- the whole body over its feet, which stay where they are: the knees bend and stretch with it.
	place: (frame: CFrame, sway: CFrame?) -> (),
	destroy: () -> (),
}

-- Marks a copy, so it is never copied again.
local COPY = "FilmCopy"
-- A move faster than this puts the copy somewhere else instead of walking it there, in studs per second.
local PLACED = 500
-- What other modules added to a mech on this device. They add their own to a copy again.
local EFFECTS: { [string]: boolean } = {
	FullSkin = true,
	Showpiece = true,
	OldShowpiece = true,
	PartAura = true,
	LightningDragon = true,
	RestingDragon = true,
	Wake = true,
	ThrusterFlame = true,
	RailArc = true,
	HoverDust = true,
	Fireflies = true,
	BlueprintBand = true,
	BlueprintBottom = true,
	BlueprintTop = true,
	BlueprintGlow = true,
}
-- Screens, tags and outlines that belong to the real mech.
local SIGNS = { "BillboardGui", "SurfaceGui", "Highlight", "ProximityPrompt", "SelectionBox", "Sound", "Constraint" }
-- A copy isn't armed, piloted or in a match, so no outline, bubble or sound of a fight comes with it.
local OFF = { "Armed", "Piloted", "InMatch", "Cloaked", "Crouching", "Skating", "Repairing", "Thrusting" }
local GONE = { "Squad", "Shield", "JammedUntil", "RisesTo", "BoostLeft", "TipWait" }

local function mechsFolder(): Instance?
	return workspace:FindFirstChild("Mechs")
end

-- Whether all of a mech is here: what walking reads, and something to move on.
local function isComplete(mech: Model): boolean
	if
		mech:GetAttribute(COPY) == true
		or not mech.PrimaryPart
		or typeof(mech:GetAttribute("Height")) ~= "number"
		or typeof(mech:GetAttribute("HoverGap")) ~= "number"
		or typeof(mech:GetAttribute("FeetLow")) ~= "Vector3"
		or typeof(mech:GetAttribute("FeetHigh")) ~= "Vector3"
	then
		return false
	end
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and part.kind == "Movement" then
			return true
		end
	end
	return false
end

function FilmMechs.own(): Model?
	local folder = mechsFolder()
	local mech = folder and folder:FindFirstChild(tostring(Players.LocalPlayer.UserId))
	return if mech and mech:IsA("Model") and isComplete(mech) then mech else nil
end

-- Up to `count` other mechs, the ones nearest to the player's own first. Call it before the film moves the camera.
function FilmMechs.others(count: number): { Model }
	local folder = mechsFolder()
	local own = FilmMechs.own()
	local camera = workspace.CurrentCamera
	local from = if own then own:GetPivot().Position elseif camera then camera.CFrame.Position else Vector3.zero
	local found: { Model } = {}
	for _, mech in if folder then folder:GetChildren() else {} do
		if mech:IsA("Model") and mech ~= own and mech:GetAttribute("Cloaked") ~= true and isComplete(mech) then
			table.insert(found, mech)
		end
	end
	table.sort(found, function(a: Model, b: Model): boolean
		return (a:GetPivot().Position - from).Magnitude < (b:GetPivot().Position - from).Magnitude
	end)
	while #found > math.max(count, 0) do
		table.remove(found)
	end
	return found
end

local function copyOf(mech: Model): Model
	local off: { Instance } = {}
	local all = mech:GetDescendants()
	table.insert(all, mech)
	for _, item in all do
		if not item.Archivable then
			item.Archivable = true
			table.insert(off, item)
		end
	end
	local copy = mech:Clone()
	for _, item in off do
		item.Archivable = false
	end
	return copy
end

-- A part with a full model or a finer mesh over it has its own meshes turned invisible. They show again as they were made.
local function showSkin(block: Instance)
	local skin = block:FindFirstChild("Skin")
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	if not skin or not models then
		return
	end
	local id = skin:GetAttribute("Model")
	local template = models:FindFirstChild(if typeof(id) == "string" then id else block.Name)
	for _, item in if template then skin:GetDescendants() else {} do
		local like = if template then template:FindFirstChild(item.Name, true) else nil
		if item:IsA("BasePart") and like and like:IsA("BasePart") then
			item.Transparency = like.Transparency
		end
	end
end

-- Takes off what other modules and the server's signs added.
local function strip(copy: Model)
	local looks = MechLooks.piecesOf(copy)
	for _, block in copy:GetChildren() do
		local covered = block:FindFirstChild("FullSkin") ~= nil
		for _, item in block:GetDescendants() do
			covered = covered or item.Name == "Cover" and item:IsA("Weld")
		end
		if covered then
			showSkin(block)
		end
		-- The plants and drawings of a look. They would be there twice.
		for _, item in if looks then block:GetChildren() else {} do
			if item:IsA("BasePart") and looks and looks:FindFirstChild(item.Name) then
				item:Destroy()
			end
		end
	end
	local gone: { Instance } = {}
	for _, item in copy:GetDescendants() do
		local isSign = false
		for _, class in SIGNS do
			isSign = isSign or item:IsA(class)
		end
		if item.Name == "Cover" and item:IsA("Weld") and item.Parent then
			table.insert(gone, item.Parent)
		elseif isSign or EFFECTS[item.Name] then
			table.insert(gone, item)
		end
	end
	for _, item in gone do
		item:Destroy()
	end
end

-- A copy of `mech` standing at `start`, or nothing if the mech isn't all here.
function FilmMechs.stage(mech: Model, start: CFrame): Actor?
	local folder = mechsFolder()
	if not folder or not isComplete(mech) then
		return nil
	end
	local copy = copyOf(mech)
	local root = copy.PrimaryPart
	local tall, gap = copy:GetAttribute("Height"), copy:GetAttribute("HoverGap")
	local low, high = copy:GetAttribute("FeetLow"), copy:GetAttribute("FeetHigh")
	if
		not root
		or typeof(tall) ~= "number"
		or typeof(gap) ~= "number"
		or typeof(low) ~= "Vector3"
		or typeof(high) ~= "Vector3"
	then
		copy:Destroy()
		return nil
	end
	strip(copy)
	copy.Name = "FilmMech"
	copy:SetAttribute(COPY, true)
	for _, name in OFF do
		copy:SetAttribute(name, false)
	end
	for _, name in GONE do
		copy:SetAttribute(name, nil)
	end
	for _, item in copy:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored = false
			item.CanCollide, item.CanTouch, item.CanQuery = false, false, false
			item.Massless = item ~= root
			item.LocalTransparencyModifier = 0
			item:SetAttribute("Charging", nil)
		elseif item:IsA("Decal") then
			item.LocalTransparencyModifier = 0
		end
	end

	local box, size = mech:GetBoundingBox()
	local stands = tall + gap
	local height = box.Position.Y + size.Y / 2 - (mech:GetPivot().Position.Y - stands)
	-- The root is the middle of the mech's grid, which isn't always over the middle of its feet.
	local above = CFrame.new(-(low.X + high.X) / 2, stands, -(low.Z + high.Z) / 2)

	-- The root isn't anchored, because feet only find uneven ground and stomp under a root that isn't. So a force holds it up.
	local middle = Instance.new("Attachment")
	middle.Parent = root
	local lift = Instance.new("VectorForce")
	lift.Attachment0 = middle
	lift.RelativeTo = Enum.ActuatorRelativeTo.World
	lift.ApplyAtCenterOfMass = true
	lift.Parent = root

	local last = start * above
	copy:PivotTo(last * root.CFrame:ToObjectSpace(copy:GetPivot()))
	root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
	copy.Parent = folder
	lift.Force = Vector3.yAxis * root.AssemblyMass * workspace.Gravity
	local at = os.clock()

	local function place(frame: CFrame, sway: CFrame?)
		local now, clock = frame * above, os.clock()
		local passed = clock - at
		if passed <= 0 then
			return
		end
		-- The animations read how fast it goes and turns from its physics, as they do for a real mech.
		local velocity = (now.Position - last.Position) / passed
		local look = last:VectorToObjectSpace(now.LookVector)
		local turn = math.atan2(-look.X, -look.Z) / passed
		if velocity.Magnitude > PLACED then
			velocity, turn = Vector3.zero, 0
		end
		-- It walks by where it stands, not by how its body sways.
		root.CFrame = if sway then frame * sway * above else now
		root.AssemblyLinearVelocity = velocity
		root.AssemblyAngularVelocity = Vector3.yAxis * turn
		last, at = now, clock
	end

	local function destroy()
		copy:Destroy()
	end

	return { model = copy, height = height, above = above, place = place, destroy = destroy }
end

return FilmMechs
