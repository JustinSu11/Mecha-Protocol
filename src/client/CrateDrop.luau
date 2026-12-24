--!strict
-- The pictures of the crate film. Justin on 2026-12-23: the crate falls from the sky and breaks through the arena's dome, pilots take
-- their mechs out to see what happened, and they find the part. The mech in front is the player's own.
-- `Shared.CrateFilm` has the timing, `FilmStage` the place, and `FilmMechs` the mechs.
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateFilm = require(Shared:WaitForChild("CrateFilm"))
local GameSound = require(Shared:WaitForChild("GameSound"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local Sets = require(Shared:WaitForChild("Sets"))
local Cases = require(script.Parent:WaitForChild("CrateModels"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local FilmMechs = require(script.Parent:WaitForChild("FilmMechs"))
local FilmPictures = require(script.Parent:WaitForChild("FilmPictures"))
local FilmStage = require(script.Parent:WaitForChild("FilmStage"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local CrateDrop = {}

local V, CF, turned, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local share, smooth, early, late, over =
	CrateFilm.share, CrateFilm.smooth, CrateFilm.early, CrateFilm.late, CrateFilm.over
local hex = Color3.fromHex
local WHITE, HOT, ICY, MOONLIGHT = Color3.new(1, 1, 1), hex("FFF3DC"), hex("8FD9E6"), hex("A9C4FF")
local AMBER, SMOKE, NIGHT, LAMPS = hex("FFB08A"), hex("4A5478"), hex("04060E"), hex("DCE9FF")
local THIN = FilmKit.font("Montserrat", Enum.FontWeight.Light)
local BOLD = FilmKit.font("Montserrat", Enum.FontWeight.Bold)

-- How big the crate is while it falls and in its crater, next to its size on a pad.
local FALLS, LIES = 4.1, 3
-- When it touches the shield and when it breaks it, as shares of that shot.
local TOUCHES, BREAKS = 0.24, 0.42
-- When the part comes out of the crate, as a share of the outline's shot.
local OUT = 0.28
-- When it hits the ground, as a share of that shot.
local LANDS = 0.3
-- How long the picture takes to turn dark before the film, in seconds.
local DARKENS = 0.16
-- A flash is plain white for this long, in seconds, and then this many stops too bright.
local FLASH, STOPS = 0.035, 3
-- How long the explosion takes to become smoke, in seconds.
local BURNS = 1.2
-- How far the reveal is over when the camera leaves the close-up and shows the whole part. Lower strengths have no close-up.
local CLOSE_UP, CLOSE_FROM = 0.3, 3
-- In pixels on the screen.
local SMALLEST_WORDS = 13
-- How long the sound of a crate swells before its loudest moment, for each strength, in seconds. The part appears at that moment.
local SWELLS = { 0, 0.05, 0.8, 0.6 }
-- How loud the film is next to the same sounds in a fight.
local LOUD = 1.8
-- How far from their places the mechs wait at least while the camera of the impact stands in front of them, in studs.
local BEHIND = 110
-- How fast the mechs walk, in studs per second.
local WALKS = 34
-- Pieces of the shield and of scrap that fly, for the highest strength.
local SHARDS, DEBRIS = 150, 42

export type Film = { gui: ScreenGui, skipWords: TextLabel, draw: (now: number) -> (), destroy: () -> () }
type Draw = (since: number, lasts: number, now: number) -> ()
type Scene = { folder: Folder, draw: Draw }

-- "NULL LANCE" as "N U L L   L A N C E".
local function spaced(text: string): string
	local letters = string.split(string.upper(text), "")
	return table.concat(letters, " ")
end

-- How hot a spark looks, from 0 to 1, in the color of the grade.
local function heat(color: Color3, hot: number): Color3
	return if hot < 0.6 then color:Lerp(AMBER, hot) else AMBER:Lerp(HOT, (hot - 0.6) / 0.4)
end

-- Many small parts that fly from one place, slowed down by the air and pulled down.
type Flier = { from: CFrame, speed: Vector3, spin: Vector3 }
type Swarm = { parts: { BasePart }, fliers: { Flier }, move: (time: number, pull: number) -> () }
local function swarm(): Swarm
	local parts: { BasePart }, fliers: { Flier }, frames: { CFrame } = {}, {}, {}
	return {
		parts = parts,
		fliers = fliers,
		move = function(time: number, pull: number)
			for index, flier in fliers do
				frames[index] = flier.from * turned(flier.spin.X * time, flier.spin.Y * time, flier.spin.Z * time)
					+ flier.speed * time
					- Vector3.yAxis * pull * time * time / 2
			end
			workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
		end,
	}
end

-- The burning air around the crate. `tip` is its front, `way` where it falls and `long` how far the flames reach.
type Comet = (tip: Vector3, way: Vector3, eye: Vector3, long: number, tint: Color3, clear: number, now: number) -> ()
local function comet(parent: Instance): Comet
	local shell = FilmKit.card(parent, FilmPictures.burn, WHITE, 1.5)
	local body = FilmKit.card(parent, FilmPictures.burn, WHITE, 1.5)
	local flows: { FilmKit.Card } = {}
	for _ = 1, 2 do
		table.insert(flows, FilmKit.card(parent, FilmPictures.burn, WHITE, 1.4))
	end
	local glow = FilmKit.card(parent, FilmPictures.glow, WHITE, 1)
	local core = FilmKit.card(parent, FilmPictures.glow, HOT, 1)
	return function(tip, way, eye, long, tint, clear, now)
		local side = way:Cross(eye - tip).Unit
		-- The pictures turn their front to the camera.
		local up = if way:Cross(-side):Dot(eye - tip) < 0 then side else -side
		local back = way:Cross(up)
		local function put(card: FilmKit.Card, reach: number, high: number, forward: number, near: number, fade: number)
			local at = tip + way * (forward - reach * 0.385) + back * near
			card.set(CFrame.fromMatrix(at, way, up, back), reach, reach * high, 1 - (1 - fade) * (1 - clear))
		end
		local shiver = 1 + 0.02 * math.sin(now * 41) + 0.015 * math.sin(now * 67)
		shell.picture.ImageColor3 = tint
		body.picture.ImageColor3 = tint:Lerp(HOT, 0.22)
		put(shell, long * 1.25 * shiver, 0.5, 0, -6, 0.25)
		put(body, long, 0.5 * shiver, 0, 0, 0.12)
		-- Flames that run back along the shell.
		for order, flow in flows do
			local run = (now * 1.9 + order / 2) % 1
			flow.picture.ImageColor3 = HOT:Lerp(tint, run)
			put(flow, long * (0.45 + 0.85 * run), 0.42, 0, 4, 1 - 0.55 * math.sin(math.pi * run))
		end
		glow.picture.ImageColor3 = tint
		glow.set(FilmKit.facing(tip, eye), long * 0.75, long * 0.75, 1 - 0.32 * (1 - clear))
		core.set(FilmKit.facing(tip, eye), long * 0.24, long * 0.24, 1 - 0.5 * (1 - clear))
	end
end

-- `undo` gets what takes everything away again.
local function build(
	undo: { () -> () },
	name: string,
	camera: Camera,
	id: string,
	best: string,
	shots: { CrateFilm.Shot }
): (ScreenGui, TextLabel, (now: number) -> ())
	local kit = FilmKit.new(name, camera.ViewportSize)
	table.insert(undo, function()
		FilmKit.destroy(kit)
	end)
	local page, wide, high = kit.page, kit.wide, kit.high
	-- Covers the picture between two shots.
	local cover = FilmKit.bar(page, wide / 2, high / 2, wide, high, NIGHT, 30)
	cover.BackgroundTransparency = 1
	kit.gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	-- No joystick or jump button over the film on a phone.
	local hadControls = GuiService.TouchControlsEnabled
	UserInputService.MouseIconEnabled, GuiService.TouchControlsEnabled = false, false
	table.insert(undo, function()
		UserInputService.MouseIconEnabled, GuiService.TouchControlsEnabled = true, hadControls
	end)
	-- Small words stay readable on a phone.
	local function readable(size: number): number
		return math.max(size, SMALLEST_WORDS * wide / camera.ViewportSize.X)
	end
	local began = os.clock()
	while cover.BackgroundTransparency > 0 do
		task.wait()
		cover.BackgroundTransparency = 1 - share(0, DARKENS, os.clock() - began)
	end

	local part = Parts.list[best]
	local grade, strength = part.grade, CrateFilm.strength(part.grade)
	local color = Ui.gradeColor(grade)
	-- How much of everything there is.
	local power = 0.4 + 0.15 * strength
	local isStill = GuiService.ReducedMotionEnabled
	local isLight = isStill or UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local function many(count: number): number
		return math.ceil(count * power * (if isLight then 0.4 else 1))
	end
	local random = Random.new()

	-- The mechs, before the camera leaves the hangar.
	local own = FilmMechs.own()
	local sources = FilmMechs.others(2)
	local stage = FilmStage.new(isLight)
	table.insert(undo, stage.destroy)
	local at, stand = stage.at, stage.stand
	local actors: { FilmMechs.Actor } = {}
	if own then
		table.insert(sources, 1, own)
	end
	for order, mech in sources do
		-- Under the ground until their shot.
		local actor = FilmMechs.stage(mech, CF(at(order * 200, -500, 0)))
		if actor then
			table.insert(actors, actor)
			table.insert(undo, actor.destroy)
		end
	end

	local done: { [string]: boolean } = {}
	local function once(what: string, isTime: boolean, run: () -> ())
		if isTime and not done[what] then
			done[what] = true
			run()
		end
	end
	-- Plays a sound right where the camera is.
	local played: { [string]: true } = {}
	local function sound(what: string)
		played[what] = true
		GameSounds.play(what, camera.CFrame.Position, LOUD)
	end
	-- Shows a color over the whole picture. `clear` from 0 to 1.
	local function wash(tint: Color3, clear: number)
		cover.BackgroundColor3 = tint
		cover.BackgroundTransparency = if isStill then math.max(clear, 0.8) else clear
	end
	-- How the light of the place is in this frame: stops brighter, and the share of moonlight.
	local stops, moon = 0, 1
	-- A flash as a camera sees it: white for a moment, then the whole picture is far too bright and settles. No grey veil.
	local function flash(since: number, lasts: number)
		if since < 0 or since >= lasts then
			wash(WHITE, 1)
			return
		end
		wash(WHITE, if since < FLASH then 0 else 1)
		stops = if isStill then 0 else STOPS * (1 - share(FLASH, lasts, since)) ^ 2
	end
	local function view(from: Vector3, to: Vector3, field: number, roll: number)
		camera.FieldOfView = field
		camera.CFrame = CFrame.lookAt(from, to) * turned(0, 0, rad(roll))
		camera.Focus = CF(to)
	end
	-- How far the camera has moved in a shot. It stands still for players who asked for less motion.
	local function moved(through: number): number
		return if isStill then 0.5 else through
	end
	local function folder(what: string): Folder
		local made = Instance.new("Folder")
		made.Name = what
		table.insert(undo, function()
			made:Destroy()
		end)
		return made
	end
	-- 0 on an upright phone, which shows little to the sides, up to 1 on a tablet, a sideways phone or a PC.
	local function broad(): number
		return math.clamp((camera.ViewportSize.X / camera.ViewportSize.Y - 0.5) / 0.8, 0, 1)
	end
	local tint = WHITE

	-- ---------- the crate, once as it falls and once as it lies there
	local cracks: { BasePart } = {}
	local function crate(parent: Instance, scale: number): (Model, Model)
		local model, lid = Cases.create(id)
		for _, piece in model:GetDescendants() do
			if piece:IsA("BasePart") then
				piece.CastShadow = true
				if piece.Name == "Cracks" then
					table.insert(cracks, piece)
				end
			end
		end
		model:ScaleTo(scale)
		model.Parent = parent
		return model, lid
	end
	local falling = folder("Falling")
	local fallen = crate(falling, FALLS)
	local flames = comet(falling)
	local frontLamp, frontAt = FilmKit.lamp(falling, Vector3.zero, WHITE, 7)
	local warmLamp, warmAt = FilmKit.lamp(falling, Vector3.zero, hex("FFC49A"), 9)
	local moonLamp, moonAt = FilmKit.lamp(falling, Vector3.zero, hex("FFD2A6"), 9)
	-- Orange from below, or a yellow crate looks olive in the shade.
	local lowLamp, lowAt = FilmKit.lamp(falling, Vector3.zero, hex("FFA25A"), 14)
	-- `turn` is how the crate is turned. The middle of it is at `middle`.
	local function fall(
		middle: Vector3,
		way: Vector3,
		turn: CFrame,
		eye: Vector3,
		long: number,
		clear: number,
		now: number
	)
		fallen:PivotTo(CF(middle) * turn * CF(0, -5.4 * FALLS, 0) * turned(0, math.pi, 0))
		flames(middle + way * 34, way, eye, long, tint, clear, now)
		local toEye = (eye - middle).Unit
		frontAt.Position = middle + way * 34 + toEye * 26
		-- Left and right of the camera's line, or they shine back from the crate as hard white spots.
		local side = way:Cross(toEye).Unit
		warmAt.Position = middle + toEye * 30 + side * 40
		moonAt.Position = middle + toEye * 30 - side * 40
		lowAt.Position = middle + toEye * 24 - V(0, 32, 0)
		frontLamp.Color = tint
		local isNear = clear < 0.5
		frontLamp.Enabled, warmLamp.Enabled = isNear, isNear
		moonLamp.Enabled, lowLamp.Enabled = isNear, isNear
		GameSounds.keep("Thrust", "CrateFilm", camera.CFrame.Position, LOUD)
	end

	local scenes: { [CrateFilm.Name]: Scene } = {}

	-- ---------- 1. high over the clouds
	if CrateFilm.starts(shots, "Fall") then
		local own1 = folder("Fall")
		local base = stage.frame * CF(0, 20000, 0)
		local way = base:VectorToWorldSpace(V(0.8, -0.56, 0.22)).Unit
		local eye = base.Position
		-- The air rushes past, so everything flies up along the way it fell.
		local wind = CFrame.fromMatrix(eye, way:Cross(Vector3.yAxis).Unit, -way)
		local sparks = FilmKit.air(own1, wind + base:VectorToWorldSpace(V(40, -30, -120)), V(150, 10, 110), {
			image = FilmPictures.glow,
			color = AMBER,
			lasts = NumberRange.new(0.5, 1),
			speed = NumberRange.new(180, 420),
			from = 2.2,
			to = 0.4,
			clear = 0.1,
			rate = many(90),
			spread = 5,
			glows = 1,
			isStreak = true,
		})
		local puffs = FilmKit.air(own1, wind + base:VectorToWorldSpace(V(230, -210, -230)), V(420, 10, 260), {
			image = FilmPictures.dust,
			color = hex("C6D2F2"),
			lasts = NumberRange.new(1.1, 1.6),
			speed = NumberRange.new(380, 560),
			from = 70,
			to = 130,
			clear = 0.55,
			rate = many(16),
			spread = 4,
			glows = 0.3,
			isDust = true,
		})
		sparks.Enabled, puffs.Enabled = true, not isStill
		scenes.Fall = {
			folder = own1,
			draw = function(since: number, lasts: number, now: number)
				local through = since / lasts
				-- It comes in from behind the camera, hangs there, and races off toward the clouds.
				local comes, goes = early(share(0, 0.4, through)), late(share(0.72, 1, through))
				-- On an upright phone it falls through the middle.
				local rest = V((16 + 10 * through) * broad(), -8 - 4 * through, -118)
				local spot = rest + V(-78, 52, 14) * (1 - comes) + V(420, -300, -260) * goes
				local spin = turned(rad(-24 + 26 * through), rad(28 - 46 * through), rad(-26 - 20 * through))
				fall(base * spot, way, base.Rotation * spin, eye, 300, 0, now)
				sparks.Color = ColorSequence.new(heat(tint, 0.5), tint)
				local drift = moved(through)
				view(
					base * V(6 * drift, 5 * drift, 0),
					base * (V(0, 0, -100) + V(60, -44, 0) * smooth(goes)),
					52 - 5 * drift,
					-5 - 3 * drift
				)
				once("fall", true, function()
					sound("MortarFall")
				end)
				-- Into the clouds.
				wash(
					if through < 0.5 then NIGHT else hex("E6EDFF"),
					math.min(share(0, 0.1, through), 1 - share(0.86, 0.97, through))
				)
			end,
		}
	end

	-- ---------- 2. through the dome
	do
		local own2 = folder("Dome")
		local hit = stage.hit
		local inward, up, right = -hit.LookVector, hit.UpVector, hit.RightVector
		local way = (inward * 0.72 - up * 0.42 - right * 0.42).Unit
		local eye = hit.Position + inward * 260 - up * 94 + right * 168
		local shield = FilmKit.card(own2, FilmPictures.shield, ICY, 2)
		local gap = FilmKit.card(own2, FilmPictures.gap, ICY, 2)
		local broken = FilmKit.card(own2, FilmPictures.broken, WHITE, 2.6)
		local ring = FilmKit.card(own2, FilmPictures.ring, ICY, 1.6)
		local flare = FilmKit.card(own2, FilmPictures.flare, HOT, 1.4)
		local shards = swarm()
		for index = 1, many(SHARDS) do
			local a, far = random:NextNumber(0, math.pi * 2), 30 + 150 * random:NextNumber() ^ 0.7
			local out = right * math.cos(a) + up * math.sin(a)
			local size = random:NextNumber(2, 8)
			local shard = FilmKit.block(
				own2,
				V(0.4, size, size * random:NextNumber(0.4, 1.1)),
				CF(hit.Position + out * far),
				if index % 5 < 2 then color:Lerp(WHITE, 0.15) else ICY
			)
			shard.Shape = Enum.PartType.Wedge
			shard.Transparency = 1
			table.insert(shards.parts, shard)
			table.insert(shards.fliers, {
				from = shard.CFrame * turned(a, far, 0),
				speed = out * random:NextNumber(20, 150) + inward * random:NextNumber(40, 330),
				spin = V(random:NextNumber(-6, 6), random:NextNumber(-6, 6), random:NextNumber(-6, 6)),
			})
		end
		local sparks = FilmKit.air(own2, CFrame.fromMatrix(hit.Position, right, inward), V(120, 4, 120), {
			image = FilmPictures.glow,
			color = heat(color, 0.6),
			lasts = NumberRange.new(0.7, 1.5),
			speed = NumberRange.new(120, 420),
			from = 5,
			to = 1,
			clear = 0,
			spread = 48,
			drag = 1.6,
			glows = 1,
			isStreak = true,
			isSudden = true,
		})
		scenes.Dome = {
			folder = own2,
			draw = function(since: number, lasts: number, now: number)
				local through = since / lasts
				local touches, breaks = TOUCHES * lasts, BREAKS * lasts
				local isBroken = since >= breaks
				once("dome", since >= touches, function()
					sound("DomeHit")
				end)
				once("break", isBroken, function()
					sound("ShieldBreak")
					sparks:Emit(many(130))
					for _, shard in shards.parts do
						shard.Transparency = random:NextNumber(0.1, 0.6)
					end
				end)
				local after = math.max(since - breaks, 0)
				-- Fast at first, then the moment stretches, and at the end it shoots past.
				local stretched = 0.62 * (1 - math.exp(-after * 4.5)) + after * 0.22
				local far = if since < touches
					then -1700 * (1 - share(0, touches, since)) ^ 1.6
					elseif not isBroken then 26 * share(touches, breaks, since)
					else 26 + 235 * stretched + 900 * late(share(0.86, 1, through))
				local middle = hit.Position + way * far
				local spin = turned(rad(22 + 30 * through), rad(-26 + 50 * through), rad(20 - 24 * through))
				fall(
					middle,
					way,
					CFrame.lookAlong(Vector3.zero, -(eye - middle).Unit) * spin,
					eye,
					330,
					if since < touches then 0.1 else 0,
					now
				)
				if isBroken then
					shards.move(stretched, 60)
				end

				-- The shield lights up around the hit, cracks, and then has a hole.
				local lit, spread = share(0, 0.1, since - touches), early(share(touches, breaks, since))
				local size = 780 * (0.5 + 0.5 * early(lit))
				shield.set(hit, size, size, if isBroken then 1 else 1 - lit)
				gap.set(hit, 780, 780, if isBroken then 0 else 1)
				broken.picture.ImageColor3 = tint
				local crack = if isBroken then 780 * (0.86 + 0.14 * early(share(0, 0.2, after))) else 90 + 330 * spread
				broken.set(hit * CF(0, 0, 4), crack, crack, if isBroken then 0 else 1 - spread)
				local wave = early(share(0, 0.9, after))
				ring.set(hit * CF(0, 0, 6), 200 + 1500 * wave, 200 + 1500 * wave, if isBroken then 0.1 + wave else 1)
				local glare = if isBroken then 1 - share(0, 0.35, after) else 0.6 * spread
				flare.set(FilmKit.facing(hit.Position + inward * 12, eye), 700, 700, 1 - glare * 0.9)

				local drift = moved(through)
				-- It looks after the crate for a moment, and lets it go.
				local follow = if isStill
					then 0
					else 0.42 * smooth(share(0, 0.5, after)) * (1 - smooth(share(0.84, 1, through)))
				view(
					eye + right * -40 * drift + inward * 30 * drift,
					(hit.Position + inward * 40 - up * 30 - right * 10):Lerp(middle, follow),
					60 - 4 * drift,
					7
				)
				if isBroken then
					flash(after, 0.4)
				elseif scenes.Fall then
					-- Out of the white clouds.
					wash(hex("E6EDFF"), if since < FLASH then 0 else 1)
				else
					wash(NIGHT, share(0, 0.12, since))
				end
			end,
		}
	end

	-- ---------- what stays after the impact: the hole in the dome and the light out of the crater, and smoke
	local crater, after = folder("Crater"), folder("After")
	local holeGap = FilmKit.card(crater, FilmPictures.gap, ICY, 1.6)
	local holeEdge = FilmKit.card(crater, FilmPictures.broken, WHITE, 2.4)
	holeGap.set(stage.hit * CF(0, 0, 4), 1200, 1200, 0.1)
	holeEdge.set(stage.hit * CF(0, 0, 8), 1200, 1200, 0)
	local column = FilmKit.cone(crater, FilmPictures.cone, 260, color, 1)
	column.aim(at(0, -20, 0), at(0, 700, 0))
	local craterGlow = FilmKit.card(crater, FilmPictures.glow, color, 1)
	local craterLamps: { PointLight } = {}
	for index = 1, 12 do
		local a = index * 2.4
		local lamp = FilmKit.lamp(crater, at(math.cos(a) * 34, -6 + (index % 3) * 8, math.sin(a) * 34), color, 0)
		table.insert(craterLamps, lamp)
	end
	local TRAIL = if isLight then 12 else 24
	local trail: { ParticleEmitter } = {}
	for index = 1, TRAIL do
		local down = index / TRAIL
		local wobble = random:NextUnitVector() * 24 * (1 - down * 0.6)
		local puff = FilmKit.air(after, CF(stage.hit.Position:Lerp(at(0, 0, 0), down) + wobble), Vector3.one, {
			image = FilmPictures.dust,
			color = SMOKE:Lerp(color, 0.2 + 0.35 * down),
			lasts = NumberRange.new(16, 20),
			speed = NumberRange.new(1, 5),
			from = 190 - 130 * down,
			to = 300 - 170 * down,
			clear = 0.48,
			spread = 180,
			glows = 0,
			isDust = true,
			isSudden = true,
		})
		table.insert(trail, puff)
	end
	local haze = FilmKit.air(after, CF(at(0, 2, 0)), V(150, 8, 150), {
		image = FilmPictures.dust,
		color = SMOKE:Lerp(color, 0.35),
		lasts = NumberRange.new(4, 6),
		speed = NumberRange.new(2, 8),
		from = 40,
		to = 90,
		clear = 0.7,
		rate = many(5),
		spread = 60,
		glows = 0,
		isDust = true,
	})
	local embers = FilmKit.air(crater, CF(at(0, -10, 0)), V(230, 10, 230), {
		image = FilmPictures.glow,
		color = heat(color, 0.6),
		lasts = NumberRange.new(3, 6),
		speed = NumberRange.new(10, 34),
		from = 1.8,
		to = 0.5,
		clear = 0,
		rate = many(26),
		spread = 30,
		glows = 1,
	})
	-- `glow` is how bright the crater is, and `beam` how bright the light above it, from 0 to 1.
	local function smolder(glow: number, beam: number, eye: Vector3)
		haze.Enabled, embers.Enabled = true, true
		column.beam.Transparency = NumberSequence.new(1 - 0.6 * beam)
		craterGlow.set(FilmKit.facing(at(0, 8, 0), eye), 250, 250, 1 - 0.45 * glow)
		for _, lamp in craterLamps do
			lamp.Brightness = 5 * glow
		end
	end

	-- ---------- the mechs, in the shots after that
	-- Where each one ends up. They look at the crater.
	type Post = { x: number, z: number }
	-- Two searchlights for each mech.
	local crowd = folder("Crowd")
	local searching: { { side: number, cone: FilmKit.Cone, flare: FilmKit.Card, glow: FilmKit.Card } } = {}
	for _ = 1, #actors do
		for _, side in { -1, 1 } do
			table.insert(searching, {
				side = side,
				cone = FilmKit.cone(crowd, FilmPictures.cone, 60, LAMPS, 1),
				flare = FilmKit.card(crowd, FilmPictures.flare, LAMPS, 2),
				glow = FilmKit.card(crowd, FilmPictures.glow, LAMPS, 2),
			})
		end
	end
	-- `left` is how many studs one still has to walk to its place.
	local function frameAt(post: Post, left: number): CFrame
		local turn = math.atan2(post.x, post.z)
		local x, z = post.x + math.sin(turn) * left, post.z + math.cos(turn) * left
		return CF(stand(x, z)) * stage.frame.Rotation * turned(0, turn, 0)
	end
	local chests: { Vector3 } = {}
	-- `lit` tells how bright the searchlights of a mech are, from 0 to 1.
	local function gather(posts: { Post }, left: number, eye: Vector3, lit: (order: number) -> number)
		for order, actor in actors do
			local frame = frameAt(posts[order], left)
			actor.place(frame)
			local bright = lit(order)
			if not chests[order] then
				local box, size = actor.model:GetBoundingBox()
				local middle = frame:PointToObjectSpace(box.Position)
				chests[order] = V(middle.X, actor.height * 0.7, middle.Z - size.Z * 0.33)
			end
			for index = order * 2 - 1, order * 2 do
				local lamp = searching[index]
				local chest = chests[order]
				local from = (frame * CF(chest.X + 13 * lamp.side, chest.Y, chest.Z)).Position
				lamp.cone.aim(from, from + (at(0, 0, 0) - from).Unit * 190)
				lamp.cone.beam.Transparency = NumberSequence.new(1 - 0.35 * bright)
				lamp.flare.set(FilmKit.facing(from, eye), 110, 60, 1 - 0.8 * bright)
				lamp.glow.set(FilmKit.facing(from, eye), 34, 34, 1 - bright)
			end
		end
	end
	local function fully(): number
		return 1
	end
	-- Lights on the mechs in their places. The strong ones are behind and above them, so they stand there as dark giants with bright
	-- edges. `glow` is how much of the crater's light falls on their front. A weak device only lights the first.
	local function lightUp(parent: Instance, posts: { Post }, edge: number, glow: number)
		for order = 1, if isLight then math.min(#actors, 1) else #actors do
			local x, z = posts[order].x, posts[order].z
			local toward = -V(x, 0, z).Unit
			local side = V(toward.Z, 0, -toward.X)
			for _, way in { -1, 1 } do
				for _, up in { 70, 118 } do
					local spot = V(x, 0, z) - toward * 34 + side * way * 52
					FilmKit.lamp(parent, stand(spot.X, spot.Z, up), MOONLIGHT, edge)
				end
			end
			-- High enough to leave the ground dark.
			FilmKit.lamp(parent, stand(x + toward.X * 56, z + toward.Z * 56, 66), color:Lerp(HOT, 0.3), glow)
		end
	end
	-- They come over the ridge behind the camera of the impact. That camera looks along +z, so a positive x is on its left.
	local COMING: { Post } = {
		{ x = 8, z = 238 },
		{ x = -104, z = 306 },
		{ x = 124, z = 314 },
	}
	local walks = 0
	for _, shot in shots do
		if shot.name == "Mechs" then
			walks = shot.lasts * WALKS
		end
	end

	-- ---------- 3. it hits the ground
	do
		local own3 = folder("Impact")
		local glow = FilmKit.card(own3, FilmPictures.glow, color, 1.4)
		local flare = FilmKit.card(own3, FilmPictures.flare, HOT, 1.8)
		local blast = FilmKit.blast(own3, HOT)
		-- The line it drew from the dome to the ground.
		local line = FilmKit.cone(own3, FilmPictures.streak, 90, heat(color, 0.6), 1)
		line.aim(stage.hit.Position, at(0, 0, 0))
		local rings: { FilmKit.Card } = {}
		for _, one in { HOT, color, AMBER } do
			table.insert(rings, FilmKit.card(own3, FilmPictures.ring, one, 2))
		end
		-- A wall of dust that rolls outward.
		local roll = FilmKit.air(own3, CF(at(0, 8, 0)), V(110, 16, 110), {
			image = FilmPictures.dust,
			color = hex("4C4750"):Lerp(color, 0.3),
			lasts = NumberRange.new(1.8, 3.2),
			speed = NumberRange.new(120, 270),
			from = 26,
			to = 84,
			clear = 0.45,
			drag = 2.4,
			glows = 0,
			isRing = true,
			isDust = true,
			isSudden = true,
		})
		local sparks = FilmKit.air(own3, CF(at(0, -6, 0)), V(30, 4, 30), {
			image = FilmPictures.glow,
			color = heat(color, 0.8),
			lasts = NumberRange.new(0.35, 1.5),
			speed = NumberRange.new(280, 760),
			from = 5,
			to = 1,
			clear = 0,
			spread = 62,
			drag = 0.4,
			pull = V(0, -190, 0),
			glows = 1,
			isStreak = true,
			isSudden = true,
		})
		local lamps: { PointLight } = {}
		for index = 1, 10 do
			local a = index / 10 * math.pi * 2
			local lamp = FilmKit.lamp(own3, stand(math.sin(a) * 110, -math.cos(a) * 110, 34), color:Lerp(HOT, 0.55), 0)
			table.insert(lamps, lamp)
		end
		local debris = swarm()
		local yard = ReplicatedStorage:FindFirstChild("FilmYard")
		local scrap = yard and yard:FindFirstChild("Scrap")
		local kinds = if scrap then scrap:GetChildren() else {}
		for index = 1, if #kinds > 0 then many(DEBRIS) else 0 do
			local piece = kinds[index % #kinds + 1]:Clone()
			if piece:IsA("BasePart") then
				piece.Anchored = true
				piece.CanCollide, piece.CanQuery, piece.CanTouch, piece.CastShadow = false, false, false, false
				piece.Size *= random:NextNumber(4, 16) / math.max(piece.Size.X, piece.Size.Y, piece.Size.Z)
				local a = random:NextNumber(0, math.pi * 2)
				local out = stage.frame:VectorToWorldSpace(V(math.sin(a), 0, -math.cos(a)))
				piece.CFrame = CF(at(0, -60, 0))
				piece.Parent = own3
				table.insert(debris.parts, piece)
				table.insert(debris.fliers, {
					from = CF(at(0, -16, 0) + out * random:NextNumber(10, 50)) * turned(a, a * 3, 0),
					speed = out * random:NextNumber(30, 190) + Vector3.yAxis * random:NextNumber(110, 300),
					spin = V(random:NextNumber(-5, 5), random:NextNumber(-5, 5), random:NextNumber(-5, 5)),
				})
			end
		end
		scenes.Impact = {
			folder = own3,
			draw = function(since: number, lasts: number, now: number)
				local through = since / lasts
				local lands = LANDS * lasts
				local drift = moved(through)
				local eye = stand(-44 + 30 * drift, 266 - 22 * drift, 40 + 14 * drift)
				local down = share(0, lands, since) ^ 1.15
				for index, puff in trail do
					once(`trail{index}`, down >= index / TRAIL, function()
						puff:Emit(1)
					end)
				end
				if since < lands then
					local way = (at(0, 0, 0) - stage.hit.Position).Unit
					local middle = stage.hit.Position:Lerp(at(0, 0, 0), down)
					fall(middle, way, turned(now * 3, now * 2, 0), eye, 640, 0, now)
				end
				falling.Parent = if since < lands then kit.folder else nil
				once("impact", since >= lands, function()
					stage.crater()
					sound("Explode")
					sound("CrateLand")
					roll:Emit(many(40))
					sparks:Emit(many(70))
				end)
				local passed = math.max(since - lands, 0)
				local hasHit = since >= lands
				local bright = if hasHit then 1 - smooth(share(0, 0.9, passed)) else 0
				local facing = FilmKit.facing(at(0, 26, 0), eye)
				local grown = early(share(0, 0.25, passed))
				glow.set(facing, 300 + 300 * grown, 300 + 300 * grown, 1 - 0.8 * bright)
				flare.set(facing, 900 * grown, 700 * grown, 1 - bright)
				-- It shoots up, slows down, and stands on the ground of the crater.
				local tall = 170 + 230 * early(share(0, 1, passed)) * (0.7 + 0.3 * power)
				local upright = CFrame.lookAt(at(0, 0, 0), eye * V(1, 0, 1) + V(0, at(0, 0, 0).Y, 0))
					* turned(0, math.pi, 0)
				local age = if hasHit then passed / BURNS else -1
				blast(
					upright * CF(0, tall * (0.5 - FilmKit.BLAST_GROUND) - 6, 0),
					tall,
					age,
					color:Lerp(WHITE, if strength == 1 then 0.6 else 0.2)
				)
				line.beam.Transparency =
					NumberSequence.new(if hasHit then 0.15 + 0.85 * smooth(share(0, 0.7, passed)) else 1)
				for order, ring in rings do
					local wave = early(share(0, 0.5 + 0.2 * order, passed))
					local size = 80 + (420 + 260 * order) * wave
					ring.set(
						CFrame.fromMatrix(at(0, 14 + order * 3, 0), stage.frame.RightVector, stage.frame.LookVector),
						size,
						size,
						if hasHit then 0.1 + 0.9 * wave else 1
					)
				end
				for _, lamp in lamps do
					lamp.Brightness = 0.8 * bright
				end
				if hasHit then
					debris.move(passed, 190)
				end
				smolder(if hasHit then 1 else 0, if hasHit then share(0.2, 0.9, passed) else 0, eye)
				view(eye, at(-4, 100 - 14 * smooth(through), 0), 62 - 3 * drift, -4)
				flash(since - lands, 0.45)
				-- The mechs already stand behind the camera, so their finest models are there when it turns to them.
				gather(COMING, math.max(walks, BEHIND), eye, function(): number
					return 0
				end)
			end,
		}
	end

	-- ---------- 4. the pilots walk out, seen from the edge of the crater
	do
		local own4 = folder("Mechs")
		lightUp(own4, COMING, 4, 0)
		-- A little light on the ground around their feet.
		for order = 1, if isLight then 1 else #actors do
			local lamp = FilmKit.lamp(own4, stand(COMING[order].x, COMING[order].z - 10, 10), MOONLIGHT, 2)
			-- Not up to the body, which stays dark.
			lamp.Range = 30
		end
		-- Lit dust behind them, so their shapes stand out.
		local dawn = FilmKit.card(own4, FilmPictures.glow, MOONLIGHT:Lerp(color, 0.03), 1.5)
		local low = FilmKit.card(own4, FilmPictures.glow, color:Lerp(HOT, 0.6), 1.4)
		local dust = FilmKit.air(own4, CF(stand(0, 490, 24)), V(640, 10, 50), {
			image = FilmPictures.dust,
			color = hex("7C8DB8"):Lerp(color, 0.03),
			lasts = NumberRange.new(4, 6),
			speed = NumberRange.new(4, 14),
			from = 110,
			to = 170,
			clear = 0.55,
			spread = 60,
			glows = 0.35,
			isDust = true,
			isSudden = true,
		})
		-- What a foot throws up.
		local kicked, ground = FilmKit.air(own4, CFrame.identity, V(34, 2, 34), {
			image = FilmPictures.dust,
			color = hex("6F7A94"):Lerp(color, 0.1),
			lasts = NumberRange.new(0.8, 1.5),
			speed = NumberRange.new(24, 70),
			from = 10,
			to = 46,
			clear = 0.5,
			drag = 2.5,
			glows = 0.1,
			isRing = true,
			isDust = true,
			isSudden = true,
		})
		scenes.Mechs = {
			folder = own4,
			draw = function(since: number, lasts: number)
				local through = since / lasts
				local drift = moved(through)
				local eye = stand(-46 + 34 * drift, 92 - 8 * drift, 5 + 11 * smooth(drift))
				once("mist", true, function()
					embers:Clear()
					dust:Emit(many(34))
				end)
				-- One after the other switches on its searchlights.
				gather(COMING, WALKS * (lasts - since), eye, function(order: number): number
					local on = share(0, 0.1, since - 0.35 - 0.22 * (order - 1))
					-- They flare up and settle.
					return on * (0.7 + 0.3 * (1 - share(0.1, 0.5, since - 0.35 - 0.22 * (order - 1))))
				end)
				for step = 0, 5 do
					once(`step{step}`, since >= 0.15 + step * 0.52, function()
						sound("Step")
						if #actors > 0 then
							ground.CFrame = frameAt(COMING[1], WALKS * (lasts - since))
							kicked:Emit(many(16))
						end
					end)
				end
				dawn.set(FilmKit.facing(stand(10, 450, 70), eye), 1500, 640, 0.25)
				low.set(FilmKit.facing(stand(10, 440, 0), eye), 1300, 260, 0.45)
				smolder(0.2, 0, eye)
				-- One close to the camera is a big orange dot.
				embers.Enabled = false
				moon = 0.05
				view(eye, at(0, 70 + 6 * drift, 230), 62 - 4 * drift, 3 - 2 * drift)
				wash(NIGHT, share(0, 0.12, since))
			end,
		}
	end

	-- ---------- the part and its crate in the crater
	local find = folder("Find")
	local lying, lid = crate(find, LIES)
	local lies = CF(at(0, -22, -8)) * stage.frame.Rotation * turned(rad(-9), rad(-20), rad(8))
	lying:PivotTo(lies)
	local function open(share01: number)
		local motion = Cases.motion(id, share01)
		lid:PivotTo(lying:GetPivot() * CF(motion.Position * LIES) * motion.Rotation)
	end
	open(0)
	local shows = FilmKit.part(best, CFrame.identity, isLight)
	table.insert(undo, function()
		shows.model:Destroy()
	end)
	local reach = shows.size.Magnitude
	-- How far away the camera has to be for all of the part: a leg is tall, and an upright phone shows little to the sides.
	local across = Vector3.new(shows.size.X, 0, shows.size.Z).Magnitude
	local fits = across * 1.6 * camera.ViewportSize.Y / camera.ViewportSize.X
	-- The longest side runs across the picture, and it shows its right side.
	local isLong = shows.size.Z > shows.size.X * 1.2
	local black = Instance.new("Highlight")
	black.FillColor, black.FillTransparency, black.OutlineTransparency = Color3.new(), 0, 1
	black.DepthMode = Enum.HighlightDepthMode.Occluded
	black.Adornee = shows.model
	black.Parent = shows.model
	-- What shines on it would show through the black, so it waits for the reveal.
	local waiting: { Beam | ParticleEmitter | Trail | Light | SurfaceGui } = {}
	for _, item in shows.model:GetDescendants() do
		if
			(
				item:IsA("Beam")
				or item:IsA("ParticleEmitter")
				or item:IsA("Trail")
				or item:IsA("Light")
				or item:IsA("SurfaceGui")
			) and item.Enabled
		then
			item.Enabled = false
			table.insert(waiting, item)
		end
	end

	-- ---------- 5. something floats in the smoke
	if CrateFilm.starts(shots, "Outline") then
		local own5 = folder("Outline")
		-- The night behind the mechs, without the arena and the clouds.
		local night = FilmKit.block(own5, V(2400, 2000, 1), CFrame.identity, NIGHT)
		night.CFrame = CF(stand(0, -400)) * stage.frame.Rotation
		local posts: { Post } = {
			{ x = 190, z = -235 },
			{ x = -118, z = -250 },
			{ x = 70, z = -330 },
		}
		lightUp(own5, posts, 2.5, 0)
		-- What shines out of the crate, and its shadows in the crater.
		local shine = FilmKit.lamp(own5, at(3, 4, 6), color:Lerp(HOT, 0.75), 0)
		shine.Shadows = not isLight
		local burst = FilmKit.card(own5, FilmPictures.glow, HOT, 3)
		local glow = FilmKit.card(own5, FilmPictures.glow, color, 1.6)
		local core = FilmKit.card(own5, FilmPictures.glow, HOT, 2.6)
		local rays = FilmKit.card(own5, FilmPictures.rays, color:Lerp(HOT, 0.4), 1.6)
		local flare = FilmKit.card(own5, FilmPictures.flare, HOT, 1.6)
		-- So near that the part fills almost half of the picture.
		local near = math.max(math.clamp(reach * 1.2, 50, 150), shows.size.Y * 1.7, fits)
		local look = if isLong then V(1, 0.16, 0) else V(0.35, 0.06, 1)
		scenes.Outline = {
			folder = own5,
			draw = function(since: number, lasts: number, now: number)
				local through = since / lasts
				local drift = moved(smooth(through))
				local rises = early(share(OUT, 0.85, through))
				-- First the crate that opens, then up with what comes out.
				local eye = stand(-26 + 14 * drift, near + 34 * (1 - drift), 46 - 18 * drift)
				gather(posts, 0, eye, fully)
				once("open", true, function()
					sound("CrateRattle")
				end)
				once("swell", since >= lasts - (SWELLS[strength] or 0), function()
					sound(GameSound.crate(grade))
				end)
				open(0.92 * math.min(over(share(0, 0.4, through)), 1.05))
				-- It is bigger than its crate. So it shows once it is out, behind a burst of light.
				local isOut = through >= OUT
				shows.model.Parent = if isOut then kit.folder else nil
				local where = at(0, 6 + 48 * rises, 0)
				shows.block.CFrame = CFrame.lookAlong(where, stage.frame:VectorToWorldSpace(look).Unit)
					* turned(0, 0.12 * (1 - rises), 0)
				local facing = FilmKit.facing(where - (eye - where).Unit * 24, eye)
				local bright = share(0.02, 0.5, through)
				glow.set(facing, reach * 3.6, reach * 3.6, 1 - 0.4 * bright)
				rays.set(facing * turned(0, 0, now * 0.12), reach * 5.5, reach * 5.5, 1 - 0.4 * bright)
				core.set(facing * CF(0, 0, 2), reach * (1.4 + bright), reach * (1.4 + bright), 1 - bright)
				flare.set(facing * CF(0, 0, 3), reach * 6 * bright, reach * 3 * bright, 1 - 0.8 * bright)
				local bursts = if isOut then 1 - smooth(share(OUT, OUT + 0.3, through)) else 0
				burst.set(FilmKit.facing(where + (eye - where).Unit * 20, eye), reach * 3.2, reach * 3.2, 1 - bursts)
				shine.Brightness = 1.5 + 5 * share(0.05, OUT, through)
				smolder(0.02, 0.1, eye)
				moon = 0.45
				view(eye, at(0, -8 + 60 * smooth(share(0.15, 0.8, through)), 0), 46 - 2 * drift, -2)
				wash(NIGHT, share(0, 0.12, since))
			end,
		}
	end

	-- ---------- 6. there it is
	do
		local own6 = folder("Reveal")
		-- The tip of a blade points up, so it needs more room.
		local isNearer = strength >= CLOSE_FROM and Parts.jobs[best] ~= "Blade"
		local usual = math.clamp(reach * (if isNearer then 1.05 else 1.2), 24, 130)
		-- The words take the lower third, so a tall part has to fit above them.
		local far = math.max(usual, shows.size.Y * 1.85, fits)
		local size = far / 62
		-- High above the arena, so none of its ground is in the picture.
		local aloft = 460
		local rest = V(3 * size * broad(), aloft, 0)
		local look = if isLong then V(1, 0.2, 0.5) else V(0.5, 0.08, 1)
		-- The camera flies along the part first, close by, and then shows all of it.
		local takes = shots[#shots].lasts
		local close = if strength >= CLOSE_FROM and not isStill then takes * CLOSE_UP else 0
		local along = stage.frame:VectorToWorldSpace(if isLong then look else Vector3.xAxis).Unit
		local toEye = along:Cross(Vector3.yAxis).Unit
		if toEye:Dot(at(0, 0, 1) - at(0, 0, 0)) < 0 then
			toEye = -toEye
		end
		local long = if isLong then shows.size.Z else shows.size.X
		local focus = Instance.new("DepthOfFieldEffect")
		focus.NearIntensity, focus.FarIntensity = 0, 0.5
		focus.Enabled = false
		focus.Parent = Lighting
		table.insert(undo, function()
			focus:Destroy()
		end)

		-- It hides the arena behind the part.
		local night = FilmKit.block(own6, V(2000, 2000, 1), CFrame.identity, NIGHT)
		local glow = FilmKit.card(own6, FilmPictures.glow, color, 1)
		local rays: { FilmKit.Card } = {}
		for _, one in { color, color:Lerp(HOT, 0.45) } do
			table.insert(rays, FilmKit.card(own6, FilmPictures.rays, one, 1.3))
		end
		local wave = FilmKit.card(own6, FilmPictures.ring, HOT, 2)
		local glint = FilmKit.card(own6, FilmPictures.flare, HOT, 1.8)
		local function lampBeside(x: number, y: number, z: number, one: Color3, bright: number)
			local spot = rest + V(x, y, z) * math.min(usual / 62, 1.4)
			FilmKit.lamp(own6, at(spot.X, spot.Y, spot.Z), one, bright)
		end
		lampBeside(20, 26, 30, hex("F2F4FF"), 4)
		lampBeside(-18, 10, 30, hex("B9C8FF"), 3)
		lampBeside(24, 16, -28, hex("FFC9A8"), 9)
		lampBeside(-26, 12, -30, color, 8)
		lampBeside(6, -26, 8, color, 5)
		-- A tall part is dark at its ends without these.
		if shows.size.Y > 30 then
			lampBeside(10, 20, 24, hex("F2F4FF"), 5)
			lampBeside(-10, -18, 24, hex("F2F4FF"), 5)
		end
		-- Embers that hang all around the part, and mist on the ground.
		local motes = FilmKit.air(own6, CF(at(0, aloft + 2, -30)), V(200, 120, 90), {
			image = FilmPictures.glow,
			color = heat(color, 0.7),
			lasts = NumberRange.new(3, 6),
			speed = NumberRange.new(3, 14),
			from = 1.5,
			to = 0.4,
			clear = 0,
			rate = many(24),
			spread = 40,
			glows = 1,
		})
		local mist = FilmKit.air(own6, CF(at(0, aloft - 70, -90)), V(260, 4, 160), {
			image = FilmPictures.dust,
			color = hex("2A3050"):Lerp(color, 0.18),
			lasts = NumberRange.new(5, 7),
			speed = NumberRange.new(2, 8),
			from = 60,
			to = 90,
			clear = 0.72,
			spread = 80,
			glows = 0,
			isDust = true,
			isSudden = true,
		})

		-- The words.
		local title = Instance.new("Frame")
		title.BackgroundTransparency = 1
		title.Size = UDim2.fromScale(1, 1)
		title.ZIndex = 2
		title.Visible = false
		title.Parent = page
		-- Wider and lower than the page, or it ends in a hard line on a phone with a notch.
		local shade = FilmKit.bar(title, wide / 2, high - 130, wide * 1.4, 660, NIGHT, 2)
		local fade = Instance.new("UIGradient")
		fade.Rotation = 90
		fade.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.31, 0.35),
			NumberSequenceKeypoint.new(0.7, 0),
			NumberSequenceKeypoint.new(1, 0),
		})
		fade.Parent = shade
		local line = Instance.new("ImageLabel")
		line.AnchorPoint = Vector2.new(0.5, 0.5)
		line.Position = UDim2.fromOffset(wide / 2, high - 112)
		line.BackgroundTransparency = 1
		line.Image = FilmPictures.flare
		line.ImageColor3 = color:Lerp(WHITE, 0.35)
		line.ZIndex = 3
		line.Parent = title
		local set = Sets.of[best]
		local center = Enum.TextXAlignment.Center
		local middle, most = wide / 2, wide * 0.86
		local kind = string.upper(if set then set.name else Parts.jobs[best] or part.kind)
		local lines = {
			FilmKit.words(
				title,
				spaced(Grades.names[grade]),
				middle,
				high - 272,
				readable(42),
				most,
				BOLD,
				color,
				4,
				center
			),
			FilmKit.words(title, spaced(part.name), middle, high - 182, 104, most, THIN, WHITE, 4, center),
			FilmKit.words(title, kind, middle, high - 60, readable(28), most, BOLD, hex("CDD6F2"), 4, center),
		}
		scenes.Reveal = {
			folder = own6,
			draw = function(since: number, _: number, now: number)
				once("reveal", true, function()
					black:Destroy()
					for _, item in waiting do
						item.Enabled = true
					end
					open(0.92)
					motes:Emit(many(70))
					motes.Enabled = true
					mist:Emit(many(18))
					focus.Enabled = true
					-- No mechs that draw the eye away from it now.
					for order, actor in actors do
						actor.place(CF(at(order * 200, -500, 0)))
					end
					-- The sound of the crate has its loudest moment here. Without an outline before it, it starts here.
					if not CrateFilm.starts(shots, "Outline") then
						sound(GameSound.crate(grade))
					end
				end)
				local shown = since - close
				once("title", shown >= 0, function()
					title.Visible = true
					sound("Reveal")
					if strength > 1 then
						sound("LevelUp")
					end
					local voice = GameSound.voice(best, false)
					if voice then
						sound(voice)
					end
				end)
				local settled = if close > 0 then 1 else early(share(0, 0.8, since))
				local sway = if isStill then 0 else math.sin(since * 0.9)
				-- It keeps turning slowly until the end.
				local spin = if isStill then 0 else 0.14 - 0.11 * math.max(shown, 0)
				local lift = rest + V(0, sway * 0.7 * size - 9 * size * (1 - settled), 0)
				local spot = at(lift.X, lift.Y, lift.Z)
				shows.block.CFrame = CFrame.lookAlong(spot, stage.frame:VectorToWorldSpace(look).Unit)
					* turned(sway * 0.03, spin + 0.5 * (1 - settled), 0)
				shows.play(now)

				-- The whole part, slowly passed by.
				local orbit = if isStill then 0 else -0.16 + 0.22 * settled + math.max(shown, 0) * 0.03
				local away = far * (if isStill then 1 else 1.22 - 0.22 * settled - math.max(shown, 0) * 0.012)
				local eye = at(math.sin(orbit) * away, aloft - 10 * size, math.cos(orbit) * away)
				-- Above the words, but on an upright phone not up in the corner with the buttons.
				local to = at(0, aloft - 8 * size * broad(), 0)
				local field, roll = 50, 0
				if shown < 0.6 and close > 0 then
					local flown = smooth(share(0, close, since)) * 0.92 + 0.08 * share(0, close, since)
					local leaves = smooth(share(0, 0.6, shown))
					local near = spot + along * long * (0.4 - 0.52 * flown)
					local from = near
						+ toEye * reach * (0.36 + 0.05 * flown)
						+ along * reach * 0.2 * (1 - flown)
						+ Vector3.yAxis * reach * (0.16 - 0.14 * flown)
					eye = from:Lerp(eye, leaves)
					to = near:Lerp(to, leaves)
					field, roll = 40 + 10 * leaves, (9 - 5 * flown) * (1 - leaves)
				end
				focus.FocusDistance = (eye - spot).Magnitude
				focus.InFocusRadius = reach * 0.8

				local behind = spot + (spot - eye).Unit * 30 * size
				local facing = FilmKit.facing(behind, eye)
				local rich = 0.2 + 0.04 * strength
				local lit = if close > 0 then 0.5 + 0.5 * smooth(share(0, 0.5, shown)) else settled
				-- Darkness behind the light, so the part stands out.
				night.CFrame = facing * CF(0, 0, -30 * size)
				glow.set(facing, 190 * size, 190 * size, 1 - rich * lit)
				for order, ray in rays do
					local wheel = turned(0, 0, now * (if order == 1 then 0.07 else -0.11) + order)
					local wider = (280 + 50 * order) * size * (0.6 + 0.4 * lit)
					ray.set(facing * wheel, wider, wider, 1 - rich * 0.95 * lit)
				end
				local grown = early(share(0, 0.8, math.max(shown, 0)))
				wave.set(facing, 480 * size * grown, 480 * size * grown, if shown < 0 then 1 else 0.1 + 0.9 * grown)
				local shine = if shown < 0 then 0 else 1 - smooth(share(0, 0.7, shown))
				glint.set(
					FilmKit.facing(spot + (eye - spot).Unit * reach * 0.4, eye),
					150 * size,
					110 * size,
					1 - shine
				)
				view(eye, to, field, roll)

				line.Size = UDim2.fromOffset(1500 * early(share(0.15, 0.6, shown)), 300)
				line.ImageTransparency = 0.2
				for order, words in lines do
					local comes = early(share(0.12 + order * 0.1, 0.5 + order * 0.1, shown))
					words.label.TextTransparency = 1 - comes
					words.scale.Scale = words.size * (1.12 - 0.12 * comes)
				end
				shade.BackgroundTransparency = 1 - smooth(share(0.15, 0.6, shown))
				moon = 0.6
				if shown >= 0 and close > 0 then
					flash(shown, 0.45)
				else
					flash(since, 0.4)
				end
			end,
		}
	end

	local skipWords =
		FilmKit.words(page, "", wide - 92, 46, readable(28), 600, BOLD, WHITE, 12, Enum.TextXAlignment.Right).label
	local edge = Instance.new("UIStroke")
	edge.Color, edge.Thickness, edge.Transparency = NIGHT, 2, 0.3
	edge.Parent = skipWords
	table.insert(undo, function()
		-- A player who skips doesn't hear the rest.
		if not done.title then
			for what in played do
				GameSounds.stop(what)
			end
		end
	end)
	stage.sky(if scenes.Fall then "High" else "Night")

	-- ---------- every frame
	-- What stands in the world in each shot, besides its own things.
	local uses: { [CrateFilm.Name]: { Folder } } = {
		Fall = { falling },
		Dome = { falling },
		Impact = { crater, after },
		Mechs = { crater, after, crowd },
		Outline = { crater, crowd, find },
		-- Without the smoke, so the part stands clear against the sky.
		Reveal = {},
	}
	local current: CrateFilm.Name? = nil
	local function draw(now: number)
		local shot, since = CrateFilm.at(shots, now)
		local scene = scenes[shot.name]
		if current ~= shot.name then
			current = shot.name
			if shot.name ~= "Fall" then
				stage.sky("Night")
			end
			-- Up close they would lie over the shield.
			stage.ribs(shot.name ~= "Dome")
			for _, other in scenes do
				other.folder.Parent = if other == scene then kit.folder else nil
			end
			for _, each in { falling, crater, after, crowd, find } do
				each.Parent = if table.find(uses[shot.name], each) then kit.folder else nil
			end
			shows.model.Parent = if shot.name == "Outline" or shot.name == "Reveal" then kit.folder else nil
		end
		tint = WHITE:Lerp(color, CrateFilm.colored(shots, now))
		for _, crack in cracks do
			crack.Color = tint
		end
		holeEdge.picture.ImageColor3 = tint
		stops, moon = 0, 1
		scene.draw(math.min(since, shot.lasts + 60), shot.lasts, now)
		stage.tune(stops, moon)
	end

	-- Behind the dark screen, what the film shows stands in front of the camera once, so it has loaded when its shot comes.
	local ahead = camera.CFrame * CF(0, 0, -90)
	fallen:PivotTo(ahead)
	shows.block.CFrame = ahead
	for _, each in { falling, crater, find } do
		each.Parent = kit.folder
	end
	shows.model.Parent = kit.folder

	return kit.gui, skipWords, draw
end

-- `id` is the crate and `best` the ID of the best part inside. The screen turns dark first, and the rest happens behind it.
function CrateDrop.build(name: string, camera: Camera, id: string, best: string, shots: { CrateFilm.Shot }): Film
	local undo: { () -> () } = {}
	local function destroy()
		for index = #undo, 1, -1 do
			undo[index]()
		end
		table.clear(undo)
	end
	local worked, gui, skipWords, draw = pcall(build, undo, name, camera, id, best, shots)
	if not worked then
		destroy()
		error(gui, 0)
	end
	return { gui = gui, skipWords = skipWords, draw = draw, destroy = destroy }
end

return CrateDrop
