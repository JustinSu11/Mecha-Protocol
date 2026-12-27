--!strict
-- Display copies of the crates, from the models in ReplicatedStorage.CrateCases. They are built by the scripts in models/parts
-- and put into the place by models/kit/studio.luau. Coordinates are in studs, with the front toward +Z and Y=0 at the deck.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cases = {}

-- Models are made with their front toward -Z.
local TURNED = CFrame.Angles(0, math.pi, 0)

-- How each lid turns up around the hinge at its back: how high and how far back the hinge is, and by how many degrees it
-- turns. It is the same as OPEN in the crate's script.
local hinges: { [string]: { high: number, back: number, turn: number } } = {
	Rustbox = { high = 6.15, back = 3.95, turn = 72 },
	Lockbox = { high = 6.1, back = 3.95, turn = 72 },
	Warden = { high = 5.8, back = 4.05, turn = 66 },
	Doomsday = { high = 6.75, back = 3.95, turn = 70 },
	Contraband = { high = 5.3, back = 3.6, turn = 66 },
	Kingpin = { high = 6.3, back = 4.05, turn = 68 },
}

local function addPart(group: Model, part: BasePart, pose: CFrame, isLight: boolean)
	-- The opening scene gives every part of this name the color of the grade inside.
	part.Name = if isLight then "Cracks" else "Armor"
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	part.CFrame = pose
	part.Parent = group
end

-- A plain box, for a place that doesn't have the crate's model.
local function addPlain(group: Model, low: number, high: number, color: Color3, isLight: boolean)
	local part = Instance.new("Part")
	part.Size = Vector3.new(12, high - low, 8)
	part.Color = color
	part.Material = if isLight then Enum.Material.Neon else Enum.Material.Metal
	addPart(group, part, CFrame.new(0, (low + high) / 2, 0), isLight)
end

-- Where the lid is when it is open by `t`, from 0 to 1, relative to where it is when closed.
function Cases.motion(id: string, t: number): CFrame
	local hinge = hinges[id]
	local pivot = CFrame.new(0, hinge.high, -hinge.back)
	return pivot * CFrame.Angles(math.rad(-hinge.turn) * t, 0, 0) * pivot:Inverse()
end

-- Where a lid is that flies off, relative to where it is when closed: so high, so far to the left, so far back, and
-- turned this far over.
function Cases.blown(id: string, high: number, left: number, back: number, turned: number): CFrame
	local middle = CFrame.new(0, hinges[id].high + 1.5, 0)
	return CFrame.new(-left, high, -back) * middle * CFrame.Angles(-turned * 0.6, 0, turned) * middle:Inverse()
end

-- How high above the bottom of a crate its lid closes.
function Cases.seam(id: string): number
	return hinges[id].high
end

-- Returns a crate and the lid inside it. Both have their pivot at the middle of the crate's bottom.
function Cases.create(id: string): (Model, Model)
	local model = Instance.new("Model")
	model.Name = id
	local body, lid = Instance.new("Model"), Instance.new("Model")
	body.Name, lid.Name = "Body", "Lid"
	body.Parent, lid.Parent = model, model
	local models = ReplicatedStorage:FindFirstChild("CrateCases")
	local template = models and models:FindFirstChild(id)
	for _, group in { body, lid } do
		local source = template and template:FindFirstChild(group.Name)
		for _, part in if source then source:GetDescendants() else {} do
			if part:IsA("MeshPart") then
				local copy = part:Clone()
				copy:ClearAllChildren()
				addPart(group, copy, TURNED * part.CFrame, part.Name == "Body_Glow")
			end
		end
	end
	if #body:GetChildren() == 0 then
		local high = hinges[id].high
		addPlain(body, 0, high, Color3.fromRGB(70, 78, 88), false)
		addPlain(lid, high, high + 0.3, Color3.new(1, 1, 1), true)
		addPlain(lid, high + 0.3, high + 3, Color3.fromRGB(98, 108, 120), false)
	end
	model.WorldPivot = CFrame.identity
	lid.WorldPivot = CFrame.identity
	return model, lid
end

return Cases
