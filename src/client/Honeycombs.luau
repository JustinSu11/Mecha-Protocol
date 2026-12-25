--!strict
-- Draws the honeycomb of a shield's bubble: a wave of tiles lights up where a shot goes in, and when the shield breaks,
-- all of it glows and shatters. Each tile is a small mesh of glass with a glowing edge. `Shared.Honeycomb` says where the
-- tiles are, how they light up and how they fly.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local FxImages = require(Shared:WaitForChild("FxImages"))
local Honeycomb = require(Shared:WaitForChild("Honeycomb"))
local Vfx = require(Shared:WaitForChild("Vfx"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local EffectMeshes = require(script.Parent:WaitForChild("EffectMeshes"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))

local Honeycombs = {}

-- At most this many tiles show at once, on all mechs together, and on phones. Each one costs time to draw. The bubbles
-- closest to the camera get theirs first.
local MOST, MOST_ON_PHONES = 600, 200
-- One bubble breaks into at most this many tiles, and on phones and far away.
local MOST_FLY, MOST_FLY_LIGHT = 480, 100
-- The color of a tile lies between these three. The hotter it is, the closer it gets to the last one.
local DEEP, AZURE, TEAL = Color3.fromRGB(85, 110, 255), Color3.fromRGB(60, 165, 255), Color3.fromRGB(70, 230, 235)
local HOT = Color3.fromRGB(215, 246, 255)
-- How clear a tile is at its brightest.
local CLEAR = 0.05
-- The tiles lie this far outside the bubble, as a share of its radius, so that they never flicker in its surface.
local OUTSIDE = 1.006
-- How clear the lines between the tiles are when they glow brightest, just before the bubble bursts, and how many seconds
-- they take to go out after that.
local LINES_CLEAR, LINES_OUT = 0.1, 0.07
-- The effects that play along are made for a bubble of this radius, in studs.
local USUAL = 66
-- How many sparks and drops of light fly off a bubble that bursts, and how many on phones and far away.
local SPARKS, DROPS, LIGHT_SPARKS, LIGHT_DROPS = 50, 130, 8, 16
-- Seconds between two arcs on a mech that just lost its shield, and until the last one.
local ARC_EVERY, ARCS_END = 0.1, 1.4
-- A bubble under steady fire shows only its newest hits.
local MOST_HITS = 4

type Hit = { since: number, wave: Honeycomb.Wave }
-- What hits lit up on one bubble. The tiles that show are in `lit`, by their number.
type Glow = { hits: { Hit }, lit: { [number]: MeshPart } }
-- A bubble with such a glow, and how far away it is.
type Near = { bubble: BasePart, away: number }

local tiles = Honeycomb.tiles(Honeycomb.FINE)
local colors: { [Honeycomb.Tile]: Color3 }, lies: { [Honeycomb.Tile]: CFrame } = {}, {}
for _, tile in tiles do
	lies[tile] = Honeycomb.lies(tile)
	colors[tile] = if tile.tint < 0.5 then DEEP:Lerp(AZURE, tile.tint * 2) else AZURE:Lerp(TEAL, tile.tint * 2 - 1)
end
-- Tiles that wait to show again. They stay where they were, all clear.
local spare: { MeshPart } = {}
-- How big the mesh of a tile is, for corners that are 1 stud away from its middle.
local tileSize = Vector3.one
-- How many tiles show on bubbles that hits lit up, and how many belong to bubbles that are breaking.
local lit, breaking = 0, 0
local glows: { [BasePart]: Glow } = {}
local fading: RBXScriptConnection? = nil
local random = Random.new()

local function most(): number
	return if UserInputService.PreferredInput == Enum.PreferredInput.Touch then MOST_ON_PHONES else MOST
end

-- Whether a bubble is close enough to show what happens to it, and whether only a part of it. What counts is how far away
-- its closest side is: the bubble of a huge mech fills the screen from far away.
local function seen(bubble: BasePart, always: boolean?): (boolean, boolean)
	local camera, at = workspace.CurrentCamera, bubble.Position
	if camera then
		local toCamera = camera.CFrame.Position - at
		at += toCamera * math.min(bubble.Size.X / 2 / math.max(toCamera.Magnitude, 1e-3), 1)
	end
	return Bursts.seen(at, always)
end

-- A tile with corners `size` studs from its middle. Nothing while its mesh hasn't loaded.
local function take(size: number): MeshPart?
	local part = table.remove(spare) or EffectMeshes.copy("ShieldTile")
	if not part then
		return nil
	end
	if not part.Parent then
		tileSize = part.Size
		part.Material = Enum.Material.Neon
		part.Anchored = true
		part.Transparency = 1
		part.Parent = workspace
	end
	part.Size = tileSize * size
	return part
end

local function giveBack(part: MeshPart)
	part.Transparency = 1
	table.insert(spare, part)
end

local function paint(part: MeshPart, color: Color3, shows: number, hot: number)
	part.Color = color:Lerp(HOT, PlayerSettings.flash(hot))
	part.Transparency = 1 - shows * (1 - CLEAR)
end

local function scaled(at: CFrame, radius: number): CFrame
	return at.Rotation + at.Position * radius
end

-- What flies off the bubble when it bursts: thin sparks, or round drops that fall.
local function spray(bubble: BasePart, scale: number, puff: Vfx.OwnPuff, count: number)
	local look, isSpark = Vfx.pictures[puff], puff == "Needle"
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Shape = Enum.ParticleEmitterShape.Sphere
	emitter.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	emitter.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	emitter.Texture = FxImages[puff]
	if isSpark then
		emitter.Orientation = Enum.ParticleOrientation.VelocityParallel
		-- Roblox lays the picture sideways along its flight. This turns its top forward.
		emitter.Rotation = NumberRange.new(-90)
	end
	emitter.Color = ColorSequence.new(HOT, AZURE)
	emitter.LightInfluence, emitter.LightEmission = 0, look.glow
	emitter.Brightness = PlayerSettings.flash(look.bright)
	local from, vary = if isSpark then 14 else 4.5, if isSpark then 7 else 3
	emitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, from * scale, vary * scale),
		NumberSequenceKeypoint.new(1, from / 2 * scale, vary / 2 * scale),
	})
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.4, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.Lifetime = NumberRange.new(0.4, 1.3)
	emitter.Speed = NumberRange.new(15 * scale, (if isSpark then 190 else 110) * scale)
	emitter.Drag = 2
	emitter.Acceleration = Vector3.new(0, -75 * scale, 0)
	emitter.Parent = bubble
	emitter:Emit(count)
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
	giveBack(glow.lit[i])
	glow.lit[i] = nil
	lit -= 1
end

local function clear(bubble: BasePart)
	local glow = glows[bubble]
	if glow then
		for i in glow.lit do
			putOut(glow, i)
		end
		glows[bubble] = nil
	end
end

-- Draws what the hits on one bubble light up, with at most `left` tiles. Returns how many it took.
local function light(bubble: BasePart, glow: Glow, left: number, now: number): number
	local shows: { [number]: number }, hot: { [number]: number } = {}, {}
	for k = #glow.hits, 1, -1 do
		local hit = glow.hits[k]
		local age = now - hit.since
		if age >= Honeycomb.WAVE_LASTS then
			table.remove(glow.hits, k)
			continue
		end
		-- With all tiles taken by bubbles that are closer, there is nothing to work out.
		if left > 0 then
			Honeycomb.glow(hit.wave, age, shows, hot)
		end
	end
	for i in glow.lit do
		if not shows[i] then
			putOut(glow, i)
		end
	end
	local radius, count = bubble.Size.X / 2, 0
	local parts: { BasePart }, places: { CFrame } = {}, {}
	for i, share in shows do
		local part = glow.lit[i]
		if count >= left then
			if part then
				putOut(glow, i)
			end
			continue
		end
		if not part then
			local made = take(tiles[i].size * radius)
			if not made then
				break
			end
			part = made
			glow.lit[i] = part
			lit += 1
		end
		count += 1
		paint(part, colors[tiles[i]], share, hot[i])
		table.insert(parts, part)
		table.insert(places, bubble.CFrame * scaled(lies[tiles[i]], radius * OUTSIDE))
	end
	workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
	return count
end

local function fade()
	local camera, now = workspace.CurrentCamera, os.clock()
	local near: { Near } = {}
	for bubble in glows do
		if bubble.Parent and camera then
			table.insert(near, { bubble = bubble, away = (bubble.Position - camera.CFrame.Position).Magnitude })
		else
			clear(bubble)
		end
	end
	table.sort(near, function(a: Near, b: Near): boolean
		return a.away < b.away
	end)
	local left = most() - breaking
	for _, one in near do
		local glow = glows[one.bubble]
		left -= light(one.bubble, glow, left, now)
		if #glow.hits == 0 then
			clear(one.bubble)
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
	if not seen(bubble, always) then
		return
	end
	local glow: Glow = glows[bubble] or { hits = {}, lit = {} }
	glows[bubble] = glow
	table.insert(glow.hits, { since = os.clock(), wave = Honeycomb.wave(tiles, way, reach) })
	if #glow.hits > MOST_HITS then
		table.remove(glow.hits, 1)
	end
	if not fading then
		fading = RunService.PreRender:Connect(fade)
	end
end

-- Shatters the bubble of a mech and removes it. `hit` is the way from its middle to the last hit, as the bubble sees it.
-- Without one, it breaks from the side of the camera. With `always`, it shows however far away it is.
function Honeycombs.shatter(mech: Instance, bubble: BasePart, hit: Vector3?, always: boolean?)
	local camera = workspace.CurrentCamera
	local isSeen, isLight = seen(bubble, always)
	if not camera or not isSeen then
		bubble:Destroy()
		return
	end
	local radius = bubble.Size.X / 2
	local scale = radius / USUAL
	local toCamera = bubble.CFrame:PointToObjectSpace(camera.CFrame.Position)
	local from = hit or (if toCamera.Magnitude > 1e-3 then toCamera.Unit else Vector3.yAxis)
	-- With many tiles on the screen it breaks into fewer. What hits lit up makes room.
	local room = math.min(most() - breaking, if isLight then MOST_FLY_LIGHT else MOST_FLY)
	local pieces = Honeycomb.pieces(tiles, from, random, room)
	local count = 0
	for _, piece in pieces do
		count += #piece.tiles
	end
	breaking += count
	local shown: { [Honeycomb.Tile]: MeshPart } = {}
	local down, start, nextArc = Vector3.zero, os.clock(), Honeycomb.BURSTS + ARC_EVERY
	local color, hasBurst = bubble.Color, false
	local lines = bubble:FindFirstChild("Lines")
	if lines and lines:IsA("BasePart") then
		lines.Material = Enum.Material.Neon
		lines.Transparency = 1
	end
	local connection: RBXScriptConnection
	connection = RunService.PreRender:Connect(function()
		local age = os.clock() - start
		if lines and lines:IsA("BasePart") then
			local fades = math.clamp(1 - (age - Honeycomb.BURSTS) / LINES_OUT, 0, 1)
			local strong = math.min(age / Honeycomb.BURSTS, 1) * fades
			lines.Color = TEAL:Lerp(HOT, strong)
			lines.Transparency = 1 - PlayerSettings.flash(strong * (1 - LINES_CLEAR))
		end
		if not hasBurst then
			bubble.Color = color:Lerp(HOT, math.min(age / Honeycomb.BURSTS, 1))
		end
		if not hasBurst and age >= Honeycomb.BURSTS then
			hasBurst = true
			clear(bubble)
			-- Until now the bubble moved along with its mech. Its pieces stay behind. An anchored bubble would hold the
			-- mech, so their joint goes first.
			local joint = bubble:FindFirstChildOfClass("WeldConstraint")
			if joint then
				joint:Destroy()
			end
			bubble.Anchored = true
			bubble.Transparency = 1
			down = bubble.CFrame:VectorToObjectSpace(-Vector3.yAxis)
			spray(bubble, scale, "Needle", if isLight then LIGHT_SPARKS else SPARKS)
			spray(bubble, scale, "Ember", if isLight then LIGHT_DROPS else DROPS)
			local way = bubble.CFrame:VectorToWorldSpace(from)
			local floor = Bursts.floor(bubble.Position)
			local places: Bursts.Places = { floor = floor, always = always }
			Bursts.play("ShieldBreak", Bursts.facing(bubble.Position, way), scale, places)
		end
		local isOver = age >= ARCS_END
		local parts: { BasePart }, places: { CFrame } = {}, {}
		for _, piece in pieces do
			-- For players who asked for less motion, the pieces fade where they are.
			local moment = if GuiService.ReducedMotionEnabled then math.min(age, piece.free) else age
			local moved = bubble.CFrame * scaled(Honeycomb.moved(piece, moment, down), radius)
			isOver = isOver and age >= piece.free + piece.lasts
			for _, tile in piece.tiles do
				local shows, hot, size = Honeycomb.shine(piece, tile, from, age)
				local part = shown[tile]
				if shows <= 0 then
					if part then
						giveBack(part)
						shown[tile] = nil
					end
					continue
				end
				if not part then
					local made = take(tile.size * radius)
					if not made then
						continue
					end
					part = made
					shown[tile] = part
				end
				if size < 1 then
					part.Size = tileSize * tile.size * radius * size
				end
				paint(part, colors[tile], shows, hot)
				table.insert(parts, part)
				table.insert(places, moved * scaled(lies[tile], radius * OUTSIDE))
			end
		end
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		if age >= nextArc and age < ARCS_END and mech:IsDescendantOf(workspace) then
			nextArc = age + ARC_EVERY * (if isLight then 2 else 1)
			arc(mech, camera, scale)
		end
		if isOver or not bubble.Parent then
			connection:Disconnect()
			for _, part in shown do
				giveBack(part)
			end
			clear(bubble)
			bubble:Destroy()
			breaking -= count
		end
	end)
end

return Honeycombs
