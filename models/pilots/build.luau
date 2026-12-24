-- Gives the eight pilots in ServerStorage.PilotLooks their new outfits. Run it in Studio, in Edit, with the IDs of the uploaded meshes in
-- IDS. Every piece is a MeshPart in the look's folder Workwear, held by a Weld on one part of the body, so no joint changes.
local AssetService = game:GetService("AssetService")
local ServerStorage = game:GetService("ServerStorage")
local LOOKS = {} --LOOKS
local IDS = {} --IDS

-- What gets which color. The head has the skin color.
local BODY = {
	suit = { "UpperTorso", "LowerTorso", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm" },
	legs = { "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg" },
	hands = { "LeftHand", "RightHand" },
	feet = { "LeftFoot", "RightFoot" },
	skin = { "Head" },
}

local meshes: { [string]: MeshPart } = {}
local function meshOf(key: string): MeshPart
	if not meshes[key] then
		local id = assert(IDS[key], `no ID for {key}`)
		local options = { CollisionFidelity = Enum.CollisionFidelity.Box }
		meshes[key] = AssetService:CreateMeshPartAsync(Content.fromAssetId(id), options)
	end
	return meshes[key]:Clone()
end

local function dress(look: Model, plan)
	for color, names in BODY do
		for _, name in names do
			(look:FindFirstChild(name) :: BasePart).Color = Color3.fromHex(plan[color])
		end
	end
	local colors = look:FindFirstChildOfClass("BodyColors")
	if colors then
		colors.HeadColor3 = Color3.fromHex(plan.skin)
		colors.TorsoColor3 = Color3.fromHex(plan.suit)
		colors.LeftArmColor3, colors.RightArmColor3 = colors.TorsoColor3, colors.TorsoColor3
		colors.LeftLegColor3, colors.RightLegColor3 = Color3.fromHex(plan.legs), Color3.fromHex(plan.legs)
	end
	local folder = Instance.new("Folder")
	folder.Name = "Workwear"
	for _, piece in plan.pieces do
		local body = look:FindFirstChild(piece.on) :: BasePart
		local part = meshOf(piece.mesh)
		part.Name = piece.name
		part.Color = Color3.fromHex(piece.color)
		part.Material = Enum.Material.SmoothPlastic
		part.Massless, part.Anchored = true, false
		part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
		part.CFrame = body.CFrame * CFrame.new(piece.at)
		local weld = Instance.new("Weld")
		weld.Name = "Pin"
		weld.Part0, weld.Part1 = body, part
		weld.C0 = CFrame.new(piece.at)
		weld.Parent = folder
		part.Parent = folder
	end
	local old = look:FindFirstChild("Workwear")
	if old then
		old:Destroy()
	end
	folder.Parent = look
end

local folder = assert(ServerStorage:FindFirstChild("PilotLooks"), "no PilotLooks in ServerStorage")
local done = 0
for name, plan in LOOKS do
	local look = folder:FindFirstChild(name)
	if not look then
		print(`PILOT WRONG: no look {name}`)
		continue
	end
	local ok, problem = pcall(dress, look, plan)
	if ok then
		done += 1
	else
		print(`PILOT WRONG: {name}: {problem}`)
	end
end
print(`PILOT done: {done} of 8 looks, {#folder:GetDescendants()} descendants`)
