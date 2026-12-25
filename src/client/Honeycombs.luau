--!strict
-- Draws the honeycomb of a shield's bubble: a few tiles light up where a shot goes in, and all of them light up and
-- shatter when the shield breaks. Each tile is a flat beam, because a beam shines by itself and shows from both sides.
-- `Shared.Honeycomb` says where the tiles are and how they fly.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local FxImages = require(Shared:WaitForChild("FxImages"))
local Honeycomb = require(Shared:WaitForChild("Honeycomb"))
local Vfx = require(Shared:WaitForChild("Vfx"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))

local Honeycombs = {}

-- How finely a bubble is divided: into 252 tiles, and into 92 on phones and far away.
local FINE, COARSE = 5, 3
-- At most this many tiles show at once, on all mechs together, and on phones. Each one costs time to draw. The bubbles
-- closest to the camera get theirs first.
local MOST, MOST_ON_PHONES = 600, 200
-- The colors between which the tiles vary, and how much of their light they add to what is behind them.
local SEA, ICE, SHINES = Color3.fromRGB(95, 190, 255), Color3.fromRGB(185, 240, 255), 0.12
-- How clear a tile is at its brightest. The mech has to stay visible behind it.
local CLEAR = 0.25
-- The corners of the hexagon in the picture are this far from its middle: 1 is the edge of the picture. The rest is glow.
local CORNERS = 0.84
-- The effects that play along are made for a bubble of this radius, in studs.
local USUAL = 66
-- How many sparks fly off a bubble that bursts, and how many on phones and far away.
local SPARKS, LIGHT_SPARKS = 90, 20
-- Seconds between two arcs on a mech that just lost its shield, and until the last one.
local ARC_EVERY, ARCS_END = 0.1, 1.4
-- A tile that a hit lights up is there after `IN` seconds, stays for `HOLDS`, and fades for `OUT`.
local IN, HOLDS, OUT = 0.03, 0.08, 0.3
-- The light of a hit would take this long to run around the whole bubble.
local RUNS = 0.5

-- `isLoose` is set once it came off its bubble.
type Strip = { beam: Beam, left: Attachment, right: Attachment, isLoose: boolean }
type Lit = { strip: Strip, since: number, strength: number }
-- The tiles of one bubble that hits lit up, by their number, how many there are, and whether they are the coarse ones.
type Glow = { tiles: { [number]: Lit }, count: number, isLight: boolean }

local tilesOf: { [number]: { Honeycomb.Tile } } = {}
-- How many tiles show right now, with all those of a bubble that is breaking.
local shown = 0
local glows: { [BasePart]: Glow } = {}
local fading: RBXScriptConnection? = nil
local random = Random.new()

local function tilesFor(isLight: boolean): { Honeycomb.Tile }
	local fine = if isLight then COARSE else FINE
	local tiles = tilesOf[fine] or Honeycomb.tiles(fine)
	tilesOf[fine] = tiles
	return tiles
end

local function resize(strip: Strip, size: number)
	local width = 2 * size / CORNERS
	strip.beam.Width0, strip.beam.Width1 = width, width
end

-- A tile, `size` studs from its middle to its corners. `tint` is how pale it is.
local function newStrip(holder: BasePart, size: number, tint: number): Strip
	local left, right, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = left, right
	beam.FaceCamera = false
	beam.Segments = 1
	beam.Texture = FxImages.Hexagon
	beam.TextureMode = Enum.TextureMode.Stretch
	beam.TextureLength, beam.TextureSpeed = 1, 0
	beam.Color = ColorSequence.new(SEA:Lerp(ICE, tint))
	beam.LightInfluence, beam.LightEmission = 0, SHINES
	beam.Transparency = NumberSequence.new(1)
	left.Parent, right.Parent, beam.Parent = holder, holder, holder
	local strip = { beam = beam, left = left, right = right, isLoose = false }
	resize(strip, size)
	return strip
end

-- Puts a tile there. Its beam runs along the x axis, and is as wide as the y axis of its ends. Roblox lays the top of a
-- picture along the beam, and the hexagon in the picture has a corner at its top.
local function put(strip: Strip, at: CFrame, size: number)
	local half = size / CORNERS
	strip.left.CFrame = at * CFrame.new(-half, 0, 0)
	strip.right.CFrame = at * CFrame.new(half, 0, 0)
end

local function shine(strip: Strip, shows: number, bright: number)
	strip.beam.Transparency = NumberSequence.new(1 - shows * (1 - CLEAR))
	strip.beam.Brightness = PlayerSettings.flash(bright)
end

local function scaled(at: CFrame, radius: number): CFrame
	return at.Rotation + at.Position * radius
end

-- The sparks that fly off the bubble when it bursts.
local function sparks(bubble: BasePart, radius: number, isLight: boolean)
	local look, scale = Vfx.pictures.Needle, radius / USUAL
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Shape = Enum.ParticleEmitterShape.Sphere
	emitter.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	emitter.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	emitter.Texture = FxImages.Needle
	emitter.Orientation = Enum.ParticleOrientation.VelocityParallel
	-- Roblox lays the picture sideways along its flight. This turns its top forward.
	emitter.Rotation = NumberRange.new(-90)
	emitter.Color = ColorSequence.new(ICE)
	emitter.LightInfluence, emitter.LightEmission = 0, look.glow
	emitter.Brightness = PlayerSettings.flash(look.bright)
	emitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 14 * scale, 7 * scale),
		NumberSequenceKeypoint.new(1, 7 * scale, 4 * scale),
	})
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.4, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.Lifetime = NumberRange.new(0.5, 1.2)
	emitter.Speed = NumberRange.new(15 * scale, 150 * scale)
	emitter.Drag = 1.6
	emitter.Acceleration = Vector3.new(0, -75 * scale, 0)
	emitter.Parent = bubble
	emitter:Emit(if isLight then LIGHT_SPARKS else SPARKS)
end

-- A small arc on one of the blocks that face the camera.
local function arc(mech: Instance, camera: Camera, scale: number)
	local blocks = mech:GetChildren()
	local nearest: BasePart?, least = nil, math.huge
	for _ = 1, 4 do
		local block = blocks[random:NextInteger(1, math.max(#blocks, 1))]
		if block and block:IsA("BasePart") then
			local away = (block.Position - camera.CFrame.Position).Magnitude
			if away < least then
				nearest, least = block, away
			end
		end
	end
	if nearest then
		Bursts.play("ShieldArc", CFrame.new(nearest.Position), scale, { on = nearest })
	end
end

local function putOut(glow: Glow, i: number)
	local strip = glow.tiles[i].strip
	strip.beam:Destroy()
	strip.left:Destroy()
	strip.right:Destroy()
	glow.tiles[i] = nil
	glow.count -= 1
	shown -= 1
end

local function clear(glow: Glow)
	for i in glow.tiles do
		putOut(glow, i)
	end
end

local function distance(camera: Camera, bubble: BasePart): number
	return (bubble.Position - camera.CFrame.Position).Magnitude
end

-- Whether `count` more tiles may show on `bubble`. The tiles that hits lit up on bubbles farther away make room for them.
local function hasRoom(camera: Camera, bubble: BasePart, count: number): boolean
	local most = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then MOST_ON_PHONES else MOST
	local own = distance(camera, bubble)
	while shown + count > most do
		local farthest: BasePart?, away = nil, own
		for other in glows do
			local its = distance(camera, other)
			if other ~= bubble and its > away then
				farthest, away = other, its
			end
		end
		if not farthest then
			return false
		end
		local glow = glows[farthest]
		clear(glow)
		glows[farthest] = nil
	end
	return true
end

-- Shatters the bubble of a mech and removes it. `hit` is the way from its middle to the last hit, as the bubble sees it.
-- Without one, it breaks from the side of the camera. With `always`, it shows however far away it is.
function Honeycombs.shatter(mech: Instance, bubble: BasePart, hit: Vector3?, always: boolean?)
	local camera = workspace.CurrentCamera
	local isSeen, isLight = Bursts.seen(bubble.Position, always)
	if not camera or not isSeen then
		bubble:Destroy()
		return
	end
	-- With many tiles on the screen it breaks into fewer, and in the end only into sparks.
	local tiles = tilesFor(isLight)
	if not hasRoom(camera, bubble, #tiles) then
		tiles = tilesFor(true)
		if not hasRoom(camera, bubble, #tiles) then
			tiles = {}
		end
	end
	shown += #tiles
	local radius = bubble.Size.X / 2
	local toCamera = bubble.CFrame:PointToObjectSpace(camera.CFrame.Position)
	local from = hit or (if toCamera.Magnitude > 1e-3 then toCamera.Unit else Vector3.yAxis)
	local pieces = Honeycomb.pieces(tiles, from, random)
	local strips: { Strip } = {}
	local down, start, nextArc = Vector3.zero, os.clock(), Honeycomb.BURSTS + ARC_EVERY
	local color, hasBurst = bubble.Color, false
	local connection: RBXScriptConnection
	connection = RunService.PreRender:Connect(function()
		local age = os.clock() - start
		if not hasBurst then
			bubble.Color = color:Lerp(ICE, math.min(age / Honeycomb.BURSTS, 1))
		end
		if not hasBurst and age >= Honeycomb.BURSTS then
			hasBurst = true
			-- Until now the bubble moved along with its mech. Its pieces stay behind. An anchored bubble would hold the
			-- mech, so their joint goes first.
			local joint = bubble:FindFirstChildOfClass("WeldConstraint")
			if joint then
				joint:Destroy()
			end
			bubble.Anchored = true
			bubble.Transparency = 1
			down = bubble.CFrame:VectorToObjectSpace(-Vector3.yAxis)
			sparks(bubble, radius, isLight)
			local way = bubble.CFrame:VectorToWorldSpace(from)
			local floor = Bursts.floor(bubble.Position)
			local places: Bursts.Places = { floor = floor, always = always }
			Bursts.play("ShieldBreak", Bursts.facing(bubble.Position, way), radius / USUAL, places)
		end
		local isOver = age >= ARCS_END
		for i, piece in pieces do
			local shows, bright = Honeycomb.shine(piece, age)
			local strip = strips[i]
			isOver = isOver and age >= piece.free + piece.lasts
			if not strip then
				if shows <= 0 then
					continue
				end
				strip = newStrip(bubble, piece.tile.size * radius, piece.tint)
				put(strip, scaled(Honeycomb.place(piece, age, down), radius), piece.tile.size * radius)
				strips[i] = strip
			end
			shine(strip, shows, bright)
			if age >= piece.free and shows > 0 then
				local size = piece.from.size * piece.size * radius
				if not strip.isLoose then
					strip.isLoose = true
					resize(strip, size)
					strip.beam.Texture = if piece.isShard then FxImages.HexShard else FxImages.Hexagon
				end
				-- For players who asked for less motion, the pieces fade where they are.
				local moment = if GuiService.ReducedMotionEnabled then piece.free else age
				put(strip, scaled(Honeycomb.place(piece, moment, down), radius), size)
			end
		end
		if age >= nextArc and age < ARCS_END and mech:IsDescendantOf(workspace) then
			nextArc = age + ARC_EVERY * (if isLight then 2 else 1)
			arc(mech, camera, radius / USUAL)
		end
		if isOver or not bubble.Parent then
			connection:Disconnect()
			bubble:Destroy()
			shown -= #tiles
		end
	end)
end

local function fade()
	local now = os.clock()
	for bubble, glow in glows do
		if not bubble.Parent then
			shown -= glow.count
			glows[bubble] = nil
			continue
		end
		for i, one in glow.tiles do
			local age = now - one.since
			if age >= IN + HOLDS + OUT then
				putOut(glow, i)
			else
				local shows = math.clamp(age / IN, 0, 1) * math.clamp(1 - (age - IN - HOLDS) / OUT, 0, 1)
				shine(one.strip, shows * one.strength, 1 + math.exp(-math.max(age, 0) / 0.05))
			end
		end
		if glow.count == 0 then
			glows[bubble] = nil
		end
	end
	if fading and not next(glows) then
		fading:Disconnect()
		fading = nil
	end
end

-- Lights up the tiles around a hit. `way` points from the middle of the bubble to it, as the bubble sees it, and `reach`
-- is how far the light runs: 1 is the other side of the bubble. With `always`, it shows however far away it is.
function Honeycombs.touch(bubble: BasePart, way: Vector3, reach: number, always: boolean?)
	local camera = workspace.CurrentCamera
	local isSeen, isLight = Bursts.seen(bubble.Position, always)
	if not camera or not isSeen then
		return
	end
	local radius, now = bubble.Size.X / 2, os.clock()
	local glow = glows[bubble] or { tiles = {}, count = 0, isLight = isLight }
	glows[bubble] = glow
	if glow.isLight ~= isLight then
		-- The camera came closer or went away. The same number is another tile now.
		clear(glow)
		glow.isLight = isLight
	end
	for i, near in Honeycomb.near(tilesFor(isLight), way, reach) do
		local old = glow.tiles[i]
		if old then
			-- It stays on for longer instead of going dark first.
			old.since = math.max(old.since, now - IN)
			old.strength = math.max(old.strength, near.strength)
		elseif hasRoom(camera, bubble, 1) then
			local tile = near.tile
			local strip = newStrip(bubble, tile.size * radius, random:NextNumber(0, 1))
			put(strip, scaled(Honeycomb.lies(tile), radius), tile.size * radius)
			glow.tiles[i] = { strip = strip, since = now + near.far * RUNS, strength = near.strength }
			glow.count += 1
			shown += 1
		end
	end
	if not fading then
		fading = RunService.PreRender:Connect(fade)
	end
end

return Honeycombs
