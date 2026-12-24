--!strict
-- The film of a crate in which the player's own mech uses the part. Justin on 2026-12-24 chose this over the crate that falls
-- through the dome: the crate opens at once, the part clamps onto the mech, and the mech shows what it can do with it.
-- This is the scene for cannons: it shoots the moon apart. Other kinds of parts get scenes of their own.
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateFilm = require(Shared:WaitForChild("CrateFilm"))
local GameSound = require(Shared:WaitForChild("GameSound"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local Sets = require(Shared:WaitForChild("Sets"))
local Cases = require(script.Parent:WaitForChild("CrateModels"))
local CrateDrop = require(script.Parent:WaitForChild("CrateDrop"))
local FilmClouds = require(script.Parent:WaitForChild("FilmClouds"))
local FilmEquip = require(script.Parent:WaitForChild("FilmEquip"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local FilmMechs = require(script.Parent:WaitForChild("FilmMechs"))
local FilmMoon = require(script.Parent:WaitForChild("FilmMoon"))
local FilmPeak = require(script.Parent:WaitForChild("FilmPeak"))
local FilmPictures = require(script.Parent:WaitForChild("FilmPictures"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local CrateAction = {}

local V, CF, turned, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local share, smooth, early, late, over =
	CrateFilm.share, CrateFilm.smooth, CrateFilm.early, CrateFilm.late, CrateFilm.over
local hex = Color3.fromHex
local WHITE, INK = Color3.new(1, 1, 1), hex("0B0714")
local GOLD, FIRE, IVORY = hex("FFC460"), hex("FF5A1E"), hex("FFE6CC")
local HEAVY = FilmKit.font("Montserrat", Enum.FontWeight.Heavy, true)
local BOLD = FilmKit.font("Montserrat", Enum.FontWeight.Bold)
local ACTION = FilmPictures.Action

-- When each shot starts, in seconds.
local CRATE, PART, CLAMP, ALONG, READY, CHARGE, FIRES, HIT, RUIN, POSTER, ENDS =
	0, 1.2, 2.3, 3.4, 4.15, 5.6, 6.55, 7.65, 10.65, 11.6, 14.9
CrateAction.LENGTH = ENDS
-- When the crate bursts, the part touches the mech, and the moon breaks.
local BURSTS, TOUCHES, BREAKS = 0.95, CLAMP + 0.42, HIT + 1.3
-- The light in the cracks of the crate is white first, then has the color of the grade.
local TURNS = 0.45
-- How long the camera is close to the barrel when it fires, and how long before the moon breaks it shows all of the mech again.
local CLOSE, WIDER = 0.4, 0.34
local DARKENS, FLASH = 0.16, 0.035
local SMALLEST_WORDS, LOUD = 13, 1.8
local CRATE_SCALE = 4
-- Where the mech stands while it gets the part, and where it fires.
local WAITS, STANDS = 44, 0
-- When it plants its feet, seen from the start of that shot.
local PLANTS = 0.95
-- How far the shot pushes it back.
local SKIDS = 26
-- The moon: its middle, and its radius in studs.
local MOON, RADIUS = V(165, 670, -1500), 660
-- How fast the painted sky turns, in degrees per second, so its clouds drift like the near ones.
local SKY_TURNS = 0.9
-- Where the shot hits it, in radii from its middle.
local HOLE = Vector2.new(-0.16, 0.08)
-- Where the sun is in each shot, seen from the rock: beside the camera or behind the mech, never flat from the front.
local SUN: { [string]: Vector3 } = {
	crate = V(0.75, 0.5, -0.45),
	part = V(0.6, 0.6, -0.5),
	clamp = V(0.35, 0.6, -0.7),
	ready = V(-0.35, 0.6, 0.6),
	charge = V(0.65, 0.5, 0.55),
	fires = V(0.3, 0.55, -0.78),
	poster = V(-0.8, 0.5, 0.35),
}

-- Whether there is a scene for this part. The others still use `CrateDrop`.
function CrateAction.has(best: string): boolean
	return Parts.jobs[best] == "Cannon"
end

local function build(
	undo: { () -> () },
	name: string,
	camera: Camera,
	id: string,
	best: string
): (ScreenGui, TextLabel, (now: number) -> ())
	local kit = FilmKit.new(name, camera.ViewportSize)
	table.insert(undo, function()
		FilmKit.destroy(kit)
	end)
	local page, wide, high = kit.page, kit.wide, kit.high
	local cover = FilmKit.bar(page, wide / 2, high / 2, wide * 1.2, high * 1.2, INK, 30)
	cover.BackgroundTransparency = 1
	kit.gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local hadControls = GuiService.TouchControlsEnabled
	UserInputService.MouseIconEnabled, GuiService.TouchControlsEnabled = false, false
	table.insert(undo, function()
		UserInputService.MouseIconEnabled, GuiService.TouchControlsEnabled = true, hadControls
	end)
	local function readable(size: number): number
		return math.max(size, SMALLEST_WORDS * wide / camera.ViewportSize.X)
	end
	local began = os.clock()
	while cover.BackgroundTransparency > 0 do
		task.wait()
		cover.BackgroundTransparency = 1 - share(0, DARKENS, os.clock() - began)
	end

	local part = Parts.list[best]
	local grade = part.grade
	local color = Ui.gradeColor(grade)
	local isStill = GuiService.ReducedMotionEnabled
	local isLight = isStill or UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local function many(count: number): number
		return math.ceil(count * (if isLight then 0.4 else 1))
	end

	local own = assert(FilmMechs.own(), "The mech isn't here")
	local suns: { Vector3 } = {}
	for _, from in SUN do
		table.insert(suns, from)
	end
	local peak = FilmPeak.new(isLight, suns)
	table.insert(undo, peak.destroy)
	local at, rotation = peak.at, peak.frame.Rotation
	-- Where the middle of the mech's feet is, and how it is turned from the moon.
	local function stands(x: number, y: number, z: number, turn: number): CFrame
		return CF(at(x, y, z)) * rotation * turned(0, turn, 0)
	end
	local actor = assert(FilmMechs.stage(own, stands(0, 0, WAITS, 0)), "The mech can't be copied")
	table.insert(undo, actor.destroy)
	-- The numbers below are for a mech that is 100 studs tall.
	local tall = math.clamp(actor.height / 100, 0.45, 1.3)
	local held = assert(FilmEquip.put(actor, best, isLight), "The part has no place on the mech")
	table.insert(undo, held.destroy)

	local filter = Instance.new("ColorCorrectionEffect")
	filter.Name = "FilmImpact"
	filter.Parent = Lighting
	table.insert(undo, function()
		filter:Destroy()
	end)

	local done: { [string]: boolean } = {}
	local function once(what: string, isTime: boolean, run: () -> ())
		if isTime and not done[what] then
			done[what] = true
			run()
		end
	end
	local played: { [string]: true } = {}
	local function sound(what: string?, loud: number?)
		if what then
			played[what] = true
			GameSounds.play(what, camera.CFrame.Position, LOUD * (loud or 1))
		end
	end
	local function wash(tint: Color3, clear: number)
		cover.BackgroundColor3 = tint
		cover.BackgroundTransparency = if isStill then math.max(clear, 0.8) else clear
	end
	-- How the light is in this frame: stops brighter, and the share of sunlight.
	local stops, light = 0, 1
	-- A flash as a camera sees it: white for a moment, then the whole picture is far too bright and settles.
	local function flash(since: number, lasts: number, bright: number)
		if since < 0 or since >= lasts then
			return
		end
		if since < FLASH then
			wash(WHITE, 0)
		end
		stops += if isStill then 0 else bright * (1 - share(FLASH, lasts, since)) ^ 2
	end
	-- 0 on an upright phone, up to 1 on a tablet, a sideways phone or a PC.
	local shape = camera.ViewportSize.X / camera.ViewportSize.Y
	local broad = math.clamp((shape - 0.5) / 0.8, 0, 1)
	local function view(from: Vector3, to: Vector3, field: number, roll: number)
		-- An upright phone sees more up and down, so what is beside the middle still fits.
		camera.FieldOfView = field + (1 - broad) * 24
		camera.CFrame = CFrame.lookAt(from, to) * turned(0, 0, rad(roll))
		camera.Focus = CF(to)
	end
	-- How far the camera has moved in a shot. It stands still for players who asked for less motion.
	local function moved(through: number): number
		return if isStill then 0.5 else through
	end
	-- How far something heavy on a spring has swung, `since` seconds after a push: quickly away, back, a little past, and still.
	local function swing(since: number, quick: number, calm: number): number
		return if since <= 0 or isStill then 0 else math.exp(-since * calm) * math.sin(since * quick)
	end
	-- From 0 to 1 like something heavy that has to stop: a little too far, and back.
	local function heaves(since: number, quick: number, calm: number): number
		return if since <= 0 then 0 elseif isStill then 1 else 1 - math.exp(-since * calm) * math.cos(since * quick)
	end
	-- The whole mech moves as one heavy body over its feet: `sinks` studs into its knees, `leans` degrees back and `tips` degrees to
	-- its left. It is never quite still.
	local function sway(sinks: number, leans: number, tips: number, now: number): CFrame
		local breath = if isStill then 0 else 1
		return CF(0, -(sinks + breath * (0.6 + 0.6 * math.sin(now * 1.9))) * tall, 0)
			* turned(
				rad(leans + breath * 0.3 * math.sin(now * 1.3)),
				0,
				rad(tips + breath * 0.45 * math.sin(now * 1.1))
			)
	end
	local function folder(what: string): Folder
		local made = Instance.new("Folder")
		made.Name = what
		made.Parent = kit.folder
		return made
	end
	local world, crateFolder, partFolder = folder("World"), folder("Crate"), folder("Part")

	-- ---------- on the page: lines of speed, and a star of ink
	local function flat(image: string, layer: number): ImageLabel
		local picture = Instance.new("ImageLabel")
		picture.AnchorPoint = Vector2.new(0.5, 0.5)
		picture.BackgroundTransparency = 1
		picture.Image = image
		picture.ImageTransparency = 1
		picture.ZIndex = layer
		picture.Parent = page
		return picture
	end
	-- Where a point of the world is on the page.
	local function onPage(point: Vector3): UDim2
		local spot = camera:WorldToViewportPoint(point)
		return UDim2.fromOffset(spot.X / camera.ViewportSize.X * wide, spot.Y / camera.ViewportSize.Y * high)
	end
	local speed = flat(ACTION.speed, 3)
	local ink = flat(ACTION.burst, 8)
	-- `strong` from 0 to 1. The lines jump to another turn 20 times a second, like drawn ones.
	local function rush(to: Vector3, tint: Color3, strong: number, now: number, size: number)
		if isStill or strong <= 0 then
			return
		end
		speed.Position = onPage(to)
		local long = math.max(wide, high) * size
		speed.Size = UDim2.fromOffset(long, long)
		speed.Rotation = (now * 20 // 1) * 47 % 360
		speed.ImageColor3 = tint
		speed.ImageTransparency = 1 - strong
	end
	local function star(to: Vector3, tint: Color3, size: number, turn: number, clear: number)
		if isStill or clear >= 1 then
			return
		end
		ink.Position = onPage(to)
		ink.Size = UDim2.fromOffset(size, size)
		ink.Rotation = turn
		ink.ImageColor3 = tint
		ink.ImageTransparency = clear
	end

	-- What the camera sees of the mech is measured from the part, so every mech and every place for it works.
	local rest = held.mount
	-- 1 if the part is on the mech's right side, -1 on its left. The camera stands on that side.
	local outer = if rest.Position.X >= 0 then 1 else -1

	-- ---------- the clouds around the rock
	local clouds = FilmClouds.new(world, at, outer, at(MOON.X, MOON.Y, MOON.Z), isLight)
	local mist = FilmKit.air(world, CF(at(0, -150, 0)) * rotation, V(460, 20, 460), {
		image = FilmPictures.dust,
		color = hex("DDB0D6"),
		lasts = NumberRange.new(16, 20),
		speed = NumberRange.new(1, 4),
		from = 130,
		to = 170,
		clear = 0.2,
		spread = 90,
		pull = rotation * V(3 * outer, 0, 0),
		glows = 0,
		isDust = true,
		isSudden = true,
	})
	mist.Shape, mist.ShapeStyle = Enum.ParticleEmitterShape.Cylinder, Enum.ParticleEmitterShapeStyle.Surface
	mist:Emit(many(70))
	-- Sparks that drift through every shot.
	local motes = FilmKit.air(world, CF(at(0, 40, 0)), V(360, 160, 360), {
		image = FilmPictures.glow,
		color = GOLD,
		lasts = NumberRange.new(3, 6),
		speed = NumberRange.new(4, 16),
		from = 1.5,
		to = 0.4,
		clear = 0,
		rate = many(40),
		spread = 40,
		glows = 1,
	})
	motes.Enabled = true

	-- ---------- the moon
	local moon =
		FilmMoon.new(world, FilmKit.facing(at(MOON.X, MOON.Y, MOON.Z), at(0, 60, 0)), RADIUS, HOLE, color, isLight)
	local struck = FilmKit.card(world, FilmPictures.glow, WHITE, 4)
	local struckFlare = FilmKit.card(world, FilmPictures.flare, GOLD, 3)
	-- How far the shot has burned into it, from 0 to 1.
	local cracked = 0

	-- ---------- the shot
	local beams: { { cone: FilmKit.Cone, near: number, far: number, clear: number } } = {}
	for _, one in
		{
			{ image = FilmPictures.glow, color = color, near = 66, far = 280, clear = 0.2, adds = 0 },
			{ image = ACTION.beam, color = FIRE, near = 40, far = 190, clear = 0, adds = 0.1 },
			{ image = ACTION.beam, color = GOLD, near = 22, far = 112, clear = 0, adds = 0.5 },
			{ image = ACTION.beam, color = WHITE, near = 9, far = 50, clear = 0, adds = 1 },
		}
	do
		local cone = FilmKit.cone(world, one.image, 1, one.color, 1)
		if one.image == ACTION.beam then
			cone.beam.TextureMode = Enum.TextureMode.Static
			cone.beam.TextureLength, cone.beam.TextureSpeed = 260, 7
		else
			-- Only the bright middle of the round glow, so it doesn't end before the beam does.
			cone.beam.TextureMode = Enum.TextureMode.Static
			cone.beam.TextureLength = 60000
			cone.beam:SetTextureOffset(0.5)
		end
		cone.beam.Brightness = if one.color == WHITE then 3 else 1.6
		-- Added to a bright sky, every color turns white. So the outer layers cover it instead.
		cone.beam.LightEmission = one.adds
		-- All layers lie in one plane, so without this they would take turns in front.
		cone.beam.ZOffset = #beams * 4
		table.insert(beams, { cone = cone, near = one.near, far = one.far, clear = one.clear })
	end
	-- Rings of heat that run along it.
	local pulses: { FilmKit.Card } = {}
	for index = 1, 7 do
		pulses[index] = FilmKit.card(world, ACTION.shock, if index % 2 == 0 then GOLD else WHITE, 3)
	end
	-- `grown` is how thick it is, from 0 to 1, and `ringed` how big and clear the rings of heat are.
	local function shoot(from: Vector3, to: Vector3, grown: number, thick: number, now: number, ringed: number)
		for order, layer in beams do
			local pulse = 1 + 0.09 * math.sin(now * 70 + order * 2)
			layer.cone.beam.Width0 = layer.near * thick * grown * pulse
			layer.cone.beam.Width1 = layer.far * thick * grown * pulse
			layer.cone.beam.Transparency = NumberSequence.new(if grown > 0.01 then layer.clear else 1)
			layer.cone.aim(from, to)
		end
		local way = CFrame.lookAt(from, to)
		for index, pulse in pulses do
			local runs = (now * 2.4 + index / #pulses) % 1
			local size = (84 + 190 * runs) * thick * grown * ringed
			pulse.set(
				way * CF(0, 0, -1250 * runs ^ 1.4 - 12) * turned(0, 0, index * 2 + now * 3),
				size,
				size,
				if grown > 0.2 then 1 - 0.75 * ringed * (1 - runs) else 1
			)
		end
	end
	local muzzleGlow = FilmKit.card(world, FilmPictures.glow, color:Lerp(FIRE, 0.5), 2.4)
	local muzzleCore = FilmKit.card(world, FilmPictures.glow, WHITE, 4)
	local muzzleFlare = FilmKit.card(world, FilmPictures.flare, IVORY, 3)
	local glint = FilmKit.card(world, ACTION.star, WHITE, 4)
	local rings: { FilmKit.Card } = {}
	for order = 1, 4 do
		table.insert(
			rings,
			FilmKit.card(world, ACTION.shock, if order % 2 == 0 then GOLD else color:Lerp(WHITE, 0.2), 3)
		)
	end
	-- `size` in studs, all from 0 to 1.
	local function glowAt(spot: CFrame, eye: Vector3, size: number, bright: number)
		local facing = FilmKit.facing(spot.Position, eye)
		muzzleGlow.set(facing, size * 2.6, size * 2.6, 1 - 0.8 * bright)
		muzzleCore.set(facing * CF(0, 0, 2), size, size, 1 - bright)
		muzzleFlare.set(facing * CF(0, 0, 4), size * 5, size * 1.7, 1 - 0.9 * bright)
	end
	local lampBox: { Part }, lamps: { PointLight } = {}, {}
	for index = 1, 6 do
		local lamp, box = FilmKit.lamp(world, at(0, 0, 0), WHITE, 0)
		lamps[index], lampBox[index] = lamp, box
	end
	local function lamp(index: number, spot: Vector3, one: Color3, bright: number)
		lampBox[index].Position = spot
		lamps[index].Color, lamps[index].Brightness = one, bright
	end
	-- What flies into the muzzle while it charges.
	local pull = FilmKit.air(world, CFrame.identity, V(90, 90, 90), {
		image = FilmPictures.glow,
		color = GOLD,
		lasts = NumberRange.new(0.35, 0.5),
		speed = NumberRange.new(70, 100),
		from = 2.6,
		to = 0.6,
		clear = 0,
		rate = many(150),
		glows = 1,
		isStreak = true,
	})
	local pullBox = pull.Parent
	pull.Shape, pull.ShapeStyle = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeStyle.Surface
	pull.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
	local sparks, sparkBox = FilmKit.air(world, CFrame.identity, V(6, 2, 6), {
		image = FilmPictures.glow,
		color = GOLD,
		lasts = NumberRange.new(0.25, 0.8),
		speed = NumberRange.new(60, 260),
		from = 2.6,
		to = 0.4,
		clear = 0,
		spread = 180,
		drag = 2,
		pull = V(0, -120, 0),
		glows = 1,
		isStreak = true,
		isSudden = true,
	})
	local roll, rollBox = FilmKit.air(world, CFrame.identity, V(60, 6, 60), {
		image = FilmPictures.dusts,
		color = hex("F0C6C0"),
		lasts = NumberRange.new(0.9, 1.7),
		speed = NumberRange.new(90, 210),
		from = 30,
		to = 84,
		clear = 0.2,
		drag = 2.6,
		glows = 0.1,
		isRing = true,
		isMoving = true,
		isSudden = true,
	})
	-- What rises out of the hot barrel, and out of the part's back.
	local hot: { ParticleEmitter }, hotBox: { Part } = {}, {}
	for order = 1, 2 do
		hot[order], hotBox[order] =
			FilmKit.air(world, CFrame.identity, if order == 1 then V(5, 1, 5) else V(16, 1, 16), {
				image = FilmPictures.dusts,
				-- Darker than the clouds, or it would look like one of them.
				color = hex("85798C"),
				lasts = NumberRange.new(0.8, 1.5),
				speed = if order == 1 then NumberRange.new(10, 26) else NumberRange.new(26, 60),
				from = if order == 1 then 5 else 4,
				to = if order == 1 then 17 else 15,
				clear = 0.3,
				rate = many(if order == 1 then 30 else 20),
				spread = 10,
				drag = 0.9,
				pull = V(0, 16, 0),
				glows = 0.1,
				isMoving = true,
			})
	end
	-- Stones that the charge lifts off the ground and draws in, until the shot blows them away.
	local stones: { { rock: BasePart, way: Vector3, far: number, late: number, spin: Vector3 } } = {}
	local stoneFolder = folder("Stones")
	local random = Random.new(3)
	for index = 1, many(34) do
		table.insert(stones, {
			rock = FilmMoon.rock(stoneFolder, index, random:NextNumber(10, 34)),
			way = random:NextUnitVector(),
			far = random:NextNumber(24, 92),
			late = random:NextNumber(0, 0.4),
			spin = random:NextUnitVector() * random:NextNumber(1, 4),
		})
	end
	-- `through` the charge from 0 to 1, and `blown` seconds since the shot.
	local function lift(around: Vector3, through: number, blown: number, now: number)
		for _, stone in stones do
			local rises = share(stone.late, 1, through)
			local spot = around
				+ stone.way * (stone.far * (1 - 0.5 * late(rises)) + 460 * blown)
				+ V(0, -75 * (1 - early(rises)), 0)
			local turns = stone.spin * (now + 6 * blown)
			stone.rock.CFrame = CF(spot) * turned(turns.X, turns.Y, turns.Z)
		end
	end
	-- What its feet kick up.
	local kicks, kickBox = FilmKit.air(world, CFrame.identity, V(56, 2, 30), {
		image = FilmPictures.dusts,
		color = hex("F0C6C0"),
		lasts = NumberRange.new(0.6, 1.2),
		speed = NumberRange.new(14, 70),
		from = 18,
		to = 52,
		clear = 0.15,
		spread = 70,
		drag = 2.5,
		glows = 0.1,
		isMoving = true,
		isSudden = true,
	})
	local function stomp(frame: CFrame, count: number)
		kickBox.CFrame = frame * CF(0, 4, 0)
		kicks:Emit(many(count))
	end
	-- The wind of the breaking moon.
	local gust, gustBox = FilmKit.air(world, CFrame.identity, V(420, 2, 220), {
		image = FilmPictures.glow,
		color = hex("FFD9A8"),
		lasts = NumberRange.new(0.35, 0.6),
		speed = NumberRange.new(700, 1300),
		from = 7,
		to = 2,
		clear = 0.1,
		spread = 6,
		glows = 1,
		isStreak = true,
		isSudden = true,
	})
	gust.Squash = NumberSequence.new(3)

	-- ---------- the crate and the part above it
	local crate, lid = Cases.create(id)
	local crackParts: { BasePart } = {}
	for _, piece in crate:GetDescendants() do
		if piece:IsA("BasePart") and piece.Name == "Cracks" then
			table.insert(crackParts, piece)
		end
	end
	crate:ScaleTo(CRATE_SCALE)
	crate.Parent = crateFolder
	local crateGlow = FilmKit.card(crateFolder, FilmPictures.glow, WHITE, 2)
	local crateRays = FilmKit.card(crateFolder, FilmPictures.rays, WHITE, 2)
	local column = FilmKit.cone(crateFolder, ACTION.beam, 40, WHITE, 1)
	local shows = FilmKit.part(best, CFrame.identity, isLight)
	table.insert(undo, function()
		shows.model:Destroy()
	end)
	shows.model.Parent = partFolder
	local reach = shows.size.Magnitude
	local isLong = shows.size.Z > shows.size.X * 1.2
	local partGlow = FilmKit.card(partFolder, FilmPictures.glow, color, 1.6)
	local partRays: { FilmKit.Card } = {}
	for _, one in { color, GOLD } do
		table.insert(partRays, FilmKit.card(partFolder, FilmPictures.rays, one, 1.8))
	end
	local partWave = FilmKit.card(partFolder, ACTION.shock, WHITE, 2.6)

	-- ---------- the words
	local title = Instance.new("Frame")
	title.BackgroundTransparency = 1
	title.AnchorPoint = Vector2.new(0.5, 0.5)
	title.Size = UDim2.fromOffset(1400, 460)
	title.Rotation = -5
	title.ZIndex = 10
	title.Visible = false
	title.Parent = page
	local titleScale = Instance.new("UIScale")
	titleScale.Parent = title
	local titleX = if broad > 0.5 then wide - 640 else wide / 2
	local function stroke(x: number, y: number, long: number, tint: Color3, layer: number): ImageLabel
		local picture = Instance.new("ImageLabel")
		picture.AnchorPoint = Vector2.new(0.5, 0.5)
		picture.Position = UDim2.fromOffset(x, y)
		picture.Size = UDim2.fromOffset(long, long / 4)
		-- The painted stroke already rises to the right.
		picture.Rotation = 5
		picture.BackgroundTransparency = 1
		picture.Image = ACTION.slash
		picture.ImageColor3 = tint
		picture.ZIndex = layer
		picture.Parent = title
		return picture
	end
	local shadow = stroke(716, 262, 1420, INK, 10)
	local panel = stroke(700, 246, 1400, color, 11)
	local small = { stroke(700, 98, 760, INK, 12), stroke(700, 394, 980, INK, 10) }
	local set = Sets.of[best]
	local job = string.upper(Parts.jobs[best] or part.kind)
	local center = Enum.TextXAlignment.Center
	local lines = {
		FilmKit.words(title, string.upper(part.name), 700, 246, 132, 1010, HEAVY, WHITE, 14, center),
		FilmKit.words(title, string.upper(Grades.names[grade]), 700, 96, readable(62), 900, HEAVY, color, 14, center),
		FilmKit.words(
			title,
			if set then `{string.upper(set.name)}  /  {job}` else job,
			700,
			392,
			readable(46),
			1000,
			BOLD,
			WHITE,
			14,
			center
		),
	}
	for order, words in lines do
		local edge = Instance.new("UIStroke")
		edge.Color = INK
		edge.Thickness = if order == 1 then 5 else 4
		edge.LineJoinMode = Enum.LineJoinMode.Miter
		edge.Parent = words.label
	end

	-- ---------- the shots
	local tint = WHITE
	local function face(z: number, turn: number): CFrame
		return stands(0, 0, z, turn)
	end
	-- The mech and its new part. Call it once per frame, before the camera. `body` is how it sways over its feet.
	local function pose(frame: CFrame, body: CFrame, aim: Vector3?, back: number, now: number)
		actor.place(frame, body)
		held.aim(aim, back)
		held.play(now)
	end

	local function drawCrate(since: number, now: number)
		local spot = at(10, 0, -34)
		local eye = at(-26 + 10 * moved(since), 8, -132 + 26 * moved(smooth(share(0, 1.2, since))))
		pose(
			face(WAITS, 0),
			sway(4 * swing(since - BURSTS, 12, 5), 3 * swing(since - BURSTS, 9, 4), 0, now),
			nil,
			0,
			now
		)
		-- It shakes harder and harder.
		local shakes = if isStill then 0 else late(share(0.1, BURSTS, since))
		local stand = CF(spot)
			* rotation
			* turned(0, math.pi - 0.3, 0)
			* CF(0, 1.6 * shakes * math.abs(math.sin(now * 34)), 0)
			* turned(0.05 * shakes * math.sin(now * 47), 0, 0.06 * shakes * math.sin(now * 39))
		crate:PivotTo(stand)
		local after = math.max(since - BURSTS, 0)
		local motion = Cases.motion(id, if after > 0 then 1 else 0.07 * shakes)
		lid:PivotTo(
			stand
				* CF(0, 260 * after, -120 * after)
				* CF(motion.Position * CRATE_SCALE)
				* motion.Rotation
				* turned(-9 * after, 0, 3 * after)
		)
		local top = spot + V(0, 34, 0)
		local swells = share(0.1, BURSTS, since) ^ 2
		local bright = if after > 0 then 1 else 0.75 * swells
		crateGlow.picture.ImageColor3, crateRays.picture.ImageColor3 = tint, tint:Lerp(WHITE, 0.35)
		crateGlow.set(FilmKit.facing(top, eye), 190, 190, 1 - 0.75 * bright)
		crateRays.set(FilmKit.facing(top, eye) * turned(0, 0, now * 0.4), 330, 330, 1 - 0.85 * bright)
		column.beam.Color = ColorSequence.new(tint:Lerp(WHITE, 0.3))
		column.beam.Transparency = NumberSequence.new(if after > 0 then 0.1 else 1)
		column.beam.Brightness = 3
		column.aim(top, top + V(0, 900, 0))
		lamp(1, eye + (spot - eye) * 0.45 + V(0, 22, 0), IVORY:Lerp(tint, 0.4), 1.5 + 3 * bright)
		lamp(2, top + V(0, 14, 0), tint, 9 * bright)
		once("rattle", true, function()
			sound("CrateRattle")
		end)
		once("swell", since >= 0.35, function()
			sound(GameSound.crate(grade))
		end)
		once("burst", since >= BURSTS, function()
			sparkBox.CFrame = CF(top)
			sparks:Emit(many(90))
			rollBox.CFrame = CF(spot + V(0, 5, 0))
			roll:Emit(many(12))
		end)
		view(eye, at(4, 33 + 10 * swells, 0), 62 - 8 * swells, 4)
		rush(top, tint:Lerp(WHITE, 0.4), 0.8 * swells, now, 1.5)
		if since >= BURSTS then
			star(top, WHITE, high * (0.9 + 2.6 * after), 20, share(0.05, 0.2, after))
		end
		flash(since - BURSTS, 0.3, 2)
		light = 0.7
		wash(INK, share(0, 0.12, since))
	end

	local function drawPart(since: number, lasts: number, now: number)
		local settles = early(share(0, 0.75, since))
		local spot = at(0, 250 - 30 * (1 - settles), 0)
		local toSky = peak.frame:VectorToWorldSpace(if isLong then V(0.9, 0.34, 0.42) else V(0.4, 0.15, 1)).Unit
		local spin = if isStill then 0 else 2.6 * (1 - settles) - 0.5 * since
		shows.block.CFrame = CFrame.lookAlong(spot, toSky) * turned(0, spin, 0.5 * (1 - settles))
		shows.play(now)
		local away = math.max(reach * 1.02, shows.size.Y * 1.7, reach * 1.25 / math.min(shape, 1.2))
			* (1.35 - 0.35 * settles)
		local eye = spot + (at(0.25, -0.34, 1) - at(0, 0, 0)).Unit * away
		local facing = FilmKit.facing(spot + (spot - eye).Unit * reach, eye)
		partGlow.set(facing, reach * 4, reach * 4, 0.45)
		for order, ray in partRays do
			local wheel = turned(0, 0, now * (if order == 1 then 0.5 else -0.35) + order)
			ray.set(facing * wheel * CF(0, 0, order), reach * 6, reach * 6, 0.34 + 0.2 * order)
		end
		local runs = early(share(0, 0.6, since))
		partWave.set(facing * CF(0, 0, 4), reach * 7 * runs, reach * 7 * runs, runs)
		local toEye = (eye - spot).Unit
		lamp(1, spot + toEye * 30 + V(0, 24, 0), WHITE, 5)
		lamp(2, spot + toEye * 18 + peak.frame.RightVector * -34, hex("FFD2A6"), 5)
		lamp(3, spot - toEye * 24 + V(0, 20, 0), color, 9)
		once("part", true, function()
			sound("Reveal")
			sparkBox.CFrame = CF(spot)
			sparks:Emit(many(60))
		end)
		view(eye, spot, 44, -7 + 3 * moved(since / lasts))
		-- It shoots up through the clouds.
		clouds.fall(eye, spot, if isStill then 0 else since)
		rush(spot, WHITE, 0.75 * (1 - share(0.1, 0.55, since)), now, 1.35)
		flash(since, 0.35, 2.2)
	end

	local function stageWay(way: Vector3): Vector3
		local out = peak.frame:VectorToWorldSpace(way)
		return out
	end
	-- Where the part sits while the mech stands still, so the camera doesn't follow what the body does.
	local function shoulder(frame: CFrame): CFrame
		return frame * actor.above * CF(rest.Position)
	end

	local function drawClamp(since: number, now: number)
		local touches = TOUCHES - CLAMP
		-- It comes from above, faster and faster.
		local comes = share(0, touches, since) ^ 1.8
		local after = math.max(since - touches, 0)
		local frame = face(WAITS, 0)
		-- It offers its shoulder. The part weighs as much as a house, so the whole mech goes down with it and pushes back up.
		local offers = smooth(share(0, touches, since)) * (1 - share(0, 0.12, after))
		local body = sway(
			11 * swing(after, 10, 4),
			-2.5 * swing(after, 8, 4),
			outer * (2 * offers - 14 * swing(after, 8.5, 3.4)),
			now
		)
		held.slide(CF(V(16 * outer, 56, -14) * (1 - comes)) * turned(-0.9 * (1 - comes), 1.3 * (1 - comes), 0))
		pose(frame, body, nil, 0, now)
		local spot = shoulder(frame).Position
		local eye = spot + stageWay(V(reach * 1.05 * outer, -reach * 0.16, -reach * 1.2))
		local to = spot + stageWay(V(-reach * 0.1 * outer, reach * (0.18 + 0.3 * (1 - comes)), 0))
		lamp(1, spot + (eye - spot).Unit * 34 + V(0, 20, 0), IVORY, 4)
		lamp(2, spot + (eye - spot).Unit * 16, GOLD, if since >= touches then 4 * (1 - share(0, 0.35, after)) else 0)
		once("comes", true, function()
			sound("Missile", 0.8)
		end)
		once("touches", since >= touches, function()
			sound("CrateLand")
			sound("PlugIn")
			sound("HeavyHit")
			sparkBox.CFrame = CF(spot)
			sparks:Emit(many(120))
			stomp(frame, 26)
		end)
		-- What shines when it hits stands behind it, so the part stays in view.
		local facing = FilmKit.facing(spot - (eye - spot).Unit * 20, eye)
		if since >= touches then
			local runs = early(share(0, 0.45, after))
			for order = 1, 2 do
				local size = reach * (2.2 + 1.6 * order) * runs
				rings[order].set(facing * CF(0, 0, order), size, size, 0.05 + 0.95 * runs)
			end
			muzzleGlow.set(facing, reach * 3, reach * 3, 0.1 + 0.9 * share(0, 0.4, after))
			muzzleFlare.set(facing * CF(0, 0, 3), reach * 6, reach * 2.4, share(0, 0.35, after))
		end
		-- The camera gives way when it hits.
		local push = if isStill then 0 else 0.14 * early(share(0, 0.2, after))
		light = 0.62
		view(eye + (eye - spot) * push, to, 58, 7 * outer)
		rush(spot, WHITE, if since < touches then 0.9 else 0.9 * (1 - share(0, 0.25, after)), now, 1.3)
		if since >= touches then
			star(spot, WHITE, high * (0.5 + 3 * after), 70, share(0, 0.09, after))
		end
	end

	local function drawAlong(since: number, lasts: number, now: number)
		held.slide(CFrame.identity)
		-- The mech tries out its new arm: up, down, and level.
		local along = face(WAITS, 0)
		local tries = 0.3 * swing(since, 6.5, 2.2)
		pose(
			along,
			sway(1.5 * swing(since, 6, 3), 1.5 * swing(since, 5, 2.5), -outer * 1.5 * swing(since, 6, 3), now),
			along.Position + along.LookVector * 1500 + V(0, rest.Position.Y + actor.above.Position.Y + 1500 * tries, 0),
			0,
			now
		)
		-- Close by, from the back of the part to its front, with the sky behind it.
		local block = held.block.CFrame
		local flies = smooth(share(0, lasts, since)) * 0.8 + 0.2 * share(0, lasts, since)
		local long = held.size.Z
		local side = stageWay(V(outer, 0, 0))
		local spot = block.Position + block.LookVector * long * (-0.3 + 0.76 * flies)
		local eye = spot
			+ side * reach * (0.62 - 0.06 * flies)
			- Vector3.yAxis * reach * (0.04 + 0.12 * flies)
			+ block.LookVector * reach * (0.1 + 0.3 * flies)
		light = 0.42
		lamp(1, spot + side * 26 + V(0, 18, 0), IVORY, 1)
		lamp(2, spot + side * 20 - V(0, 20, 0), color, 4)
		once("along", true, function()
			sound("Turn")
			sound("ThrustStart", 0.7)
		end)
		local tip = held.muzzle()
		glowAt(tip, eye, 16 * flies, 0.8 * share(0.6, 1, flies))
		view(eye, spot, 46, (8 - 12 * flies) * outer)
	end

	-- It stands sideways like a gunslinger, with its new part toward the camera. `left` is how far it still has to walk.
	local SIDEWAYS = -1.2 * outer
	local function sideways(left: number, back: number): CFrame
		return stands(-math.sin(SIDEWAYS) * -left, 0, STANDS + math.cos(SIDEWAYS) * left + back, SIDEWAYS)
	end

	-- Where the camera sees all of the mech, from its feet up, and the moon beside it. It comes a little closer from 0 to 1.
	-- On an upright phone it stands further back and turns to the mech, or the mech would be out of the picture.
	local function overlook(closer: number): (Vector3, Vector3)
		local far = 0.93 * (0.35 + 0.65 * tall) * (1 - 0.14 * closer) * (1.3 - 0.3 * broad)
		local eye = at(150 * far * outer, 72 * far, 190 * far)
		return eye, eye + stageWay(V(-(95 - 35 * broad) * outer, 32, -200))
	end

	-- A point far in front of the mech. `rises` is how steep the barrel looks up.
	local function inFront(frame: CFrame, rises: number): Vector3
		return frame.Position + frame.LookVector * 1500 + V(0, actor.height * 0.95 + 1500 * rises, 0)
	end

	local function drawReady(since: number, lasts: number, now: number)
		-- Its last heavy steps to the edge. It plants its feet, sinks into its knees, and the barrel goes up to the moon.
		local walked = share(0, PLANTS, since)
		local frame = sideways(0.95 * (WAITS - STANDS) * (1 - walked), 0)
		local planted = since - PLANTS
		local lifts = heaves(since - PLANTS + 0.22, 8, 5)
		pose(
			frame,
			sway(6 * heaves(planted, 9, 5), -4 * swing(planted, 8, 4), -outer * 2 * swing(planted, 7, 4), now),
			inFront(frame, -0.14 + 0.62 * lifts),
			0,
			now
		)
		local drift = moved(since / lasts)
		local eye, to = overlook(0.5 * drift)
		for step = 0, 2 do
			once(`step{step}`, since >= PLANTS * step / 2 - 0.02, function()
				sound("Step", if step == 2 then 1.4 else 1)
				stomp(frame, if step == 2 then 34 else 12)
			end)
		end
		once("aims", since >= PLANTS - 0.2, function()
			sound("Turn")
		end)
		glowAt(held.muzzle(), eye, 9 * math.min(lifts, 1), 0.7 * math.min(lifts, 1))
		lamp(1, at(outer * 84, 70 * tall, 60), hex("D8CCFF"), 3)
		lamp(2, at(outer * 20, 50 * tall, 84), hex("C8C0FF"), 2.5)
		lamp(3, held.block.Position + (eye - held.block.Position).Unit * 40, IVORY, 2)
		view(eye, to, 62, 3 * outer)
	end

	local aimedFrom: Vector3? = nil
	local function drawCharge(since: number, lasts: number, now: number)
		local through = since / lasts
		-- It digs in, and the barrel goes back and trembles. The camera stays where the barrel was at first.
		local strains = if isStill then 0 else through ^ 2
		pose(
			face(STANDS, 0),
			sway(6 + 3 * smooth(through), -2.5 * smooth(through), 0.35 * strains * math.sin(now * 41), now),
			moon.hole,
			4 * smooth(through) + 0.45 * strains * math.sin(now * 73),
			now
		)
		local tip = held.muzzle()
		aimedFrom = if since < 0.02 or not aimedFrom then tip.Position else aimedFrom
		local seen = aimedFrom or tip.Position
		local drift = moved(smooth(through))
		-- Right in front of the barrel and below it, so it towers over the camera with the sky behind it.
		local ahead = (tip.LookVector * V(1, 0, 1)).Unit
		local eye = seen
			+ ahead * (29 - 8 * drift)
			+ stageWay(V(outer * (14 - 5 * drift), 0, 0))
			- Vector3.yAxis * (15 - 2 * drift)
		local grows = late(share(0, 0.9, through)) * 0.85 + 0.15 * through
		glowAt(tip * CF(0, 0, -1.5), eye, 4 + 18 * grows, 0.3 + 0.7 * grows)
		if pullBox and pullBox:IsA("BasePart") then
			pullBox.CFrame = tip
		end
		pull.Enabled = not isStill and through < 0.86
		for order, ring in rings do
			local runs = (now * 1.7 + order / #rings) % 1
			local size = 78 * (1 - runs) ^ 1.4 + 3
			ring.set(
				tip * CF(0, 0, -2 - 9 * (1 - runs)) * turned(0, math.pi, runs * 3),
				size,
				size,
				if through > 0.88 then 1 else 1 - 0.9 * math.sin(math.pi * runs) * through
			)
		end
		-- Everything goes dark and still, then one sharp glint.
		stops = -1.7 * smooth(share(0.15, 0.95, through))
		light = 1 - 0.45 * through
		local shines = share(0.84, 0.94, through) * (1 - share(0.96, 1, through))
		glint.set(
			FilmKit.facing(tip.Position + (eye - tip.Position).Unit * 6, eye) * turned(0, 0, 0.3),
			90 * shines,
			90 * shines,
			1 - shines
		)
		lamp(1, tip.Position + tip.LookVector * 14, color:Lerp(GOLD, grows), 3 + 6 * grows)
		held.alone(true)
		once("charge", true, function()
			-- No stone rises between the camera and the barrel.
			local toEye = (eye - seen).Unit
			for _, stone in stones do
				local toward = stone.way:Dot(toEye)
				if toward > 0.2 then
					stone.way -= toEye * (2 * toward)
				end
			end
			sound("Fuse")
			sound("Emp", 0.6)
		end)
		lift(seen, through, 0, now)
		view(eye, seen - tip.LookVector * 8 + Vector3.yAxis * 4, 58, (12 - 6 * drift) * outer)
		rush(tip.Position, GOLD, 0.55 * grows, now, 2 - 0.5 * through)
	end

	local function drawFires(since: number, lasts: number, now: number)
		-- The shot throws all of it back. It skids, catches itself, and leans into the push.
		local slides = SKIDS * tall * early(share(0, 0.95, since))
		local pushes = smooth(share(0.35, 0.9, since))
		local rough = if isStill then 0 else math.sin(now * 61) * (1 - share(0.6, 1.1, since))
		local stand = face(STANDS + slides, -outer * 0.16 * swing(since, 7, 3))
		pose(
			stand,
			sway(
				6 + 7 * swing(since - 0.06, 8, 3.4),
				11 * swing(since, 8.5, 3) - 4.5 * pushes + 0.35 * rough,
				-outer * 5 * swing(since, 7, 3),
				now
			),
			moon.hole + V(0, 70 * swing(since, 11, 4), 0),
			12 * math.exp(-since * 3) + 0.5 * rough,
			now
		)
		local tip = held.muzzle()
		kickBox.CFrame = stand * CF(0, 3, -14)
		kicks.Enabled = since < 0.8
		local drift = moved(since / lasts)
		-- From the side: first close to the barrel, then the whole mech, with the shot across the picture.
		local isClose = since < CLOSE
		local eye = if isClose
			then shoulder(face(STANDS, 0)).Position + tip.LookVector * held.size.Z * 0.5 + stageWay(
				V(outer * (58 - 5 * drift), -12, -10)
			)
			else at(outer * (math.abs(rest.Position.X) + 122 - 10 * drift), 44, -112 - 12 * drift)
		local grown = early(share(0, 0.1, since))
		shoot(tip.Position, moon.hole, grown, if isClose then 0.8 else 1.1, now, 1)
		glowAt(tip, eye, if isClose then 26 - 6 * share(0, CLOSE, since) else 34, 1)
		for order, ring in rings do
			-- Rings of pressure around the barrel, seen from the side.
			local runs = early(share(0, 0.35 + 0.12 * order, since - 0.03 * order))
			local size = (if isClose then 26 + 18 * order else 70 + 46 * order) * runs
			ring.set(
				tip * CF(0, 0, (if isClose then -7 else -16) * order * (0.4 + runs)),
				size,
				size,
				0.05 + 0.95 * runs
			)
		end
		lamp(1, tip.Position + tip.LookVector * 14 + stageWay(V(outer * 10, 0, 0)), GOLD, 3)
		lamp(2, at(outer * 78, 46, -64), hex("FF9A4A"), 3)
		lift(aimedFrom or tip.Position, 1, since, now)
		once("fires", true, function()
			held.alone(false)
			sound("Railgun")
			sound("Explode")
			sound(GameSound.voice(best, false))
			pull.Enabled = false
			rollBox.CFrame = CF(at(0, 3, STANDS))
			roll:Emit(many(46))
			stomp(stand, 30)
			sparkBox.CFrame = tip
			sparks:Emit(many(110))
		end)
		if isClose then
			local seen = shoulder(face(STANDS, 0)).Position + tip.LookVector * held.size.Z * 0.5
			view(eye, seen + V(0, 2, 0), 58, -7 * outer)
		else
			view(eye, at(outer * 10, 84, -58 - 20 * drift), 64, -5 * outer)
		end
		-- Two drawn pictures of ink, then full light.
		if not isStill and since < 0.075 then
			filter.Saturation, filter.Contrast = -1, 2.4
			star(tip.Position, WHITE, high * 1.6, 0, 0)
		end
		rush(tip.Position, WHITE, 0.7 * (1 - share(0.1, lasts, since)), now, 1.7)
		stops += 0.9 * math.exp(-since * 5)
	end

	local function drawHit(since: number, lasts: number, now: number)
		kicks.Enabled = false
		local breaks = BREAKS - HIT
		local broken = since - breaks
		cracked = share(0.05, breaks, since)
		-- The beam has arrived. It stays, and thins out right before the moon breaks.
		local grown = 1 - smooth(share(breaks - 0.46, breaks - WIDER, since))
		local isWide = since >= breaks - WIDER
		local rough = if isStill then 0 else grown
		if isWide then
			-- The shot is over, and the barrel comes down. Then the burst reaches the mech and rocks all of it.
			grown = 0
			local reached = broken - FilmMoon.ARRIVES
			-- Without the push of the shot it tips forward and catches itself.
			local freed = since - breaks + WIDER
			local frame = sideways(0, (16 + 9 * early(share(0, 0.7, reached))) * tall)
			pose(
				frame,
				sway(
					6 + 5 * swing(reached - 0.04, 6, 2.6) + 4 * swing(freed, 7, 2.6),
					3 * swing(reached, 5, 2.4) - 5 * swing(freed, 6, 2.6),
					-outer * 10 * swing(reached, 5.2, 2.1),
					now
				),
				inFront(frame, 0.36 - 0.14 * heaves(freed, 6, 3.5) + 0.12 * swing(reached, 6, 2.4)),
				0,
				now
			)
			once("reached", reached >= 0, function()
				sound("DomeHit")
				gustBox.CFrame = CF(at(0, 70, -330)) * rotation * turned(math.pi / 2, 0, 0)
				gust:Emit(many(150))
				rollBox.CFrame = CF(at(0, 3, -30))
				roll:Emit(many(46))
				stomp(frame, 30)
			end)
		else
			-- It leans into the push, and all of it trembles with the beam.
			pose(
				face(STANDS + (SKIDS + 5 * since) * tall, 0),
				sway(7, -5 + 0.5 * rough * math.sin(now * 47), 0.5 * rough * math.sin(now * 39), now),
				moon.hole,
				(6 + 0.7 * math.sin(now * 67)) * rough,
				now
			)
		end
		local tip = held.muzzle()
		local drift = moved(since / lasts)
		local gun = shoulder(face(STANDS + SKIDS * tall, 0)).Position
		-- Over the shoulder while it shoots, then all of it.
		local eye, to = overlook(0.5 + 0.5 * drift)
		if not isWide then
			eye = gun + stageWay(V(outer * (30 - 4 * since), 7, 44 - 8 * since))
			to = eye + (at(MOON.X, MOON.Y, MOON.Z) - eye).Unit * 200 + stageWay(V(-outer * 42, -26, 0))
		end
		-- From behind, big rings would hide where the shot hits the moon.
		shoot(tip.Position, moon.hole, grown, 1, now, 0.4)
		if grown > 0.01 then
			glowAt(tip, eye, 26 * grown, grown)
		end
		hotBox[1].Position = tip.Position
		hot[1].Enabled = isWide
		local hit = FilmKit.facing(moon.hole, eye)
		if broken < 0 then
			local shines = 0.9 + 0.1 * math.sin(now * 60)
			struck.set(hit * CF(0, 0, 60), 520 * shines, 520 * shines, 0.15 + 0.6 * (1 - grown))
			struckFlare.set(hit * CF(0, 0, 70), 1500 * shines, 700 * shines, 0.2 + 0.6 * (1 - grown))
		end
		once("hit", true, function()
			sound("HeavyHit")
			sound(GameSound.voice(best, true))
		end)
		once("breaks", broken >= 0, function()
			sound("Explode", 1.2)
			sound("MortarBurst", 1.2)
		end)
		-- The light of the breaking moon on the mech.
		local lit = if broken >= 0 then 0.4 + 0.6 * math.exp(-broken * 1.4) else 0.35 * grown
		lamp(1, at(20, 104, -52), hex("FFB060"), 7 * lit)
		lamp(2, at(-46, 70, -44), hex("FFB060"), 7 * lit)
		lamp(3, at(8, 20, -44), hex("FFB060"), 5 * lit)
		if isWide then
			lamp(4, at(outer * 84, 70 * tall, 64), hex("D8CCFF"), 3)
			lamp(5, at(outer * 20, 50 * tall, 88), hex("C8C0FF"), 2.5)
		else
			light = 0.5
		end
		-- The sky takes on the color of the fire.
		if broken >= 0 then
			filter.TintColor = WHITE:Lerp(hex("FFD2A0"), 0.75 * math.exp(-broken * 0.9))
		end
		-- Quiet and a little darker, right before.
		stops -= 0.9 * smooth(share(breaks - 0.3, breaks, since)) * (if broken < 0 then 1 else 0)
		view(eye, to, if isWide then 62 + 5 * early(share(0, 0.5, broken)) else 58 - 5 * since, 4 * outer)
		rush(moon.hole, GOLD, if broken < 0 then 0 else 0.7 * (1 - share(0, 0.35, broken)), now, 1.9)
		if broken >= 0 then
			star(moon.hole, WHITE, high * (0.8 + 5 * broken), 35, share(0.05, 0.16, broken))
			flash(broken, 0.45, 2.2)
		end
	end

	-- Close to what is left of the moon: its pieces turn and fly past the camera, with fire between them.
	local function drawRuin(since: number, lasts: number, now: number)
		local drift = moved(since / lasts)
		pose(face(-6, math.pi + 0.8 * outer), sway(6, 0, 0, now), nil, 0, now)
		local eye = at((150 - 40 * drift) * outer, 250 - 20 * drift, -260 - 120 * drift)
		filter.TintColor = WHITE:Lerp(hex("FFD2A0"), 0.25)
		once("ruin", true, function()
			sound("Explode", 0.7)
		end)
		view(eye, at(MOON.X - 60 * outer, MOON.Y - 30, MOON.Z), 58 - 4 * drift, -5 * outer)
	end

	local function drawPoster(since: number, now: number)
		-- It turns its back on what is left of the moon and comes to rest, heavily.
		local turns = early(share(0, 0.62, since))
		local frame = face(-6, math.pi + (0.3 + 0.55 * (1 - turns) - 0.05 * swing(since - 0.5, 7, 4)) * outer)
		-- Everything here is measured from where the part ends up, so it fills the picture on a mech of any size.
		local spot = shoulder(face(-6, math.pi + 0.3 * outer)).Position
		local settled = since - 0.5
		once("rests", settled >= 0, function()
			sound("Step", 1.2)
			stomp(frame, 16)
		end)
		-- Close enough that the part fills almost half the width of the picture. It starts on the part and pulls back, and then the
		-- camera keeps gliding around it until the end.
		local pulls = moved(early(share(0, 0.45, since)))
		local glides = moved(share(0, ENDS - POSTER, since))
		local eye = spot
			+ stageWay(
				V(
					(3 + 18 * broad - 14 * (1 - pulls) - 13 * glides) * outer,
					-2 + 8 * (1 - pulls) + 3 * glides,
					30 + (20 - 10 * broad) * pulls - 3 * glides
				)
			)
		-- The barrel comes up, still heavy, and the whole mech rolls its weight from one leg to the other.
		local raises = heaves(since - 0.15, 4.6, 1.7)
		local rolls = if isStill then 0 else math.sin(since * 1.7)
		pose(
			frame,
			-- It bows a little toward the camera, which shows the core behind the armor.
			sway(
				3 + 6 * swing(settled, 7.5, 3.4) + 1.2 * math.abs(rolls),
				-4 - 2 * swing(settled, 6.5, 3) + 0.8 * rolls,
				outer * (2.5 * swing(settled, 6, 3) + 1.5 * rolls),
				now
			),
			-- Sideways to the camera and only a little up, so the light falls on its long side.
			spot + stageWay(V(-outer * 207, -32 + 75 * raises + 6 * rolls, 55)),
			0,
			now
		)
		-- The barrel is still hot. It glows, flickers and smokes, and slowly cools.
		local tip = held.muzzle()
		local gun = held.block.Position
		local cools = math.exp(-since * 0.9)
		local flickers = if isStill then 1 else 1 + 0.12 * math.sin(now * 31) * math.sin(now * 17)
		glowAt(tip, eye, (8 + 12 * cools) * flickers, 0.45 + 0.5 * cools)
		hotBox[1].Position = tip.Position
		hotBox[2].CFrame = held.block.CFrame * CF(0, held.size.Y * 0.3, held.size.Z * 0.2)
		hot[1].Enabled, hot[2].Enabled = true, since < 2.4
		local toEye = (eye - gun).Unit
		-- While the barrel is still low, this lamp stands close to the plates below it and would burn out the white ones.
		lamp(1, gun + toEye * 34 + V(0, 26, 0), IVORY, 1 + 0.5 * smooth(share(0.4, 1.4, since)))
		lamp(2, gun + toEye * 26 - V(0, 26, 0), hex("FFC49A"), 0.9)
		lamp(3, at(30, 60 * tall, 66), hex("DDE4FF"), 1.6)
		-- The fires behind it flicker on its back.
		local burns = if isStill then 1 else 1 + 0.3 * math.sin(now * 13) * math.sin(now * 7.3)
		lamp(4, tip.Position + tip.LookVector * 6, FIRE:Lerp(GOLD, 0.5), 5 * cools * flickers)
		lamp(5, at(40, 112 * tall, -40), FIRE, 6 * burns)
		lamp(6, at(-46, 100 * tall, -40), FIRE, 3 * burns)
		light = 0.62
		held.alone(true)
		once("poster", true, function()
			sound("LevelUp", 2)
			sound("AlertRare", 2)
		end)
		view(
			eye,
			spot
				+ stageWay(
					V((7 - 6 * broad - 10 * (1 - pulls) - 2 * glides) * outer, -20 + 4 * (1 - pulls) - 3 * glides, -40)
				),
			62,
			(3 - 3 * glides) * outer
		)
		-- The words slam in.
		local shown = since - 0.28
		once("title", shown >= 0, function()
			title.Visible = true
			sound("HeavyHit", 1.2)
		end)
		local comes = early(share(0, 0.2, shown))
		title.Position = UDim2.fromOffset(titleX + 900 * (1 - comes), high - 250)
		local fits = if broad > 0.5 then math.min(1, (wide - 380) / 1240) else math.min(1, wide / 1420)
		panel.Size = UDim2.fromOffset(1400 * comes, 350)
		shadow.Size = UDim2.fromOffset(1420 * comes, 355)
		for order, one in small do
			local grows = early(share(0.16, 0.34, shown))
			one.Size = UDim2.fromOffset((if order == 1 then 760 else 980) * grows, if order == 1 then 230 else 220)
		end
		for order, words in lines do
			local lands = share(0.1 + order * 0.07, 0.24 + order * 0.07, shown)
			words.label.TextTransparency = 1 - lands
			words.scale.Scale = words.size * (1 + 0.7 * (1 - over(lands)))
			local edge = words.label:FindFirstChildOfClass("UIStroke")
			if edge then
				edge.Transparency = 1 - lands
			end
		end
		titleScale.Scale = fits
		flash(since, 0.22, 1.2)
		-- The name lands with a short gleam. A second white picture this soon after the cut would hurt the eyes.
		stops += if isStill or shown < 0.12 then 0 else 0.7 * (1 - share(0.12, 0.32, shown)) ^ 2
	end

	local skipWords =
		FilmKit.words(page, "", wide - 92, 46, readable(28), 600, BOLD, WHITE, 12, Enum.TextXAlignment.Right).label
	local edge = Instance.new("UIStroke")
	edge.Color, edge.Thickness, edge.Transparency = INK, 2, 0.3
	edge.Parent = skipWords
	table.insert(undo, function()
		if not done.title then
			for what in played do
				GameSounds.stop(what)
			end
		end
	end)

	type Shot = { at: number, sun: Vector3, draw: (since: number, lasts: number, now: number) -> () }
	local shots: { Shot } = {
		{
			at = CRATE,
			sun = SUN.crate,
			draw = function(since, _, now)
				drawCrate(since, now)
			end,
		},
		{ at = PART, sun = SUN.part, draw = drawPart },
		{
			at = CLAMP,
			sun = SUN.clamp,
			draw = function(since, _, now)
				drawClamp(since, now)
			end,
		},
		{ at = ALONG, sun = SUN.clamp, draw = drawAlong },
		{ at = READY, sun = SUN.ready, draw = drawReady },
		{ at = CHARGE, sun = SUN.charge, draw = drawCharge },
		{ at = FIRES, sun = SUN.fires, draw = drawFires },
		{ at = HIT, sun = SUN.ready, draw = drawHit },
		{ at = RUIN, sun = SUN.ready, draw = drawRuin },
		{
			at = POSTER,
			sun = SUN.poster,
			draw = function(since, _, now)
				drawPoster(since, now)
			end,
		},
	}
	local cards: { FilmKit.Card } = {
		struck,
		struckFlare,
		muzzleGlow,
		muzzleCore,
		muzzleFlare,
		glint,
	}
	for _, group in { rings, pulses } do
		table.move(group, 1, #group, #cards + 1, cards)
	end
	local current = 0
	-- Which way the painted sky turns in this shot, so that it drifts to the same side as the near clouds.
	local turns, starts = 0, 0
	local function draw(now: number)
		local order = 1
		for index, shot in shots do
			if now >= shot.at then
				order = index
			end
		end
		local shot = shots[order]
		if current ~= order then
			current = order
			peak.sun(shot.sun)
			crateFolder.Parent = if order == 1 then kit.folder else nil
			partFolder.Parent = if order == 2 then kit.folder else nil
			stoneFolder.Parent = if shot.at == CHARGE or shot.at == FIRES then kit.folder else nil
			for _, one in hot do
				one.Enabled = false
				one:Clear()
			end
			turns, starts = 0, now
			if order == 1 then
				-- Until it comes flying, the part isn't on the mech.
				held.slide(CF(0, -900, 0))
			end
		end
		-- Each shot only shows what it asks for.
		for _, card in cards do
			card.set(CFrame.identity, 1, 1, 1)
		end
		for _, layer in beams do
			layer.cone.beam.Transparency = NumberSequence.new(1)
		end
		for _, one in lamps do
			one.Brightness = 0
		end
		speed.ImageTransparency, ink.ImageTransparency = 1, 1
		filter.Saturation, filter.Contrast, filter.TintColor = 0, 0, WHITE
		cover.BackgroundTransparency = 1
		stops, light, cracked = 0, 1, 0
		tint = WHITE:Lerp(color, share(TURNS, TURNS + 0.12, now))
		for _, crack in crackParts do
			crack.Color = tint
		end
		local ends = if shots[order + 1] then shots[order + 1].at else ENDS
		shot.draw(now - shot.at, ends - shot.at, now)
		local eye = camera.CFrame.Position
		-- Before that it isn't there yet, so nothing stands behind the new part.
		if now >= READY then
			moon.show(eye, cracked, now - BREAKS, HIT - now)
		end
		if shot.at ~= PART then
			clouds.drift(eye, if isStill then shot.at else now, now - BREAKS)
		end
		if turns == 0 then
			turns = if peak.frame:VectorToObjectSpace(camera.CFrame.LookVector).Z < 0 then -outer else outer
		end
		peak.turn(if isStill then 0 else turns * SKY_TURNS * (now - starts))
		peak.tune(stops, light)
	end

	-- Behind the dark screen everything stands in front of the camera once, so it has loaded when its shot comes.
	shows.block.CFrame = camera.CFrame * CF(0, 0, -90)
	crate:PivotTo(camera.CFrame * CF(0, 0, -120))
	for index, card in cards do
		card.set(camera.CFrame * CF(index, 0, -100), 10, 10, 0.9)
	end
	return kit.gui, skipWords, draw
end

-- `id` is the crate and `best` the ID of the best part inside. The screen turns dark first, and the rest happens behind it.
function CrateAction.build(name: string, camera: Camera, id: string, best: string): CrateDrop.Film
	local undo: { () -> () } = {}
	local function destroy()
		FilmKit.undo(undo)
	end
	local worked, gui, skipWords, draw = pcall(build, undo, name, camera, id, best)
	if not worked then
		destroy()
		error(gui, 0)
	end
	return { gui = gui, skipWords = skipWords, draw = draw, destroy = destroy }
end

return CrateAction
