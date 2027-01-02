--!strict
-- The mark of a new player's first fight, like Hunter's Mark in World of Warcraft: a circle that closes in on the red
-- mech and an arrow that bobs over it. Arrows on the ground lead to it. Guide decides when it shows.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local FirstFight = require(Shared:WaitForChild("FirstFight"))
local FxImages = require(Shared:WaitForChild("FxImages"))

local TargetMark = {}

local RED, PALE = Color3.fromRGB(255, 38, 24), Color3.fromRGB(255, 214, 190)
-- The arrow with its glow, in studs: how big it is, how far its middle is over the middle of the mech, and how far it
-- goes up and down, once in this many seconds.
local WIDTH, HEIGHT, ABOVE = 63, 76, 104
local BOB, BOB_TIME = 5, 1.1
-- The circle around the whole mech, also in studs. Its legs reach lower than its head reaches up. It closes in on the
-- mech once, from this many times its size, in this many seconds.
local CIRCLE, CIRCLE_ABOVE = 149, -14
local OPEN, CLOSING = 2.2, 0.6
-- How far the arrows on the ground lie over it, in studs, and how many seconds each takes to where the next one was.
local LIFT, GLIDE_TIME = 1.5, 1.2
-- The arrows start where the player was and stay there while they walk to the red mech. They start over from the player
-- once they are this many studs off that way.
local OFF_WAY = 120
-- How deep below a mech its ground can be, in studs.
local DEEPEST = 400

type Ground = { body: Beam, core: Beam, back: Attachment, tip: Attachment }
type Mark = {
	arrow: Attachment,
	circle: Attachment,
	size: BillboardGui,
	since: number,
	start: Vector3?,
	ground: { Ground },
}

local mark: Mark? = nil

local function spot(name: string): Attachment
	local made = Instance.new("Attachment")
	made.Name = name
	-- The terrain sits at the middle of the world, so its attachments are where they say they are.
	made.Parent = workspace.Terrain
	return made
end

local function picture(name: string, color: Color3, parent: Instance)
	local image = Instance.new("ImageLabel")
	image.Name = name
	image.BackgroundTransparency = 1
	image.Size = UDim2.fromScale(1, 1)
	image.Image = FxImages[name]
	image.ImageColor3 = color
	image.Parent = parent
end

-- A picture at a spot in the world that faces the camera and shows through what is in front of it.
local function board(at: Attachment, width: number, height: number, body: string, core: string): BillboardGui
	local made = Instance.new("BillboardGui")
	made.Name = "TargetMark"
	made.Size = UDim2.fromScale(width, height)
	made.AlwaysOnTop = true
	made.LightInfluence = 0
	picture(body, RED, made)
	picture(core, PALE, made)
	made.Parent = at
	return made
end

-- The big numbers painted on the yard are gone from this player's screen while the arrows show. One lies right under the
-- arrows: they are hard to see on its white paint, and Roblox draws it over some of them.
local function setNumbers(isShown: boolean)
	local yard = workspace:FindFirstChild("SoloYard")
	local ring = yard and yard:FindFirstChild("HangarRing")
	local look = ring and ring:FindFirstChild("YardLook")
	for _, part in if look then look:GetChildren() else {} do
		if part:IsA("BasePart") and string.match(part.Name, "^Mark%d$") then
			part.LocalTransparencyModifier = if isShown then 0 else 1
		end
	end
end

local function make(): Mark
	local arrow, circle = spot("TargetArrow"), spot("TargetCircle")
	board(arrow, WIDTH, HEIGHT, "MarkArrow", "MarkArrowCore")
	local size = board(circle, CIRCLE, CIRCLE, "MarkCircle", "MarkCircleCore")
	setNumbers(false)
	return { arrow = arrow, circle = circle, size = size, since = os.clock(), ground = {} }
end

-- One picture of an arrow on the ground, flat between two attachments.
local function flatPicture(name: string, color: Color3, back: Attachment, tip: Attachment): Beam
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = tip, back
	beam.FaceCamera = false
	beam.Segments = 1
	beam.CurveSize0, beam.CurveSize1 = 0, 0
	beam.Texture = FxImages[name]
	beam.TextureMode = Enum.TextureMode.Stretch
	beam.TextureLength, beam.TextureSpeed = 1, 0
	beam.Color = ColorSequence.new(color)
	beam.LightInfluence, beam.LightEmission = 0, 0
	beam.Parent = back
	return beam
end

local function makeGround(): Ground
	local back, tip = spot("TargetWay"), spot("TargetWay")
	local core = flatPicture("MarkGroundCore", PALE, back, tip)
	-- A little closer to the camera, so it is always drawn over the body.
	core.ZOffset = 1
	return { body = flatPicture("MarkGround", RED, back, tip), core = core, back = back, tip = tip }
end

local function groundUnder(at: Vector3): number
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { workspace:FindFirstChild("Mechs") :: Instance }
	params.RespectCanCollide = true
	local hit = workspace:Raycast(at, Vector3.yAxis * -DEEPEST, params)
	return if hit then hit.Position.Y else at.Y
end

local function flat(way: Vector3): Vector3
	return Vector3.new(way.X, 0, way.Z)
end

-- How far `at` is from the straight way between two places, seen from above.
local function offWay(at: Vector3, from: Vector3, to: Vector3): number
	local way, gone = flat(to - from), flat(at - from)
	local share = if way.Magnitude > 0 then math.clamp(gone:Dot(way) / way:Dot(way), 0, 1) else 0
	return (gone - way * share).Magnitude
end

-- Puts the mark on `target`, for the player in `own`. Call it every frame.
function TargetMark.show(own: Model?, target: Model)
	local shown = mark or make()
	mark = shown
	local isStill = GuiService.ReducedMotionEnabled
	local middle = target:GetPivot().Position
	local bob = if isStill then 0 else math.sin(os.clock() * 2 * math.pi / BOB_TIME) * BOB
	shown.arrow.WorldPosition = middle + Vector3.yAxis * (ABOVE + bob)
	shown.circle.WorldPosition = middle + Vector3.yAxis * CIRCLE_ABOVE
	local closed = if isStill then 1 else math.min((os.clock() - shown.since) / CLOSING, 1)
	local size = CIRCLE * (1 + (OPEN - 1) * (1 - closed) ^ 2)
	shown.size.Size = UDim2.fromScale(size, size)

	local player = if own then own:GetPivot().Position else middle
	local start = shown.start
	local from = if start and offWay(player, start, middle) <= OFF_WAY then start else player
	shown.start = from
	local way = flat(middle - from)
	local glide = if isStill then 0.5 else os.clock() / GLIDE_TIME % 1
	local arrows = FirstFight.arrows(way.Magnitude, flat(middle - player).Magnitude, glide)
	for index = #shown.ground + 1, #arrows do
		shown.ground[index] = makeGround()
	end
	local low, finish = groundUnder(from) + LIFT, groundUnder(middle) + LIFT
	for index, ground in shown.ground do
		local arrow = arrows[index]
		ground.body.Enabled, ground.core.Enabled = arrow ~= nil, arrow ~= nil
		if not arrow then
			continue
		end
		local ahead = way.Unit
		local left = -ahead:Cross(Vector3.yAxis)
		local function place(at: FirstFight.Spot): Vector3
			local height = low + (finish - low) * math.clamp(at.ahead / way.Magnitude, 0, 1)
			local spotAt = from + left * at.left + ahead * at.ahead
			return Vector3.new(spotAt.X, height, spotAt.Z)
		end
		local back, tip = place(arrow.back), place(arrow.tip)
		-- A beam that doesn't face the camera is as wide as the green axis of its ends, so that one lies on the ground.
		local along = (tip - back).Unit
		local across = along:Cross(Vector3.yAxis).Unit
		ground.back.WorldCFrame = CFrame.fromMatrix(back, along, across)
		ground.tip.WorldCFrame = CFrame.fromMatrix(tip, along, across)
		for _, beam in { ground.body, ground.core } do
			beam.Width0, beam.Width1 = arrow.wide, arrow.wide
			beam.Transparency = NumberSequence.new(1 - arrow.shown)
		end
	end
end

function TargetMark.hide()
	local shown = mark
	if not shown then
		return
	end
	mark = nil
	shown.arrow:Destroy()
	shown.circle:Destroy()
	for _, ground in shown.ground do
		ground.back:Destroy()
		ground.tip:Destroy()
	end
	setNumbers(true)
end

return TargetMark
