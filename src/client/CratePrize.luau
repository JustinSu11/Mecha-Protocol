--!strict
-- The best part of a crate, as the real 3D part with its own effects. It shoots up out of the open crate as a bright shape
-- that spins, slams into place and turns into itself with its name. Rays turn behind it. `Shared.Celebration` has the timing.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Celebration = require(Shared:WaitForChild("Celebration"))
local FxImages = require(Shared:WaitForChild("FxImages"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local PartAuras = require(script.Parent:WaitForChild("PartAuras"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))
local ShowpiecePlayer = require(script.Parent:WaitForChild("ShowpiecePlayer"))

local CratePrize = {}

-- The part gets as big as it can be within this width and height, in studs, so it looks bigger than the crate it came
-- from. A crate is 12 wide.
CratePrize.WIDE, CratePrize.HIGH = 16, 9
-- It comes out this small, and is whole after this many seconds.
local STARTS, GROWS = 0.35, 0.3
-- How far it draws back and slams forward, in studs, and how much longer the rays are at that moment.
local PUNCH, FLARE = 3.4, 0.9
-- How clear the shape is before that.
local SHAPE_CLEAR = 0.4
-- How many more glows light up behind it then.
local SURGE = 3
-- It leans toward the player, who looks up at it a little, in radians. So its top still shows. It slams into place this far
-- before its broadest side, and slowly turns past it.
-- How far behind it the rays are, in studs, seen from the player.
local LEANS, BEFORE, BEHIND = 0.45, 0.25, 5
-- Phones and players who want less motion get this share of the rays.
local LIGHT_SHARE = 0.5
-- The rays: how long, how wide at their end, how bright, and how fast they turn, in radians a second. Each one is six
-- plain strips over each other, this wide and this bright, so it gets brighter toward its middle and has no hard edge. With
-- three strips the edges could still be seen, and two blind critics called the rays flat.
local RAY_LONG, RAY_WIDE, RAY_BRIGHT, RAY_TURNS = 23, 5.5, 0.5, 0.35
local STRIPS = { 1, 0.82, 0.64, 0.47, 0.31, 0.17 }
local STRIP_LIGHTS = { 0.15, 0.25, 0.35, 0.45, 0.5, 0.5 }
-- No two rays next to each other are the same length and width.
local RAY_LONGS, RAY_WIDES = { 1, 0.6, 0.85, 0.5, 0.95, 0.7 }, { 0.8, 0.55, 1.1, 0.7, 0.5, 0.95 }
-- Once the part is there, the rays lose this share of their light, so it is the first thing to look at.
local RAYS_CALM = 0.5
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
local WHITE = Color3.new(1, 1, 1)

export type Prize = { update: (now: number) -> (), destroy: () -> () }

-- `from` is the place inside the crate and `to` the place above it, both looking away from the player. `room` is how wide the
-- screen is there, in studs, and `lightShare` comes from `Celebration.lightShare`.
function CratePrize.build(
	id: string,
	from: CFrame,
	to: CFrame,
	room: number,
	grade: number,
	color: Color3,
	lightShare: number,
	times: Celebration.Times
): Prize
	local look = Celebration.look(grade)
	local isStill = GuiService.ReducedMotionEnabled
	local isLight = isStill or UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local pale = color:Lerp(WHITE, 0.55)

	local model = Instance.new("Model")
	model.Name = "CratePrize"
	local block = PartBlock.create(id, 1, CFrame.identity)
	block.Anchored = true
	block.Parent = model
	model.PrimaryPart = block
	local size = model:GetExtentsSize()
	-- How far to turn it, so that it looks the widest, and how wide it is then. A long gun shows its side that way, and a
	-- plate its face. A gun has its mount on its left, so it shows its right.
	local broadest, wide = math.atan2(size.Z, size.X), Vector2.new(size.X, size.Z).Magnitude
	local fits = math.min(math.min(CratePrize.WIDE, room) / wide, CratePrize.HIGH / size.Y)
	-- Its own effects count toward its size, so they come after measuring.
	local _ = ShowpiecePlayer.dress(block, isLight) or PartAuras.dress(block, isLight)
	model:ScaleTo(fits)

	-- It flies as a shape of light in the grade's color, with a white edge, and its details show through. Plain white looked
	-- like a part without its texture.
	local shape = Instance.new("Highlight")
	shape.FillColor, shape.FillTransparency = color, SHAPE_CLEAR
	shape.OutlineColor, shape.OutlineTransparency = WHITE, 0
	shape.DepthMode = Enum.HighlightDepthMode.Occluded
	shape.Parent = model

	-- The terrain sits at the middle of the world, so a spot's place in it is also its place in the world.
	local spots: { Attachment } = {}
	local function spot(): Attachment
		local made = Instance.new("Attachment")
		made.Name = "CratePrize"
		made.Parent = workspace.Terrain
		table.insert(spots, made)
		return made
	end
	local middle = spot()
	local rays: { { beams: { Beam }, tip: Attachment, angle: number, long: number } } = {}
	local count = if isLight then math.ceil(look.rays * LIGHT_SHARE) else look.rays
	for at = 1, count do
		local tip = spot()
		local beams: { Beam } = {}
		for _, share in STRIPS do
			-- A round glow as its picture, as the light around the crate has, faded before it came out from behind the part.
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = tip, middle
			beam.FaceCamera = true
			beam.Width0, beam.Width1 = RAY_WIDE * RAY_WIDES[at % #RAY_WIDES + 1] * share, 0.6 * share
			beam.Color = ColorSequence.new(color, pale)
			-- Light that only adds up can't be seen in front of the hangar's white walls.
			beam.LightEmission = 0.6
			beam.LightInfluence = 0
			beam.Brightness = PlayerSettings.flash(2)
			beam.Enabled = false
			beam.Parent = tip
			table.insert(beams, beam)
		end
		local long = RAY_LONG * RAY_LONGS[at % #RAY_LONGS + 1]
		table.insert(rays, { beams = beams, tip = tip, angle = at / count * 2 * math.pi, long = long })
	end

	local halo = Instance.new("ParticleEmitter")
	halo.Enabled = false
	halo.Texture = FxImages.Glow
	halo.Color = ColorSequence.new(color)
	halo.LightEmission = 1
	halo.LightInfluence = 0
	halo.Rate = 6
	halo.Lifetime = NumberRange.new(0.6)
	halo.Speed = NumberRange.new(0)
	halo.LockedToPart = true
	halo.Size = NumberSequence.new(12 + 3 * Celebration.strength(grade))
	halo.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.5, 1 - 0.3 * lightShare),
		NumberSequenceKeypoint.new(1, 1),
	})
	halo.Parent = middle

	-- Small lights that flash up on the part itself.
	local glints: ParticleEmitter? = nil
	if look.glints > 0 then
		local emitter = Instance.new("ParticleEmitter")
		emitter.Enabled = false
		emitter.Texture = SPARKLE
		emitter.Color = ColorSequence.new(pale)
		emitter.LightEmission = 1
		emitter.LightInfluence = 0
		emitter.Rate = if isLight then look.glints * LIGHT_SHARE else look.glints
		emitter.Lifetime = NumberRange.new(0.25, 0.5)
		emitter.Speed = NumberRange.new(0)
		emitter.Rotation = NumberRange.new(0, 90)
		emitter.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.5, 1.3),
			NumberSequenceKeypoint.new(1, 0),
		})
		emitter.ZOffset = 3
		emitter.Parent = block
		glints = emitter
	end

	local hasShown = false
	local function update(now: number)
		local since = now - times.burst
		if since < 0 then
			return
		end
		if not model.Parent then
			model.Parent = workspace
		end
		local rise = if isStill then 1 else Celebration.rise(since)
		local place = from.Position:Lerp(to.Position, rise)
		if not isStill then
			place += to:VectorToWorldSpace(Vector3.new(0, 0, PUNCH * Celebration.punch(times, now)))
			model:ScaleTo(fits * (STARTS + (1 - STARTS) * math.min(since / GROWS, 1)))
		end
		local turn = -broadest - BEFORE + (if isStill then 0 else Celebration.spin(times, now))
		block.CFrame = CFrame.new(place) * to.Rotation * CFrame.Angles(LEANS, 0, 0) * CFrame.Angles(0, turn, 0)
		-- What is behind it for the player.
		local camera = workspace.CurrentCamera
		local eye = if camera then camera.CFrame.Position else (to * CFrame.new(0, 0, 15)).Position
		local facing = CFrame.lookAt(place, eye)
		middle.Position = (facing * CFrame.new(0, 0, BEHIND)).Position

		local left, edge = Celebration.shape(times, now)
		if now >= times.show and edge > 0 then
			-- White for a moment where it slams, as in fighting games when a hit lands. The white edge stays a little longer.
			shape.FillColor, shape.FillTransparency = WHITE, 1 - 0.8 * left * PlayerSettings.flash(1)
			shape.OutlineTransparency = 1 - edge
		elseif edge <= 0 and shape.Parent then
			shape:Destroy()
		end

		local glow = Celebration.glow(times, now)
		local shown = glow * math.clamp(since / 0.25, 0, 1)
		local flare = if now >= times.show then FLARE * math.exp(-4 * (now - times.show)) else 0
		-- From nothing at the tip to its full light halfway to the part.
		local calm = if now >= times.show then 1 - RAYS_CALM * (1 - math.exp(-2.5 * (now - times.show))) else 1
		local bright = RAY_BRIGHT * shown * lightShare * calm
		local fades: { NumberSequence } = {}
		for layer, light in STRIP_LIGHTS do
			fades[layer] = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(0.3, 1 - 0.35 * bright * light),
				NumberSequenceKeypoint.new(0.7, 1 - bright * light),
				NumberSequenceKeypoint.new(1, 1 - bright * light),
			})
		end
		for _, it in rays do
			local angle = it.angle + (if isStill then 0 else now * RAY_TURNS)
			it.tip.Position = middle.Position
				+ facing:VectorToWorldSpace(Vector3.new(math.cos(angle), math.sin(angle), 0))
					* it.long
					* (1 + flare)
			for layer, beam in it.beams do
				beam.Enabled = shown > 0.01
				beam.Transparency = fades[layer]
			end
		end
		halo.Enabled = glow > 0.4
		if glints then
			glints.Enabled = now >= times.show and glow > 0.2
		end
		if now >= times.show and not hasShown then
			hasShown = true
			local tint = { color.R * 255, color.G * 255, color.B * 255 }
			Bursts.show(Celebration.shine(grade, tint), facing, 1, nil)
			halo:Emit(SURGE)
		end
	end
	local function destroy()
		model:Destroy()
		for _, made in spots do
			made:Destroy()
		end
	end
	return { update = update, destroy = destroy }
end

return CratePrize
