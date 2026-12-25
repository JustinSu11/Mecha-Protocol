--!strict
-- The edge of the safe ground in the world, as a fight's last two minutes close in (docs/DESIGN.md): a see-through wall
-- of current taller than any mech, and a yellow line with black stripes on the ground. It is this device's own picture
-- of the circle the server publishes. Nothing in it can be hit, bumped into or seen by a ray, and its parts are only
-- moved, never made again.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ArenaClose = require(Shared:WaitForChild("ArenaClose"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local ArenaEdge = {}

-- The wall is this many flat pieces. Each stands on its own stretch of ground, like a fence on a hillside.
local PIECES = 64
-- The line on the ground has this many pieces, none longer than this, so it follows the hills. They go all the way
-- round a small circle, and lie on the stretch by the camera of a large one, where the wall shows the rest.
local STEPS, STEP = 128, 60
-- How far the wall stands above its ground, far over the tallest mech, and how far it reaches into it.
local HIGH, DEEP = 600, 100
-- The ground is looked for this far above and below the arena's floor. Hills and pits lie well within it.
local ABOVE, BELOW = 2000, 1000
-- The black stripes are only on the stretch of the line by the camera: how many there are, their length and the room
-- from one to the next, in studs.
local STRIPES, STRIPE, STRIPE_EVERY = 40, 12, 24
-- The line's width and how high it stands.
local LINE_WIDE, LINE_HIGH = 7, 5
-- How see-through the wall and the posts at its joints are up close and from afar, and from how far on. The camera hangs
-- up to 320 studs behind a mech, so every piece between the two counts as close, and nothing lies over the mech and
-- what it shoots at. In the smallest circle the wall is around the whole view, 700 studs away, so it is still thin
-- there: the posts and the line on the ground show it.
local NEAR, CLEAR = 350, 0.95
local WALL_FAR, WALL_SEE = 1800, 0.7
local POST_FAR, POST_SEE = 900, 0.45
-- How often the circle is looked at again, in seconds.
local EVERY = 0.1

local PALE = Ui.colors.warn
local WHITE = Ui.colors.head

local function part(parent: Instance, color: Color3, see: number, material: Enum.Material): Part
	local made = Instance.new("Part")
	made.Anchored = true
	made.CanCollide = false
	-- Shots, the camera and every other ray go through it.
	made.CanQuery = false
	made.CanTouch = false
	made.CastShadow = false
	made.Massless = true
	made.Material = material
	made.Color = color
	made.Transparency = see
	made.Parent = parent
	return made
end

local function many(parent: Instance, count: number, color: Color3, see: number, material: Enum.Material): { Part }
	local parts: { Part } = {}
	for at = 1, count do
		parts[at] = part(parent, color, see, material)
	end
	return parts
end

local function resize(item: Part, size: Vector3)
	if (item.Size - size).Magnitude > 0.5 then
		item.Size = size
	end
end

function ArenaEdge.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))
	local folder = Instance.new("Folder")
	folder.Name = "ArenaEdge"
	local walls = many(folder, PIECES, PALE, WALL_SEE, Enum.Material.Neon)
	local rims = many(folder, PIECES, WHITE, 0.1, Enum.Material.Neon)
	local posts = many(folder, PIECES, WHITE, POST_SEE, Enum.Material.Neon)
	local lines = many(folder, STEPS, PALE, 0, Enum.Material.Neon)
	local stripes = many(folder, STRIPES, Ui.colors.ink, 0, Enum.Material.SmoothPlastic)

	-- The line follows the terrain. Wrecks and roofs stand over it rather than carrying it.
	local onGround = RaycastParams.new()
	onGround.FilterType = Enum.RaycastFilterType.Include
	onGround.FilterDescendantsInstances = { workspace.Terrain }

	local drawn, middle = 0, Vector3.zero
	-- The line's piece `at` goes from ground[at] to ground[at + 1]. Its ends are always at the same places of the circle,
	-- `every` apart as an angle, and `first` is the one that the line starts from.
	local ground: { Vector3 } = {}
	local first, every = 0, 0

	-- The ground below or above the place on the circle at this angle.
	local function groundAt(turn: number, radius: number): Vector3
		local spot = middle + Vector3.new(math.cos(turn), 0, math.sin(turn)) * radius
		local hit = workspace:Raycast(spot + Vector3.yAxis * ABOVE, Vector3.yAxis * -(ABOVE + BELOW), onGround)
		return if hit then hit.Position else spot
	end

	-- Puts the wall on the circle.
	local function drawWall(radius: number)
		local moved: { BasePart } = {}
		local frames: { CFrame } = {}
		local function put(item: Part, frame: CFrame)
			table.insert(moved, item)
			table.insert(frames, frame)
		end
		local a = groundAt(0, radius)
		for piece = 1, PIECES do
			local b = groundAt(piece / PIECES * 2 * math.pi, radius)
			local foot, top = math.min(a.Y, b.Y) - DEEP, math.max(a.Y, b.Y) + HIGH
			local center = (a + b) / 2
			local height = (foot + top) / 2
			-- Facing the middle, so its width runs along the circle.
			local facing =
				CFrame.lookAt(Vector3.new(center.X, height, center.Z), Vector3.new(middle.X, height, middle.Z))
			local wide = ((b - a) * Vector3.new(1, 0, 1)).Magnitude
			resize(walls[piece], Vector3.new(wide, top - foot, 1))
			put(walls[piece], facing)
			resize(rims[piece], Vector3.new(wide + 2, 8, 3))
			put(rims[piece], facing + Vector3.yAxis * ((top - foot) / 2))
			resize(posts[piece], Vector3.new(4, top - foot, 3))
			put(posts[piece], facing.Rotation + Vector3.new(a.X, height, a.Z))
			a = b
		end
		workspace:BulkMoveTo(moved, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end

	-- Puts the line on the ground.
	local function drawLine(radius: number)
		for at = 1, STEPS + 1 do
			-- The line stands on the ground, so these are the middles of its pieces' ends.
			ground[at] = groundAt((first + at - 1) * every, radius) + Vector3.yAxis * (LINE_HIGH / 2)
		end
		local moved: { BasePart } = {}
		local frames: { CFrame } = {}
		for at, line in lines do
			local a, b = ground[at], ground[at + 1]
			resize(line, Vector3.new(LINE_WIDE, LINE_HIGH, (b - a).Magnitude + 2))
			moved[at], frames[at] = line, CFrame.lookAt((a + b) / 2, b)
		end
		workspace:BulkMoveTo(moved, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end

	-- Where the camera is around the circle, as an angle.
	local function turnOfCamera(): number
		local camera = workspace.CurrentCamera
		local eye = if camera then camera.CFrame.Position else middle
		return math.atan2(eye.Z - middle.Z, eye.X - middle.X)
	end

	-- The black stripes stay at the same places of the circle, and the ones by the camera are the ones drawn.
	local function stripe(radius: number)
		local apart = STRIPE_EVERY / radius
		local from = math.floor(turnOfCamera() / apart) - STRIPES // 2
		for at, item in stripes do
			local place = (from + at) * apart / every - first
			local step = math.clamp(math.floor(place) + 1, 1, STEPS)
			local a, b = ground[step], ground[step + 1]
			local spot = a:Lerp(b, math.clamp(place - step + 1, 0, 1))
			resize(item, Vector3.new(LINE_WIDE + 0.4, LINE_HIGH + 0.4, STRIPE))
			item.CFrame = CFrame.lookAt(spot, spot + (b - a))
		end
	end

	-- Clears the pieces close to the camera.
	local function clear(radius: number)
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		local eye = (camera.CFrame.Position - middle) * Vector3.new(1, 0, 1)
		local function corner(piece: number): Vector3
			local turn = piece / PIECES * 2 * math.pi
			return Vector3.new(math.cos(turn), 0, math.sin(turn)) * radius
		end
		local function fade(item: Part, away: number, far: number, least: number)
			local see = least + (CLEAR - least) * math.clamp((far - away) / (far - NEAR), 0, 1)
			if math.abs(item.Transparency - see) > 0.01 then
				item.Transparency = see
			end
		end
		for piece = 1, PIECES do
			local a, b = corner(piece - 1), corner(piece)
			local along = b - a
			local closest = a + along * math.clamp((eye - a):Dot(along) / along:Dot(along), 0, 1)
			fade(walls[piece], (eye - closest).Magnitude, WALL_FAR, WALL_SEE)
			fade(posts[piece], (eye - a).Magnitude, POST_FAR, POST_SEE)
		end
	end

	-- Whether this player is in the match or watches it. The hangar stands inside the arena, so nobody else gets it.
	local function isWanted(): boolean
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local watching = player:GetAttribute("Watching")
		return (mech ~= nil and mech:GetAttribute("InMatch") == true) or (type(watching) == "string" and watching ~= "")
	end

	local waited = EVERY
	RunService.Heartbeat:Connect(function(seconds: number)
		waited += seconds
		if waited < EVERY then
			return
		end
		waited = 0
		local at, start = state:GetAttribute("CloseMiddle"), state:GetAttribute("CloseStart")
		local final, movesAt = state:GetAttribute("CloseFinal"), state:GetAttribute("CloseMovesAt")
		if
			typeof(at) ~= "Vector3"
			or typeof(start) ~= "number"
			or typeof(final) ~= "number"
			or typeof(movesAt) ~= "number"
			or not isWanted()
		then
			folder.Parent, drawn = nil, 0
			return
		end
		local plan = { middle = { x = at.X, z = at.Z }, start = start, final = final }
		local radius = ArenaClose.radiusAt(plan, movesAt, workspace:GetServerTimeNow())
		local isMoved = math.abs(radius - drawn) > 0.5 or at ~= middle
		if isMoved then
			drawn, middle = radius, at
			drawWall(radius)
		end
		-- While it stands still, only the line, its stripes and what is see-through follow the camera.
		every = math.min(2 * math.pi / STEPS, STEP / radius)
		local from = math.floor(turnOfCamera() / every) - STEPS // 2
		if isMoved or from ~= first then
			first = from
			drawLine(radius)
		end
		stripe(radius)
		clear(radius)
		folder.Parent = workspace
	end)
end

return ArenaEdge
