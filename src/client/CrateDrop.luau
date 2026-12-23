--!strict
-- The pictures of the crate film. Justin on 2026-12-23: the crate falls from the sky and breaks through the arena's dome, pilots take
-- their mechs out to see what happened, and they find the part. The mech in front is the player's own.
-- `Shared.CrateFilm` has the timing, `FilmStage` the place, and `FilmMechs` the mechs.
local GuiService = game:GetService("GuiService")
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
local AMBER, SMOKE, NIGHT = hex("FFB08A"), hex("4A5478"), hex("04060E")
local THIN = FilmKit.font("Montserrat", Enum.FontWeight.Light)
local BOLD = FilmKit.font("Montserrat", Enum.FontWeight.Bold)

-- How big the crate is while it falls and in its crater, next to its size on a pad.
local FALLS, LIES = 4.1, 3
-- When it touches the shield and when it breaks it, as shares of that shot.
local TOUCHES, BREAKS = 0.24, 0.42
-- When it hits the ground, as a share of that shot.
local LANDS = 0.26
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
	kit.gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	task.wait()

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
	local function sound(what: string)
		GameSounds.play(what, camera.CFrame.Position)
	end
	-- Shows a color over the whole picture. `clear` from 0 to 1.
	local function wash(tint: Color3, clear: number)
		cover.BackgroundColor3 = tint
		cover.BackgroundTransparency = if isStill then math.max(clear, 0.8) else clear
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
	local frontLamp, frontAt = FilmKit.lamp(falling, Vector3.zero, WHITE, 11)
	local warmLamp, warmAt = FilmKit.lamp(falling, Vector3.zero, AMBER, 6)
	local moonLamp, moonAt = FilmKit.lamp(falling, Vector3.zero, MOONLIGHT, 4)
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
		warmAt.Position = middle + way * 10 + toEye * 40
		moonAt.Position = middle - way * 10 + toEye * 34 + V(0, 34, 0)
		frontLamp.Color = tint
		local isNear = clear < 0.5
		frontLamp.Enabled, warmLamp.Enabled, moonLamp.Enabled = isNear, isNear, isNear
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
				once("fall", true, function()
					sound("MortarFall")
				end)
				-- It comes in from behind the camera, hangs there, and races off toward the clouds.
				local comes, goes = early(share(0, 0.4, through)), late(share(0.72, 1, through))
				local rest = V(16 + 10 * through, -8 - 4 * through, -118)
				local spot = rest + V(-150, 96, 40) * (1 - comes) + V(420, -300, -260) * goes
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
				-- Into the clouds.
				wash(
					if through < 0.5 then NIGHT else hex("B9C8EE"),
					math.min(share(0, 0.1, through), 1 - share(0.9, 1, through))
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
		local eye = hit.Position + inward * 330 - up * 120 + right * 215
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
					then -2600 * (1 - share(0, touches, since)) ^ 1.6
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
				local follow = if isStill then 0 else smooth(share(0, 0.5, after)) * 0.42
				view(
					eye + right * -40 * drift + inward * 30 * drift,
					(hit.Position + inward * 40 - up * 30 - right * 10):Lerp(middle, follow),
					60 - 4 * drift,
					7
				)
				local fromClouds = if since < touches then share(0, 0.16, since) else 1
				local flash = if isBroken then 0.45 + share(0, 0.28, after) else 1
				wash(if isBroken then HOT else hex("B9C8EE"), math.min(fromClouds, flash))
			end,
		}
	end

	-- ---------- what stays after the impact: the hole in the dome, smoke, and light out of the crater
	local after = folder("After")
	local holeGap = FilmKit.card(after, FilmPictures.gap, ICY, 1.6)
	local holeEdge = FilmKit.card(after, FilmPictures.broken, WHITE, 2.4)
	holeGap.set(stage.hit * CF(0, 0, 4), 1200, 1200, 0.1)
	holeEdge.set(stage.hit * CF(0, 0, 8), 1200, 1200, 0)
	local column = FilmKit.cone(after, FilmPictures.cone, 260, color, 1)
	column.aim(at(0, -20, 0), at(0, 700, 0))
	local craterGlow = FilmKit.card(after, FilmPictures.glow, color, 1)
	local craterLamps: { PointLight } = {}
	for index = 1, 12 do
		local a = index * 2.4
		local lamp = FilmKit.lamp(after, at(math.cos(a) * 34, -6 + (index % 3) * 8, math.sin(a) * 34), color, 0)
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
	local embers = FilmKit.air(after, CF(at(0, -10, 0)), V(230, 10, 230), {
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
	-- `glow` is how bright the crater is, from 0 to 1.
	local function smolder(glow: number, eye: Vector3)
		haze.Enabled, embers.Enabled = true, true
		column.beam.Transparency = NumberSequence.new(1 - 0.6 * glow)
		craterGlow.set(FilmKit.facing(at(0, 8, 0), eye), 250, 250, 1 - 0.45 * glow)
		for _, lamp in craterLamps do
			lamp.Brightness = 5 * glow
		end
	end

	-- ---------- 3. it hits the ground
	do
		local own3 = folder("Impact")
		local glow = FilmKit.card(own3, FilmPictures.glow, color, 1.4)
		local core = FilmKit.card(own3, FilmPictures.glow, HOT, 2)
		local flare = FilmKit.card(own3, FilmPictures.flare, HOT, 1.8)
		local rings: { FilmKit.Card } = {}
		for _, one in { HOT, color, AMBER } do
			table.insert(rings, FilmKit.card(own3, FilmPictures.ring, one, 2))
		end
		local dust = SMOKE:Lerp(hex("9A93A5"), 0.5)
		-- A wall of dust that rolls outward, and a crown that is thrown up.
		local roll = FilmKit.air(own3, CF(at(0, 10, 0)), V(90, 20, 90), {
			image = FilmPictures.dust,
			color = dust,
			lasts = NumberRange.new(1.8, 3.2),
			speed = NumberRange.new(110, 260),
			from = 30,
			to = 105,
			clear = 0.4,
			drag = 2.4,
			glows = 0,
			isRing = true,
			isDust = true,
			isSudden = true,
		})
		local crown = FilmKit.air(own3, CF(at(0, -4, 0)), V(50, 4, 50), {
			image = FilmPictures.dust,
			color = dust:Lerp(color, 0.55),
			lasts = NumberRange.new(1.4, 2.6),
			speed = NumberRange.new(90, 330),
			from = 22,
			to = 88,
			clear = 0.42,
			spread = 24,
			drag = 2,
			pull = V(0, -40, 0),
			glows = 0.2,
			isDust = true,
			isSudden = true,
		})
		local sparks = FilmKit.air(own3, CF(at(0, -6, 0)), V(40, 4, 40), {
			image = FilmPictures.glow,
			color = heat(color, 0.8),
			lasts = NumberRange.new(0.7, 1.7),
			speed = NumberRange.new(140, 460),
			from = 7,
			to = 1.5,
			clear = 0,
			spread = 58,
			drag = 1,
			pull = V(0, -160, 0),
			glows = 1,
			isStreak = true,
			isSudden = true,
		})
		local lamps: { PointLight } = {}
		for index = 1, 10 do
			local a = index / 10 * math.pi * 2
			local lamp = FilmKit.lamp(own3, stand(math.sin(a) * 110, -math.cos(a) * 110, 34), AMBER, 0)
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
				local eye = stand(-40 + 14 * drift, 262 - 10 * drift, 44 + 8 * drift)
				local down = share(0, lands, since) ^ 1.4
				for index, puff in trail do
					once(`trail{index}`, down >= index / TRAIL, function()
						puff:Emit(1)
					end)
				end
				if since < lands then
					local way = (at(0, 0, 0) - stage.hit.Position).Unit
					local middle = stage.hit.Position:Lerp(at(0, 0, 0), down)
					fall(middle, way, turned(now * 3, now * 2, 0), eye, 420, 0, now)
				end
				falling.Parent = if since < lands then kit.folder else nil
				once("impact", since >= lands, function()
					sound("Explode")
					sound("CrateLand")
					roll:Emit(many(64))
					crown:Emit(many(44))
					sparks:Emit(many(150))
				end)
				local passed = math.max(since - lands, 0)
				local hasHit = since >= lands
				local bright = if hasHit then 1 - smooth(share(0, 0.9, passed)) else 0
				local facing = FilmKit.facing(at(0, 26, 0), eye)
				local grown = early(share(0, 0.25, passed))
				glow.set(facing, 300 + 300 * grown, 300 + 300 * grown, 1 - 0.8 * bright)
				core.set(facing, 120 + 190 * grown, 120 + 190 * grown, 1 - bright)
				flare.set(facing, 900 * grown, 700 * grown, 1 - bright)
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
					lamp.Brightness = 10 * bright
				end
				if hasHit then
					debris.move(passed, 190)
				end
				smolder(if hasHit then 1 else 0, eye)
				view(eye, at(-4, 100 - 14 * smooth(through), 0), 62 - 3 * drift, -4)
				wash(HOT, if hasHit then 0.3 + share(0, 0.35, passed) else 1)
			end,
		}
	end

	-- ---------- the mechs, in the shots after that
	-- Where each one ends up, which way it is turned, and where on it the lamp sits that looks into the crater.
	type Post = { x: number, z: number, turn: number }
	local lampsOn: { { cone: FilmKit.Cone, glow: FilmKit.Card } } = {}
	local crowd = folder("Crowd")
	for _ = 2, #actors do
		table.insert(lampsOn, {
			cone = FilmKit.cone(crowd, FilmPictures.cone, 70, hex("DCE9FF"), 0.4),
			glow = FilmKit.card(crowd, FilmPictures.glow, hex("DCE9FF"), 1),
		})
	end
	-- `left` is how many studs they still have to walk to their place.
	local function gather(posts: { Post }, left: number, eye: Vector3)
		for order, actor in actors do
			local post = posts[order]
			local x, z = post.x + math.sin(post.turn) * left, post.z + math.cos(post.turn) * left
			local frame = CF(stand(x, z)) * stage.frame.Rotation * turned(0, post.turn, 0)
			actor.place(frame)
			local lamp = lampsOn[order - 1]
			if lamp then
				local from = (frame * CF(24, actor.height * 0.72, -12)).Position
				lamp.cone.aim(from, from + (at(0, 0, 0) - from).Unit * 170)
				lamp.glow.set(FilmKit.facing(from, eye), 54, 54, 0.35)
			end
		end
	end
	-- Lights on a mech at x, z: the glow of the crater on its front, and the moon on its back.
	local function lightUp(parent: Instance, x: number, z: number, bright: number)
		local toward = -V(x, 0, z).Unit
		for _, up in { 24, 64, 100 } do
			FilmKit.lamp(parent, stand(x + toward.X * 58, z + toward.Z * 58, up), color, 8 * bright)
			FilmKit.lamp(parent, stand(x + toward.Z * 58, z - toward.X * 58, up), AMBER, 4 * bright)
			FilmKit.lamp(parent, stand(x - toward.X * 60, z - toward.Z * 60, up), MOONLIGHT, 4)
		end
	end

	-- ---------- 4. the pilots walk out
	do
		local own4 = folder("Mechs")
		local posts = {
			{ x = 58, z = 104, turn = 0.35 },
			{ x = -118, z = -150, turn = math.pi - 0.55 },
			{ x = 54, z = -205, turn = math.pi + 0.2 },
		}
		lightUp(own4, 64, 118, 1)
		scenes.Mechs = {
			folder = own4,
			draw = function(since: number, lasts: number)
				local through = since / lasts
				local drift = moved(through)
				local eye = stand(-92 + 22 * drift, 240 - 8 * drift, 12 + 8 * drift)
				gather(posts, WALKS * (lasts - since), eye)
				for step = 0, 5 do
					once(`step{step}`, since >= 0.15 + step * 0.52, function()
						sound("Step")
					end)
				end
				smolder(1 - 0.2 * through, eye)
				view(eye, at(4, 60, 0), 58 - 2 * drift, -3)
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
	-- The longest side runs across the picture, and it shows its right side.
	local isLong = shows.size.Z > shows.size.X * 1.2
	local black = Instance.new("Highlight")
	black.FillColor, black.FillTransparency, black.OutlineTransparency = Color3.new(), 0, 1
	black.DepthMode = Enum.HighlightDepthMode.Occluded
	black.Adornee = shows.model
	black.Parent = shows.model

	-- ---------- 5. something floats in the smoke
	if CrateFilm.starts(shots, "Outline") then
		local own5 = folder("Outline")
		local posts = {
			{ x = 98, z = 86, turn = 0.75 },
			{ x = -124, z = -104, turn = math.pi - 0.8 },
			{ x = 92, z = -170, turn = math.pi + 0.5 },
		}
		lightUp(own5, 98, 86, 0.5)
		local glow = FilmKit.card(own5, FilmPictures.glow, color, 1.2)
		local core = FilmKit.card(own5, FilmPictures.glow, HOT, 1.4)
		local flare = FilmKit.card(own5, FilmPictures.flare, HOT, 1.2)
		local look = if isLong then V(1, 0.16, 0) else V(0.35, 0.06, 1)
		scenes.Outline = {
			folder = own5,
			draw = function(since: number, lasts: number)
				local through = since / lasts
				local drift = moved(smooth(through))
				local eye = stand(-30 + 10 * drift, 176 - 34 * drift, 50 - 4 * drift)
				gather(posts, 0, eye)
				once("open", true, function()
					sound(GameSound.crate(grade))
				end)
				local rises = early(share(0.1, 0.8, through))
				open(0.92 * math.min(over(share(0, 0.4, through)), 1.05))
				local where = at(0, 8 + 40 * rises, 0)
				shows.block.CFrame = CFrame.lookAlong(where, stage.frame:VectorToWorldSpace(look).Unit)
					* turned(0, 0.12 * (1 - rises), 0)
				local facing = FilmKit.facing(where - (eye - where).Unit * 30, eye)
				local bright = share(0.05, 0.6, through)
				glow.set(facing, 150 + 120 * bright, 150 + 120 * bright, 1 - 0.8 * bright)
				core.set(facing, 60 + 90 * bright, 60 + 90 * bright, 1 - 0.85 * bright)
				flare.set(facing, 380 * bright, 300 * bright, 1 - 0.7 * bright)
				smolder(0.85, eye)
				view(eye, at(4, 36, 0), 46 - 2 * drift, -2)
				wash(NIGHT, share(0, 0.12, since))
			end,
		}
	end

	-- ---------- 6. there it is
	do
		local own6 = folder("Reveal")
		local posts = {
			{ x = -122, z = -104, turn = math.pi - 0.85 },
			{ x = 146, z = -132, turn = math.pi + 0.85 },
			{ x = 14, z = -230, turn = math.pi },
		}
		local far = math.clamp(reach * 1.3, 26, 120)
		local size = far / 62
		local rest = V(3 * size, 60, 0)
		local look = if isLong then V(1, 0.2, 0.5) else V(0.5, 0.08, 1)
		local glow = FilmKit.card(own6, FilmPictures.glow, color, 1)
		local halo = FilmKit.card(own6, FilmPictures.ring, color:Lerp(HOT, 0.3), 1.8)
		local wave = FilmKit.card(own6, FilmPictures.ring, HOT, 2)
		local function lampBeside(x: number, y: number, z: number, one: Color3, bright: number)
			local spot = rest + V(x, y, z) * math.min(size, 1.4)
			FilmKit.lamp(own6, at(spot.X, spot.Y, spot.Z), one, bright)
		end
		lampBeside(20, 26, 30, hex("F2F4FF"), 4)
		lampBeside(-18, 10, 30, hex("B9C8FF"), 3)
		lampBeside(24, 16, -28, hex("FFC9A8"), 9)
		lampBeside(-26, 12, -30, color, 8)
		lampBeside(6, -26, 8, color, 6)
		for _, side in { -1, 1 } do
			FilmKit.lamp(own6, at(side * 84, 22, -70), color, 3)
			FilmKit.lamp(own6, at(side * 88, 104, -70), MOONLIGHT, 5)
		end
		-- The smoke is blown away from the part.
		local blown = FilmKit.air(own6, CF(at(0, 24, -10)), V(60, 16, 60), {
			image = FilmPictures.dust,
			color = SMOKE:Lerp(color, 0.4),
			lasts = NumberRange.new(1.2, 2.2),
			speed = NumberRange.new(90, 220),
			from = 26,
			to = 80,
			clear = 0.5,
			drag = 1.6,
			glows = 0,
			isRing = true,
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
		local shade = FilmKit.bar(title, wide / 2, high - 210, wide, 420, NIGHT, 2)
		local fade = Instance.new("UIGradient")
		fade.Rotation = 90
		fade.Transparency = NumberSequence.new(1, 0.1)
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
		local lines = {
			FilmKit.words(title, spaced(Grades.names[grade]), middle, high - 262, 30, most, BOLD, color, 4, center),
			FilmKit.words(title, spaced(part.name), middle, high - 180, 104, most, THIN, WHITE, 4, center),
			FilmKit.words(
				title,
				string.upper(if set then set.name else Parts.jobs[best] or part.kind),
				middle,
				high - 62,
				26,
				most,
				BOLD,
				hex("CDD6F2"),
				4,
				center
			),
		}
		scenes.Reveal = {
			folder = own6,
			draw = function(since: number, _: number, now: number)
				once("reveal", true, function()
					black:Destroy()
					open(0.92)
					title.Visible = true
					blown:Emit(many(46))
					sound("Reveal")
					if not CrateFilm.starts(shots, "Outline") then
						sound(GameSound.crate(grade))
					end
				end)
				local settled = early(share(0, 0.8, since))
				local orbit = if isStill then 0 else -0.16 + 0.22 * settled + since * 0.012
				local away = far * (if isStill then 1 else 1.22 - 0.22 * settled - since * 0.008)
				local eye = at(math.sin(orbit) * away, 60 - 10 * size, math.cos(orbit) * away)
				gather(posts, 0, eye)
				local sway = if isStill then 0 else math.sin(since * 0.9)
				local spot = rest + V(0, sway * 0.7 * size - 9 * size * (1 - settled), 0)
				shows.block.CFrame = CFrame.lookAlong(
					at(spot.X, spot.Y, spot.Z),
					stage.frame:VectorToWorldSpace(look).Unit
				) * turned(sway * 0.03, sway * 0.05 + 0.5 * (1 - settled), 0)
				shows.play(now)
				local behind = at(spot.X - 11 * size, spot.Y, -34 * size)
				local facing = FilmKit.facing(behind, eye)
				glow.set(facing, 230 * size, 230 * size, 0.5)
				halo.set(facing, 190 * size * settled, 190 * size * settled, 0.35)
				local grown = early(share(0, 0.7, since))
				wave.set(facing, 480 * size * grown, 480 * size * grown, 0.1 + 0.9 * grown)
				smolder(0.7, eye)
				view(eye, at(0, 60 - 8 * size, 0), 50, 0)

				line.Size = UDim2.fromOffset(1500 * early(share(0.15, 0.6, since)), 300)
				line.ImageTransparency = 0.2
				for order, words in lines do
					local shown = early(share(0.12 + order * 0.1, 0.5 + order * 0.1, since))
					words.label.TextTransparency = 1 - shown
					words.scale.Scale = words.size * (1.12 - 0.12 * shown)
				end
				shade.BackgroundTransparency = 1 - early(share(0, 0.4, since))
				wash(HOT:Lerp(color, 0.3), 0.35 + share(0, 0.35, since))
			end,
		}
	end

	local skipWords = FilmKit.words(page, "", wide - 92, 46, 28, 600, BOLD, WHITE, 12, Enum.TextXAlignment.Right).label
	Ui.stroke(skipWords, NIGHT, 3)

	if scenes.Fall then
		stage.show(false)
		stage.sky("High")
	end

	-- ---------- every frame
	-- What stands in the world in each shot, besides its own things.
	local uses: { [CrateFilm.Name]: { Folder } } = {
		Fall = { falling },
		Dome = { falling },
		Impact = { after },
		Mechs = { after, crowd },
		Outline = { after, crowd, find },
		Reveal = { after, crowd, find },
	}
	local current: CrateFilm.Name? = nil
	local function draw(now: number)
		local shot, since = CrateFilm.at(shots, now)
		local scene = scenes[shot.name]
		if current ~= shot.name then
			current = shot.name
			if shot.name ~= "Fall" then
				stage.show(true)
				stage.sky("Night")
			end
			for _, other in scenes do
				other.folder.Parent = if other == scene then kit.folder else nil
			end
			for _, each in { falling, after, crowd, find } do
				each.Parent = if table.find(uses[shot.name], each) then kit.folder else nil
			end
			shows.model.Parent = if shot.name == "Outline" or shot.name == "Reveal" then kit.folder else nil
		end
		tint = WHITE:Lerp(color, CrateFilm.colored(shots, now))
		for _, crack in cracks do
			crack.Color = tint
		end
		holeEdge.picture.ImageColor3 = tint
		scene.draw(math.min(since, shot.lasts + 60), shot.lasts, now)
	end

	return kit.gui, skipWords, draw
end

-- `id` is the crate and `best` the ID of the best part inside. It waits one frame, behind a dark screen.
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
