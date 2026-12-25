--!strict
-- A plain bubble around every other mech in a fight while its shield holds, until the real effect is made.
-- The player's own shield is on their HUD, so the bubble never blocks their view.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Bubble = require(Shared:WaitForChild("Bubble"))
local Parts = require(Shared:WaitForChild("Parts"))
local EachChild = require(script.Parent:WaitForChild("EachChild"))
local Round = require(script.Parent:WaitForChild("Round"))

local Shields = {}

-- Deeper than the sky, so the bubble shows in front of it.
local COLOR = Color3.fromRGB(50, 120, 255)

-- The news that a shield broke can arrive before the shot that broke it. For this many seconds, that shot still finds
-- where the bubble was.
local LINGERS = 0.5

-- Where a mech's bubble is, counted from its root, and how wide it is. `brokeAt` is when its shield broke, if it did.
type Shape = { root: BasePart, offset: CFrame, width: number, brokeAt: number? }
-- Where a shot went into a bubble, which way the bubble faces there, and the radius of the bubble.
export type Wave = { at: Vector3, normal: Vector3, radius: number }

local shapes: { [Instance]: Shape } = {}

local function makeBubble(): Part
	local bubble = Instance.new("Part")
	bubble.Name = "ShieldBubble"
	bubble.Shape = Enum.PartType.Ball
	bubble.Material = Enum.Material.ForceField
	bubble.Color = COLOR
	bubble.CastShadow = false
	bubble.Massless = true
	bubble.CanCollide = false
	bubble.CanTouch = false
	bubble.CanQuery = false
	return bubble
end

-- Returns how to stop watching.
local function watch(mech: Instance): () -> ()
	if not mech:IsA("Model") or mech.Name == tostring(Players.LocalPlayer.UserId) then
		return function() end
	end
	local connections: { RBXScriptConnection } = {}
	local bubble: Part? = nil
	local function refresh()
		local left, root = mech:GetAttribute("Shield"), mech.PrimaryPart
		-- Weapons are only armed in fights, so the hangar stays free of bubbles.
		local canShow = mech.Parent ~= nil
			and mech:GetAttribute("Armed") == true
			and mech:GetAttribute("Cloaked") ~= true
		local shown = canShow and typeof(left) == "number" and left > 0
		if bubble then
			bubble:Destroy()
			bubble = nil
		end
		if not shown or not root then
			local shape = shapes[mech]
			if shape and canShow then
				shape.brokeAt = shape.brokeAt or os.clock()
			else
				shapes[mech] = nil
			end
			return
		end
		local box, size = mech:GetBoundingBox()
		local made = makeBubble()
		made.Size = Vector3.one * Bubble.width(size)
		made.CFrame = box
		local joint = Instance.new("WeldConstraint")
		joint.Part0 = root
		joint.Part1 = made
		joint.Parent = made
		-- Outside the mech, so its outline keeps the mech's own shape.
		made.Parent = workspace
		Round.keep(made, "Shell")
		bubble = made
		shapes[mech] = { root = root, offset = root.CFrame:ToObjectSpace(box), width = made.Size.X, brokeAt = nil }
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
	return { at = at, normal = (at - middle).Unit, radius = radius }, reaches
end

function Shields.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	EachChild.watch(mechs, watch)
end

return Shields
