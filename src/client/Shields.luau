--!strict
-- A bubble around every other mech in a fight while its shield holds. When the shield breaks, it shatters.
-- The player's own shield is on their HUD, so the bubble never blocks their view.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Bubble = require(Shared:WaitForChild("Bubble"))
local Parts = require(Shared:WaitForChild("Parts"))
local EachChild = require(script.Parent:WaitForChild("EachChild"))
local EffectMeshes = require(script.Parent:WaitForChild("EffectMeshes"))
local Honeycombs = require(script.Parent:WaitForChild("Honeycombs"))
local Round = require(script.Parent:WaitForChild("Round"))

local Shields = {}

-- Deeper than the sky, so the bubble shows in front of it. The honeycomb on it is a bit paler.
local COLOR, LINES = Color3.fromRGB(50, 120, 255), Color3.fromRGB(90, 215, 255)
-- The honeycomb fades between these distances from the camera, in studs. Farther away its lines are thinner than a pixel
-- and would flicker.
local LINES_FADE, LINES_GONE = 400, 650

-- The news that a shield broke can arrive before the shot that broke it. For this many seconds, that shot still finds
-- where the bubble was.
local LINGERS = 0.5
-- A shield breaks where it was hit last, if that was at most this many seconds ago.
local LAST_HIT = 1
-- How far a hit lights up the honeycomb: a small shot, and any other. 1 is the other side of the bubble.
local SMALL_REACH, REACH = 0.13, 0.3

-- Where a mech's bubble is, counted from its root, and how wide it is. `brokeAt` is when its shield broke, if it did.
-- `hit` is the way from the middle of the bubble to the last hit, as the bubble sees it, `hitAt` when that was, and
-- `isOwn` whether the player's own mech fired it.
type Shape = {
	root: BasePart,
	offset: CFrame,
	width: number,
	brokeAt: number?,
	bubble: BasePart?,
	hit: Vector3?,
	hitAt: number?,
	isOwn: boolean?,
	remake: () -> (),
}
-- Where a shot went into a bubble, and which way the bubble faces there.
export type Wave = { at: Vector3, normal: Vector3 }

local shapes: { [Instance]: Shape } = {}

-- A bubble that goes where `root` goes: a smooth ball with a honeycomb of faint lines on it. Until their meshes have
-- loaded, a ball of Roblox takes their place.
local function makeBubble(root: BasePart, at: CFrame, width: number): BasePart
	local mesh, lines = EffectMeshes.copy("ShieldBall"), EffectMeshes.copy("ShieldLines")
	local bubble: BasePart
	if mesh and lines then
		bubble = mesh
	else
		local ball = Instance.new("Part")
		ball.Shape = Enum.PartType.Ball
		ball.CastShadow = false
		ball.Massless = true
		ball.CanCollide, ball.CanTouch, ball.CanQuery = false, false, false
		bubble = ball
	end
	bubble.Name = "ShieldBubble"
	bubble.Material = Enum.Material.ForceField
	bubble.Color = COLOR
	bubble.Size = Vector3.one * width
	bubble.CFrame = at
	local joint = Instance.new("WeldConstraint")
	joint.Part0, joint.Part1 = root, bubble
	joint.Parent = bubble
	if mesh and lines then
		lines.Name = "Lines"
		lines.Material = Enum.Material.ForceField
		lines.Color = LINES
		-- Both meshes are made for a radius of 1 stud.
		lines.Size *= width / 2
		lines.CFrame = at
		local own = Instance.new("WeldConstraint")
		own.Part0, own.Part1 = bubble, lines
		own.Parent = lines
		lines.Parent = bubble
	end
	-- Outside the mech, so its outline keeps the mech's own shape.
	bubble.Parent = workspace
	if bubble ~= mesh then
		Round.keep(bubble, "Shell")
	end
	return bubble
end

local function fadeLines()
	local camera = workspace.CurrentCamera
	for _, shape in shapes do
		local lines = shape.bubble and shape.bubble:FindFirstChild("Lines")
		if camera and lines and lines:IsA("BasePart") then
			local away = (lines.Position - camera.CFrame.Position).Magnitude
			lines.Transparency = math.clamp((away - LINES_FADE) / (LINES_GONE - LINES_FADE), 0, 1)
		end
	end
end

-- Returns how to stop watching.
local function watch(mech: Instance): () -> ()
	if not mech:IsA("Model") or mech.Name == tostring(Players.LocalPlayer.UserId) then
		return function() end
	end
	local connections: { RBXScriptConnection } = {}
	local bubble: BasePart? = nil
	local function refresh()
		local left, root = mech:GetAttribute("Shield"), mech.PrimaryPart
		-- Weapons are only armed in fights, so the hangar stays free of bubbles.
		local canShow = mech.Parent ~= nil
			and mech:GetAttribute("Armed") == true
			and mech:GetAttribute("Cloaked") ~= true
		local shown = canShow and typeof(left) == "number" and left > 0
		local shape = shapes[mech]
		if bubble then
			if canShow and typeof(left) == "number" and left <= 0 then
				if shape and shape.hitAt and os.clock() - shape.hitAt <= LAST_HIT then
					Honeycombs.shatter(mech, bubble, shape.hit, shape.isOwn)
				else
					Honeycombs.shatter(mech, bubble)
				end
			else
				bubble:Destroy()
			end
			bubble = nil
		end
		if not shown or not root then
			if shape and canShow then
				shape.bubble = nil
				shape.brokeAt = shape.brokeAt or os.clock()
			else
				shapes[mech] = nil
			end
			return
		end
		local box = mech:GetBoundingBox()
		-- A mech as deep as it is wide has corners farther out than its longest side tells.
		local reach = 0
		for _, block in mech:GetChildren() do
			if block:IsA("BasePart") then
				local middle, half = block.CFrame:PointToObjectSpace(box.Position), block.Size / 2
				local x, y, z = math.abs(middle.X) + half.X, math.abs(middle.Y) + half.Y, math.abs(middle.Z) + half.Z
				reach = math.max(reach, Vector3.new(x, y, z).Magnitude)
			end
		end
		local made = makeBubble(root, box, Bubble.width(reach))
		bubble = made
		shapes[mech] = {
			root = root,
			offset = root.CFrame:ToObjectSpace(box),
			width = made.Size.X,
			brokeAt = nil,
			bubble = made,
			remake = refresh,
		}
	end
	for _, name in { "Armed", "Cloaked" } do
		table.insert(connections, mech:GetAttributeChangedSignal(name):Connect(refresh))
	end
	local shield = mech:GetAttributeChangedSignal("Shield"):Connect(function()
		-- The bubble looks the same however much the shield holds. One that refills changes four times a second, and
		-- measuring a big mech each time would cost frames.
		local left = mech:GetAttribute("Shield")
		if (typeof(left) == "number" and left > 0) ~= (bubble ~= nil) then
			refresh()
		end
	end)
	table.insert(connections, shield)
	table.insert(connections, mech:GetPropertyChangedSignal("PrimaryPart"):Connect(refresh))
	-- A mech can arrive here before its parts do, so it is measured again once they came. They come many at a time.
	local waiting = false
	local function measureAgain(block: Instance)
		if waiting or not block:IsA("BasePart") then
			return
		end
		waiting = true
		task.defer(function()
			waiting = false
			refresh()
		end)
	end
	table.insert(connections, mech.ChildAdded:Connect(measureAgain))
	table.insert(connections, mech.ChildRemoved:Connect(measureAgain))
	table.insert(connections, mech.AncestryChanged:Connect(refresh))
	refresh()
	return function()
		for _, connection in connections do
			connection:Disconnect()
		end
		if bubble then
			bubble:Destroy()
			bubble = nil
		end
		shapes[mech] = nil
	end
end

-- What a shot that ended on `hit` shows: where it ripples the bubble, if it does, and whether the armor shows a hit.
-- Everything that marks hits asks here, so that the bubble and the armor never both show a hit that only one took.
function Shields.struck(shot: Barrel.Shot, hit: RaycastResult): (Wave?, boolean)
	local mech = hit.Instance.Parent
	local shape = mech and shapes[mech]
	local part = shot.gun and Parts.list[shot.gun.Name]
	local ripples, reaches = Bubble.shows(shot.soaked)
	if not shape or not ripples or (shape.brokeAt and os.clock() - shape.brokeAt > LINGERS) then
		return nil, true
	end
	local middle, radius = (shape.root.CFrame * shape.offset).Position, shape.width / 2
	local from = shot.from
	if shot.gun and part and part.gun and part.gun.fly then
		-- A missile only tells the last bit of its flight, which is already inside the bubble.
		if (shot.gun.Position - middle).Magnitude <= radius then
			return nil, true
		end
		from = hit.Position - (shot.to - shot.from).Unit * 2 * shape.width
	end
	local at = Bubble.entry(from, hit.Position, middle, shape.width)
	if not at then
		return nil, true
	end
	return { at = at, normal = (at - middle).Unit }, reaches
end

-- Lights up the honeycomb where a shot went into the bubble of a mech. A bubble that breaks starts from there. The
-- player sees what their own shots do however far away it is.
function Shields.light(mech: Instance?, wave: Wave, isSmall: boolean, isOwn: boolean)
	local shape = mech and shapes[mech]
	if not shape or not shape.bubble then
		return
	end
	local way = shape.bubble.CFrame:VectorToObjectSpace(wave.normal)
	shape.hit, shape.hitAt, shape.isOwn = way, os.clock(), isOwn
	Honeycombs.touch(shape.bubble, way, if isSmall then SMALL_REACH else REACH, isOwn)
end

-- Bubbles from before the meshes had loaded get their honeycomb.
local function addLines()
	for _, shape in shapes do
		if shape.bubble and not shape.bubble:FindFirstChild("Lines") then
			shape.remake()
		end
	end
end

function Shields.start()
	EffectMeshes.start(addLines)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	EachChild.watch(mechs, watch)
	RunService.PreRender:Connect(fadeLines)
end

return Shields
