--!strict
-- Lays a flat circle on the ground under each part that has one, such as the spellbook hover pad ("Showpieces" in docs/DESIGN.md).
-- A second model can hang right under the part, such as the runes that fall from the pad.
-- Unlike the rest of a showpiece it isn't only for the closest three, because a mech has several pads and each one needs its own.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local ShowpieceKit = require(Shared:WaitForChild("ShowpieceKit"))
local ShowpieceScenes = require(Shared:WaitForChild("ShowpieceScenes"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local GroundCircles = {}

-- Seconds until the next look at which parts are close and where the ground is.
local CHECK_EVERY = 0.1
-- The most circles at once, on a computer and on a phone, and how far away they still show, in studs.
local MOST, MOST_PHONE, FAR = 32, 12, 600
-- How far a circle is over the ground, so that the two don't flicker.
local OVER = 0.12
-- From this share of its reach on, a circle gets fainter.
local FADES = 0.5

type Circle = {
	ground: ShowpieceKit.Ground,
	pieces: { BasePart },
	-- What hangs under the part.
	falling: { BasePart },
	-- How see-through the part is on this device, from 0 to 1.
	hidden: number,
	-- Where the ground under the part was at the last look, and which way it faces.
	at: Vector3,
	up: Vector3,
}
local shown: { [BasePart]: Circle } = {}

local function remove(block: BasePart)
	local circle = shown[block]
	shown[block] = nil
	if circle then
		for _, piece in circle.pieces do
			piece:Destroy()
		end
		for _, piece in circle.falling do
			piece:Destroy()
		end
	end
end

-- The player's own parts turn see-through when they are in the way of the aim (src/client/ClearAim.luau). The runes go with them.
local function follow(block: BasePart, circle: Circle)
	local skin = block:FindFirstChild("Skin")
	local root = if skin and skin:IsA("Model") then skin.PrimaryPart else nil
	local hidden = if root then root.LocalTransparencyModifier else 0
	if hidden == circle.hidden then
		return
	end
	circle.hidden = hidden
	for _, piece in circle.pieces do
		piece.LocalTransparencyModifier = hidden
	end
	for _, piece in circle.falling do
		piece.LocalTransparencyModifier = hidden
	end
end

-- How far a part reaches down from its middle, whichever way it is turned.
local function below(block: BasePart): number
	local frame, size = block.CFrame, block.Size
	return (
		math.abs(frame.RightVector.Y) * size.X
		+ math.abs(frame.UpVector.Y) * size.Y
		+ math.abs(frame.LookVector.Y) * size.Z
	) / 2
end

local function copies(name: string, parent: Instance): { BasePart }
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	local template = models and models:FindFirstChild(name)
	local pieces: { BasePart } = {}
	for _, item in if template then template:GetDescendants() else {} do
		if item:IsA("MeshPart") then
			local piece = item:Clone()
			for _, joint in piece:GetChildren() do
				joint:Destroy()
			end
			piece.Name = if item.Parent and item.Parent.Name == "Glow" then "Glow" else "Detail"
			piece.Anchored, piece.CastShadow = true, false
			piece.CanCollide, piece.CanTouch, piece.CanQuery = false, false, false
			piece.Parent = parent
			table.insert(pieces, piece)
		end
	end
	return pieces
end

local function add(block: BasePart, ground: ShowpieceKit.Ground, parent: Instance): Circle?
	local pieces = copies(ground.model, parent)
	if #pieces == 0 then
		return nil
	end
	local circle: Circle = {
		ground = ground,
		pieces = pieces,
		falling = if ground.falls then copies(ground.falls, parent) else {},
		hidden = 0,
		at = Vector3.zero,
		up = Vector3.yAxis,
	}
	shown[block] = circle
	return circle
end

local function refresh(mechs: Instance, parent: Instance, params: RaycastParams)
	local camera = workspace.CurrentCamera
	type Near = { block: BasePart, distance: number }
	local near: { Near } = {}
	for _, mech in if camera then mechs:GetChildren() else {} do
		if not mech:IsA("Model") or mech:GetAttribute("Cloaked") == true then
			continue
		end
		for _, block in WorkingParts.of(mech) do
			local scene = ShowpieceScenes[block.Name]
			local distance = if scene and scene.ground
				then (block.Position - camera.CFrame.Position).Magnitude
				else math.huge
			if distance <= FAR then
				table.insert(near, { block = block, distance = distance })
			end
		end
	end
	table.sort(near, function(a: Near, b: Near): boolean
		return a.distance < b.distance
	end)
	local most = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then MOST_PHONE else MOST
	local wanted: { [BasePart]: boolean } = {}
	for i = 1, math.min(#near, most) do
		local block = near[i].block
		local scene = ShowpieceScenes[block.Name]
		local ground = assert(scene.ground, "Only a scene with a ground gets this far")
		local hit = workspace:Raycast(block.Position, Vector3.new(0, -ground.reach, 0), params)
		local circle = if hit then shown[block] or add(block, ground, parent) else nil
		if not hit or not circle then
			continue
		end
		wanted[block] = true
		circle.at, circle.up = hit.Position, hit.Normal
		local core = scene.colors(block:GetAttribute(EffectColor.ATTRIBUTE)).core
		local share = hit.Distance / ground.reach
		for _, piece in circle.pieces do
			if piece.Name == "Glow" then
				piece.Color = Color3.fromRGB(core[1], core[2], core[3])
			end
			piece.Transparency = math.clamp((share - FADES) / (1 - FADES), 0, 1)
		end
		for _, piece in circle.falling do
			if piece.Name == "Glow" then
				piece.Color = Color3.fromRGB(core[1], core[2], core[3])
			end
			-- Close to the ground the runes would stick in it.
			piece.Transparency = if hit.Distance > below(block) + piece.Size.Y then 0 else 1
		end
	end
	for block in table.clone(shown) do
		if not wanted[block] then
			remove(block)
		end
	end
end

-- Flat on the ground, turned by `turn` radians.
local function lying(at: Vector3, up: Vector3, turn: number): CFrame
	local right = up:Cross(Vector3.zAxis)
	-- The ground is never as steep as a wall, but the edge of a rock can be.
	right = if right.Magnitude > 0.01 then right.Unit else Vector3.xAxis
	return CFrame.fromMatrix(at + up * OVER, right, up) * CFrame.Angles(0, turn, 0)
end

function GroundCircles.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local parent = Instance.new("Folder")
	parent.Name = "GroundCircles"
	parent.Parent = workspace
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mechs, parent }
	local waited = 0
	RunService.PreRender:Connect(function(passed)
		waited += passed
		if waited >= CHECK_EVERY then
			waited = 0
			refresh(mechs, parent, params)
		end
		local clock = os.clock()
		for block, circle in table.clone(shown) do
			local mech = block.Parent
			if not mech or mech.Parent ~= mechs or mech:GetAttribute("Cloaked") == true then
				remove(block)
				continue
			end
			follow(block, circle)
			-- The part moved since the last look, so the circle slides along the ground that was there.
			local at, up = circle.at, circle.up
			local gone = Vector3.new(block.Position.X - at.X, 0, block.Position.Z - at.Z)
			local rise = if up.Y > 0.3 then -(gone.X * up.X + gone.Z * up.Z) / up.Y else 0
			local frame = lying(at + gone + Vector3.new(0, rise, 0), up, clock * circle.ground.spin % (2 * math.pi))
			for _, piece in circle.pieces do
				piece.CFrame = frame
			end
			local turn = CFrame.Angles(0, clock * circle.ground.spin % (2 * math.pi), 0)
			for _, piece in circle.falling do
				piece.CFrame = CFrame.new(block.Position - Vector3.new(0, below(block) + piece.Size.Y / 2, 0)) * turn
			end
		end
	end)
end

return GroundCircles
