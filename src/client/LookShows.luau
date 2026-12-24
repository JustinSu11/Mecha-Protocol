--!strict
-- The two big moments of a mech look, on every device. Overgrown: a cage of vines grows around the lift while the mech
-- comes up and sinks away before the fight starts, and where the mech is destroyed its flowers fly off and a tree grows.
-- BlueprintShow.luau has those of Blueprint.
-- Nobody can stand on these or shoot them, and they never stay long enough to hide in.
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Detail = require(Shared:WaitForChild("Detail"))
local Drawing = require(Shared:WaitForChild("Drawing"))
local BlueprintShow = require(script.Parent:WaitForChild("BlueprintShow"))
local EachChild = require(script.Parent:WaitForChild("EachChild"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local MechLooks = require(script.Parent:WaitForChild("MechLooks"))

local LookShows = {}

-- The arrival, in seconds: the cage is up, starts to open, and is gone. The lift takes 4.5 seconds.
local CAGE_UP, CAGE_OPENS, ARRIVES = 1.6, 3.1, 4.3
-- How far the cage starts and ends below the ground, how much it turns on its way up, and how much wider it opens.
local CAGE_DEPTH, CAGE_TURN, CAGE_OPEN = 95, math.rad(70), 0.45
-- The tree, in seconds after the blast: grows from, is grown, its crown opens, sinks from, and is gone.
-- The shop's window starts over before the tree sinks.
LookShows.TREE_STANDS = 4.4
local TREE_FROM, TREE_UP, CROWN_UP, TREE_SINKS, TREE_GONE = 0.35, 1.1, 1.5, 4.5, 5.5
local TREE_DEPTH, TREE_SIZE = 110, 1.15
-- Flowers that fly off a destroyed mech: how many, on a phone, for how long, how far out and up, and how fast they fall.
local BLOOMS, BLOOMS_LIGHT, BLOOMS_LAST = 44, 14, 2.6
-- They start all over the body, this far from its middle.
local BLOOMS_START = 24
local BLOOMS_OUT, BLOOMS_UP, BLOOMS_FALL = 60, 34, 16
-- The pieces are made for a mech that is this wide with its legs, in studs.
local WIDE = 110
-- A mech's middle is this much higher over the ground than its height says. See MechAssembly.create.
local STANDS = 2

local random = Random.new()

-- 0 before `from`, 1 after `to`, and soft at both ends.
function LookShows.ease(from: number, to: number, now: number): number
	local share = math.clamp((now - from) / (to - from), 0, 1)
	return share * share * (3 - 2 * share)
end

-- Goes a bit past 1 before it settles, like something that pops open.
local function pop(from: number, to: number, now: number): number
	local share = math.clamp((now - from) / (to - from), 0, 1) - 1
	return 1 + 2.7 * share ^ 3 + 1.7 * share ^ 2
end

function LookShows.copy(pieces: Instance, name: string): BasePart?
	local template = pieces:FindFirstChild(name)
	if not template or not template:IsA("BasePart") then
		return nil
	end
	local part = template:Clone()
	part.Anchored = true
	part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = false, false, false, false
	return part
end

-- Puts a piece with its pivot at `at`, this much larger than it was made.
function LookShows.put(part: BasePart, made: BasePart, at: CFrame, scale: Vector3)
	part.Size = made.Size * scale
	part.CFrame = at * CFrame.new(-made.PivotOffset.Position * scale)
end

-- Calls `step` with the seconds since the start in every frame, and then removes the parts.
local function play(parts: { BasePart }, lasts: number, step: (now: number) -> ())
	local now = 0
	step(0)
	for _, part in parts do
		part.Parent = workspace
	end
	local connection: RBXScriptConnection
	connection = RunService.PreRender:Connect(function(passed)
		now += passed
		if now < lasts then
			step(now)
			return
		end
		connection:Disconnect()
		for _, part in parts do
			part:Destroy()
		end
	end)
end

-- "Full", "Light", or nothing for a spot too far away.
local function strengthAt(position: Vector3): string?
	local camera = workspace.CurrentCamera
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	return if camera then Detail.wake((camera.CFrame.Position - position).Magnitude, isPhone, false, nil) else nil
end

local function mostLines(strength: string): number
	return if strength == "Full"
		then Drawing.MOST + Drawing.MOST_PARTS
		else Drawing.MOST_LIGHT + Drawing.MOST_PARTS_LIGHT
end

local function arrive(mech: Model)
	local goal, height = mech:GetAttribute("RisesTo"), mech:GetAttribute("Height")
	local pieces = MechLooks.piecesOf(mech)
	if typeof(goal) ~= "Vector3" or type(height) ~= "number" or not pieces or GuiService.ReducedMotionEnabled then
		return
	end
	local strength = strengthAt(goal)
	if not strength then
		return
	end
	local ground = CFrame.new(goal - Vector3.yAxis * (height + STANDS))
	if pieces.Name == "Blueprint" then
		local items, now = MechLooks.drawing(mech)
		-- The lift only goes up, so the mech already faces the way it will stand.
		play(
			BlueprintShow.arrival(
				pieces,
				items,
				now.Rotation + ground.Position,
				now.Rotation + goal,
				mostLines(strength),
				function()
					local root = mech.PrimaryPart
					return if root then goal.Y - root.Position.Y else 0
				end
			)
		)
		return
	end
	local made, cage = pieces:FindFirstChild("Cage"), LookShows.copy(pieces, "Cage")
	if not made or not made:IsA("BasePart") or not cage then
		return
	end
	local size = mech:GetExtentsSize()
	local scale = math.clamp(math.max(size.X, size.Z) / WIDE, 0.6, 1.5)
	play({ cage }, ARRIVES, function(now)
		local up, open = LookShows.ease(0, CAGE_UP, now), LookShows.ease(CAGE_OPENS, ARRIVES, now)
		local depth = CAGE_DEPTH * scale * (1 - up + open)
		local wide = scale * (1 + CAGE_OPEN * open)
		local at = ground * CFrame.new(0, -depth, 0) * CFrame.Angles(0, CAGE_TURN * (up - 1), 0)
		LookShows.put(cage, made, at, Vector3.new(wide, scale, wide))
	end)
end

-- The flowers of a destroyed mech fly off to all sides, turn and sink. Returns them, how long they last in seconds, and
-- what moves them.
function LookShows.flowers(
	pieces: Instance,
	middle: Vector3,
	scale: number,
	count: number
): ({ BasePart }, number, (now: number) -> ())
	local made = pieces:FindFirstChild("Bloom")
	local blooms: { BasePart } = {}
	if not made or not made:IsA("BasePart") then
		return blooms, 0, function() end
	end
	local ways: { { out: Vector3, turn: Vector3, size: number } } = {}
	for at = 1, count do
		local bloom = LookShows.copy(pieces, "Bloom")
		if bloom then
			local around = random:NextNumber(0, 2 * math.pi)
			local far = random:NextNumber(0.4, 1)
			blooms[at] = bloom
			ways[at] = {
				out = Vector3.new(math.sin(around) * far, random:NextNumber(-0.5, 1), math.cos(around) * far),
				turn = Vector3.new(random:NextNumber(-3, 3), random:NextNumber(-3, 3), random:NextNumber(-3, 3)),
				size = scale * random:NextNumber(1.5, 2.8),
			}
		end
	end
	return blooms,
		BLOOMS_LAST,
		function(now)
			-- They slow down in the air.
			local went = 1 - math.exp(-2 * now)
			local size = pop(0, 0.3, now) * (1 - LookShows.ease(BLOOMS_LAST - 0.7, BLOOMS_LAST, now))
			for at, bloom in blooms do
				local way = ways[at]
				local out = BLOOMS_START + BLOOMS_OUT * went
				local moved = Vector3.new(way.out.X * out, way.out.Y * BLOOMS_UP * went, way.out.Z * out)
				local spot = middle + (moved - Vector3.yAxis * BLOOMS_FALL * now) * scale
				local turned = way.turn * now
				local frame = CFrame.new(spot) * CFrame.Angles(turned.X, turned.Y, turned.Z)
				LookShows.put(bloom, made, frame, Vector3.one * math.max(size, 0.01) * way.size)
			end
		end
end

-- The tree that grows out of `ground`. Returns its parts, how long it stays in seconds, and what moves it.
function LookShows.tree(pieces: Instance, ground: CFrame, size: number): ({ BasePart }, number, (now: number) -> ())
	local madeTree, madeCrown = pieces:FindFirstChild("Tree"), pieces:FindFirstChild("Crown")
	local tree, crown = LookShows.copy(pieces, "Tree"), LookShows.copy(pieces, "Crown")
	if
		not tree
		or not crown
		or not (madeTree and madeTree:IsA("BasePart"))
		or not (madeCrown and madeCrown:IsA("BasePart"))
	then
		return {}, 0, function() end
	end
	return { tree, crown },
		TREE_GONE,
		function(now)
			local at = ground * CFrame.new(0, -TREE_DEPTH * size * LookShows.ease(TREE_SINKS, TREE_GONE, now), 0)
			local grown = math.max(LookShows.ease(TREE_FROM, TREE_UP, now), 0.01) * size
			LookShows.put(tree, madeTree, at, Vector3.new(grown, grown, grown))
			local open = math.max(pop(TREE_UP - 0.3, CROWN_UP, now), 0.01)
			-- The crown opens from its own middle, up in the branches.
			local held = -madeCrown.PivotOffset.Position * size
			crown.Size = madeCrown.Size * size * open
			crown.CFrame = at * CFrame.new(held)
		end
end

-- Folds the drawing of a mech onto the floor under it. Every player sees the stamp the right way up.
local function scrap(pieces: Instance, mech: Model, middle: Vector3, strength: string)
	local floor, camera = Bursts.floor(middle), workspace.CurrentCamera
	if not floor or not camera then
		return
	end
	local items, last = MechLooks.drawing(mech)
	local normal = floor.LookVector
	local away = floor.Position - camera.CFrame.Position
	away -= normal * away:Dot(normal)
	away = if away.Magnitude > 0.1 then away.Unit else floor.UpVector
	local ground = CFrame.fromMatrix(floor.Position, away:Cross(normal), normal)
	play(BlueprintShow.scrapped(pieces, items, ground, last, mostLines(strength)))
end

-- Call when a mech blows up. `middle` is where it was, and `scale` its size next to a mech of 100 studs.
function LookShows.wreck(mech: Model, middle: Vector3, scale: number)
	local pieces = MechLooks.piecesOf(mech)
	local strength = strengthAt(middle)
	if not pieces or not strength then
		return
	end
	if pieces.Name == "Blueprint" then
		scrap(pieces, mech, middle, strength)
		return
	end
	play(LookShows.flowers(pieces, middle, scale, if strength == "Full" then BLOOMS else BLOOMS_LIGHT))
	local floor = Bursts.floor(middle)
	if not floor then
		return
	end
	-- Straight up, also on a slope.
	local ground = CFrame.new(floor.Position) * CFrame.Angles(0, random:NextNumber(0, 2 * math.pi), 0)
	play(LookShows.tree(pieces, ground, math.clamp(scale * TREE_SIZE, 0.7, 1.3)))
end

function LookShows.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	EachChild.watch(mechs, function(mech)
		if not mech:IsA("Model") then
			return function() end
		end
		local lifted = mech:GetAttributeChangedSignal("RisesTo"):Connect(function()
			arrive(mech)
		end)
		return function()
			lifted:Disconnect()
		end
	end)
end

return LookShows
