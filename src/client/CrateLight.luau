--!strict
-- The light around a crate that opens: streaks behind it while it falls, shafts out of its seam, ribbons that circle it and
-- then the part, motes that it draws in, scrap that floats up, and a curtain of rays around the pad. The ribbons and shafts
-- come from Overwatch 2's loot boxes and the curtain from Rocket League's drops. `Shared.Celebration` has the timing and
-- how much of each there is.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Celebration = require(Shared:WaitForChild("Celebration"))
local FxImages = require(Shared:WaitForChild("FxImages"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))

local CrateLight = {}

-- Phones and players who want less motion get this share of everything here.
local LIGHT_SHARE = 0.5
-- The streaks reach this far up behind the crate and are gone this long after it landed.
local STREAK_LONG, STREAK_FADES = 26, 0.12
-- The shafts come out of the front and the sides, up to this far around from the front, in radians. They lean up.
local SHAFTS_AROUND, SHAFTS_LEAN = 1.9, 0.45
-- How fast the shafts and the ribbons go when the crate bursts, in seconds.
local SHAFTS_GO = 0.12
-- How far from the crate the ribbons start, how close they get, and how far from the part they fly after.
local RIBBON_FAR, RIBBON_NEAR, RIBBON_AFTER = 13, 1.5, 7.5
local RIBBON_WIDE, RIBBON_LASTS = 2.4, 0.38
-- The motes come from this far away and stop a moment before the burst, so that everything holds its breath.
local MOTES_FROM, MOTE_LASTS = 15, 0.6
-- Where the scrap floats, and what pulls it down once it is thrown.
local FLOATS_FROM, FLOATS_TO, PULL = 8.5, 12.5, 36
-- How far from the middle of the pad the curtain stands, how wide a ray is, and how long the curtain takes to sink.
local CURTAIN_OUT, CURTAIN_WIDE, CURTAIN_SINKS = 10.2, 1.7, 1
-- Where the lamp stands that lights the crate and the part from the front.
local KEY_AT, KEY_LIGHT = Vector3.new(7, 17, 19), 3
-- How wide the white heat over the open crate is, as a share of the crate.
local HEAT_WIDE = 0.95
-- Clean shards of steel and brass, like the crates. Rust with its spots looked like rocks next to them.
local SCRAP = { Color3.fromHex("59616c"), Color3.fromHex("2d333b"), Color3.fromHex("c9962e") }
local WHITE = Color3.new(1, 1, 1)

export type Light = { update: (now: number, high: number) -> (), destroy: () -> () }
-- A ray that is bright where it starts and fades to its far end.
type Ray = { beam: Beam, from: Attachment, to: Attachment }

-- `root` is the deck under the crate, with +Z toward the player. `size` is the crate's, `seam` how high above the deck its lid
-- closes, and `above` where the part ends up. Without a crate there are no streaks, shafts or ribbons around it.
function CrateLight.build(
	root: CFrame,
	size: Vector3,
	seam: number,
	above: number,
	hasCrate: boolean,
	grade: number,
	color: Color3,
	times: Celebration.Times
): Light
	local look = Celebration.look(grade)
	local isStill = GuiService.ReducedMotionEnabled
	local isSteady = isStill or PlayerSettings.hasFewerFlashes()
	local isLight = isStill or UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local random = Random.new()
	local folder = Instance.new("Folder")
	folder.Name = "CrateLight"
	folder.Parent = workspace
	-- The terrain sits at the middle of the world, so a spot's place in it is also its place in the world.
	local spots: { Attachment } = {}
	local function spot(): Attachment
		local made = Instance.new("Attachment")
		made.Name = "CrateLight"
		made.Parent = workspace.Terrain
		table.insert(spots, made)
		return made
	end
	local function count(full: number): number
		return if isLight then math.ceil(full * LIGHT_SHARE) else full
	end
	local function ray(near: number, far: number): Ray
		local from, to = spot(), spot()
		local beam = Instance.new("Beam")
		-- The picture is a soft round glow. Half of it runs from its edge at the far end to its middle at the near end.
		beam.Attachment0, beam.Attachment1 = to, from
		beam.Texture = FxImages.Glow
		beam.TextureMode = Enum.TextureMode.Stretch
		beam.TextureLength = 0.5
		beam.TextureSpeed = 0
		beam.Width0, beam.Width1 = far, near
		beam.FaceCamera = true
		beam.Segments = 1
		-- Light that only adds up can't be seen in front of the hangar's white walls, so part of it covers them.
		beam.LightEmission = 0.6
		beam.LightInfluence = 0
		beam.Enabled = false
		beam.Parent = from
		return { beam = beam, from = from, to = to }
	end
	-- Lays a ray between two places seen from the pad. `bright` is from 0 to 1.
	local function lay(it: Ray, from: Vector3, to: Vector3, bright: number, tint: Color3)
		it.beam.Enabled = bright > 0.01
		if it.beam.Enabled then
			it.from.Position, it.to.Position = root * from, root * to
			it.beam.Color = ColorSequence.new(tint)
			it.beam.Brightness = PlayerSettings.flash(4)
			it.beam.Transparency = NumberSequence.new(math.clamp(1 - bright, 0, 1))
		end
	end

	local streaks: { { ray: Ray, at: Vector3, long: number } } = {}
	for at = 1, if hasCrate and not isStill then count(look.streaks) else 0 do
		-- Spread over the lid, the outer ones longer.
		local share = if look.streaks > 1 then (at - 1) / math.max(count(look.streaks) - 1, 1) * 2 - 1 else 0
		local place = Vector3.new(share * size.X * 0.45, size.Y, (at % 2 - 0.5) * size.Z * 0.6)
		table.insert(streaks, { ray = ray(2.4, 0.6), at = place, long = STREAK_LONG * random:NextNumber(0.6, 1) })
	end

	-- Each shaft has a wide soft one and a thin bright one inside.
	local shafts: { { wide: Ray, core: Ray, angle: number, long: number, phase: number } } = {}
	local shaftCount = if hasCrate then count(look.shafts) else 0
	for at = 1, shaftCount do
		local share = if shaftCount > 1 then (at - 1) / (shaftCount - 1) * 2 - 1 else 0
		table.insert(shafts, {
			wide = ray(2.4, 6.5),
			core = ray(0.9, 2),
			angle = share * SHAFTS_AROUND + random:NextNumber(-0.12, 0.12),
			long = (8 + 3 * Celebration.strength(grade)) * random:NextNumber(0.65, 1),
			phase = random:NextNumber(0, 6),
		})
	end

	local ribbons: { { trail: Trail, low: Attachment, high: Attachment, phase: number, lean: number } } = {}
	local ribbonCount = if isStill then 0 else count(look.ribbons)
	for at = 1, ribbonCount do
		local low, high = spot(), spot()
		local trail = Instance.new("Trail")
		trail.Attachment0, trail.Attachment1 = low, high
		trail.FaceCamera = true
		-- Soft at its edges and its tail.
		trail.Texture = FxImages.Glow
		trail.TextureMode = Enum.TextureMode.Stretch
		trail.Lifetime = RIBBON_LASTS
		trail.MinLength = 0.05
		trail.LightEmission = 1
		trail.LightInfluence = 0
		trail.WidthScale = NumberSequence.new(1, 0)
		trail.Transparency = NumberSequence.new(0, 1)
		trail.Enabled = false
		trail.Parent = low
		table.insert(ribbons, {
			trail = trail,
			low = low,
			high = high,
			phase = at / ribbonCount * 2 * math.pi,
			lean = if at % 2 == 0 then 1 else -1,
		})
	end

	local motes: ParticleEmitter? = nil
	if look.motes > 0 and not isStill then
		local ball = Instance.new("Part")
		ball.Name = "Motes"
		ball.Anchored = true
		ball.CanCollide = false
		ball.CanQuery = false
		ball.CanTouch = false
		ball.Transparency = 1
		ball.Size = Vector3.one * MOTES_FROM * 2
		ball.CFrame = root + Vector3.yAxis * seam
		ball.Parent = folder
		local emitter = Instance.new("ParticleEmitter")
		emitter.Enabled = false
		emitter.Texture = FxImages.Ember
		emitter.Shape = Enum.ParticleEmitterShape.Sphere
		emitter.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
		emitter.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
		emitter.Lifetime = NumberRange.new(MOTE_LASTS * 0.8, MOTE_LASTS)
		emitter.Speed = NumberRange.new(MOTES_FROM * 0.9 / MOTE_LASTS)
		emitter.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.4, 0.9),
			NumberSequenceKeypoint.new(1, 0.2),
		})
		emitter.LightEmission = 1
		emitter.LightInfluence = 0
		emitter.Rate = 0
		emitter.Parent = ball
		motes = emitter
	end

	local floats: { { part: Part, angle: number, out: number, high: number, spin: Vector3, up: number } } = {}
	for at = 1, if isStill then 0 else count(look.floats) do
		local part = Instance.new("Part")
		part.Name = "Float"
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Material = Enum.Material.SmoothPlastic
		part.Color = SCRAP[at % #SCRAP + 1]
		part.Shape = if at % 2 == 0 then Enum.PartType.Wedge else Enum.PartType.Block
		part.Size = Vector3.new(random:NextNumber(0.3, 0.9), random:NextNumber(0.1, 0.2), random:NextNumber(0.4, 1))
		part.Transparency = 1
		part.Parent = folder
		table.insert(floats, {
			part = part,
			angle = (at + random:NextNumber(-0.3, 0.3)) / look.floats * 2 * math.pi,
			out = random:NextNumber(FLOATS_FROM, FLOATS_TO),
			high = random:NextNumber(2, 7),
			spin = random:NextUnitVector() * random:NextNumber(1.5, 4),
			up = random:NextNumber(12, 24),
		})
	end

	local curtain: { { ray: Ray, at: Vector3, high: number, late: number } } = {}
	local rayCount = count(look.curtain)
	for at = 1, rayCount do
		local angle = (at + random:NextNumber(-0.35, 0.35)) / rayCount * 2 * math.pi
		table.insert(curtain, {
			ray = ray(CURTAIN_WIDE, CURTAIN_WIDE * 0.7),
			at = Vector3.new(math.sin(angle), 0, math.cos(angle)) * CURTAIN_OUT + Vector3.yAxis,
			high = (6 + 5 * Celebration.strength(grade)) * random:NextNumber(0.55, 1),
			late = random:NextNumber(0, 0.12),
		})
	end

	-- A lamp on the player's side keeps the crate and the part bright while the hangar is darker.
	local key = spot()
	key.Position = root * KEY_AT
	local lamp = Instance.new("PointLight")
	lamp.Range = 45
	lamp.Brightness = 0
	lamp.Parent = key

	-- White heat over the open crate, or the light inside it is one flat color.
	local heat = Instance.new("ParticleEmitter")
	heat.Enabled = false
	heat.Texture = FxImages.Glow
	heat.LightEmission = 0.5
	heat.LightInfluence = 0
	heat.Brightness = PlayerSettings.flash(2)
	heat.Rate = 8
	heat.Lifetime = NumberRange.new(0.5)
	heat.Speed = NumberRange.new(0)
	heat.LockedToPart = true
	heat.Size = NumberSequence.new(size.X * HEAT_WIDE)
	heat.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.5, 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
	heat.ZOffset = 1
	local mouth = spot()
	mouth.Position = root * Vector3.new(0, seam, 0)
	heat.Parent = mouth

	local beats = Celebration.beats(times, look.knocks)
	local floor = CFrame.lookAlong(root.Position + Vector3.yAxis * 1.15, Vector3.yAxis, Vector3.zAxis)
	local chest = CFrame.lookAlong(root.Position + Vector3.yAxis * seam, Vector3.yAxis, Vector3.zAxis)
	local beaten, isHeld = 0, false
	-- `high` is how far above the pad the crate still is.
	local function update(now: number, high: number)
		local since = now - times.burst
		local knocked, breath = Celebration.knocked(times, look.knocks, now), Celebration.breath(times, now)
		local charge, glow = Celebration.charge(times, now), Celebration.glow(times, now)
		local tint = WHITE:Lerp(color, Celebration.tint(times, now))
		local pale = tint:Lerp(WHITE, 0.6)
		lamp.Brightness = KEY_LIGHT * Celebration.dim(grade, times, now) * (1 - 0.7 * breath)

		local streak = math.clamp(1 - (now - times.land) / STREAK_FADES, 0, 1) * 0.7
		for _, it in streaks do
			local from = it.at + Vector3.yAxis * high
			lay(it.ray, from, from + Vector3.yAxis * it.long * streak, streak, pale)
		end

		while beats[beaten + 1] and now >= beats[beaten + 1] do
			beaten += 1
			if since < 0 and hasCrate then
				local rgb = { tint.R * 255, tint.G * 255, tint.B * 255 }
				Bursts.show(Celebration.knock(rgb, Celebration.force(beaten, #beats)), chest, 1, { floor = floor })
			end
		end
		if breath > 0 and not isHeld then
			isHeld = true
			Bursts.show(Celebration.pulse({ pale.R * 255, pale.G * 255, pale.B * 255 }), floor, 1, nil)
		end

		local steady = charge * (1 - breath)
		local leak = if since < 0
			then (if isSteady then 0.6 * steady else math.max(knocked.light, 0.15 * steady))
			else math.max(0, 1 - since / SHAFTS_GO)
		for _, it in shafts do
			local angle = it.angle + (if isStill then 0 else 0.1 * math.sin(now * 2.2 + it.phase))
			local way = Vector3.new(math.sin(angle), 0, math.cos(angle))
			-- Where that way leaves the box of the crate.
			local edge =
				math.min(size.X / 2 / math.max(math.abs(way.X), 0.01), size.Z / 2 / math.max(math.abs(way.Z), 0.01))
			local from = way * edge * 0.94 + Vector3.yAxis * seam
			local to = from + (way + Vector3.yAxis * SHAFTS_LEAN).Unit * it.long * (0.25 + 0.75 * leak)
			local flicker = if isSteady then 1 else 0.85 + 0.15 * math.sin(now * 31 + it.phase * 5)
			lay(it.wide, from, to, 0.75 * leak * flicker, tint)
			lay(it.core, from, from:Lerp(to, 0.7), leak * flicker, pale)
		end

		for _, it in ribbons do
			local out, height, angle
			if since < 0 then
				-- They circle faster and closer, and get sucked into the seam.
				local share = math.clamp((now - times.rattle) / (times.burst - times.rattle), 0, 1)
				local close = share ^ 2.2
				out = RIBBON_FAR + (RIBBON_NEAR - RIBBON_FAR) * close
				height = seam + it.lean * 3 * (1 - close) * math.cos(now * 3 + it.phase)
				angle = it.phase + share * 5 + share * share * 7
			else
				local free = 1 - math.exp(-5 * since)
				out = RIBBON_NEAR + (RIBBON_AFTER - RIBBON_NEAR) * free
				height = seam + (above - seam) * free + it.lean * 3.2 * free * math.sin(since * 4 + it.phase)
				angle = it.phase + 12 + 6 * free + since * 3.2
			end
			local place = root * Vector3.new(math.sin(angle) * out, height, math.cos(angle) * out)
			it.low.Position = place - Vector3.yAxis * RIBBON_WIDE / 2
			it.high.Position = place + Vector3.yAxis * RIBBON_WIDE / 2
			it.trail.Enabled = now >= times.rattle and breath < 0.5 and (since < 0 or glow > 0.35)
			it.trail.Color = ColorSequence.new(pale, tint)
		end

		heat.Enabled = hasCrate and since >= 0 and glow > 0.35
		heat.Color = ColorSequence.new(tint:Lerp(WHITE, 0.8))
		if motes then
			motes.Enabled = now >= times.rattle and since < 0 and breath == 0
			motes.Rate = count(look.motes) * (0.35 + 0.65 * charge)
			motes.Color = ColorSequence.new(pale)
		end

		local moved: { BasePart }, poses: { CFrame } = {}, {}
		for _, it in floats do
			local out, height = it.out, 0.3 + it.high * knocked.near
			if since >= 0 then
				local flown
				height, _, flown = Celebration.thrown(0.3 + it.high, it.up, PULL, 0.35, 0.58, since)
				out += flown * 20
				height += 0.3
			end
			local place = root * Vector3.new(math.sin(it.angle) * out, height, math.cos(it.angle) * out)
			local turned = it.spin.Magnitude * (now + math.clamp(since, 0, 1.6) * 3)
			it.part.Transparency = if now >= times.rattle then 0 else 1
			table.insert(moved, it.part)
			table.insert(poses, CFrame.new(place) * CFrame.fromAxisAngle(it.spin.Unit, turned))
		end
		workspace:BulkMoveTo(moved, poses, Enum.BulkMoveMode.FireCFrameChanged)

		for _, it in curtain do
			local share = 0.3 * (if isSteady then steady else knocked.light)
			if since >= 0 then
				-- It goes up with the burst, and once more when the part shows.
				local first = math.clamp((since - it.late) / 0.1, 0, 1) * math.max(0, 1 - since / CURTAIN_SINKS) ^ 1.5
				local again = now - times.show - it.late
				local second = math.clamp(again / 0.1, 0, 1) * math.max(0, 1 - again / CURTAIN_SINKS) ^ 1.5
				share = math.max(first, second, 0.12 * glow)
			end
			lay(it.ray, it.at, it.at + Vector3.yAxis * it.high * share, math.min(0.85, share * 1.6), tint)
		end
	end
	local function destroy()
		folder:Destroy()
		for _, made in spots do
			made:Destroy()
		end
	end
	return { update = update, destroy = destroy }
end

return CrateLight
