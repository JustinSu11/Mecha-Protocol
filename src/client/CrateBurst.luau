--!strict
-- The show around a crate that opens: a lit pad, a beam, lightning, sparks and scrap that bounce, and embers. All of it
-- stands in the real hangar, so the hangar takes its light. `Shared.Celebration` has the timing and the strengths.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Celebration = require(Shared:WaitForChild("Celebration"))
local FxImages = require(Shared:WaitForChild("FxImages"))
local GameSound = require(Shared:WaitForChild("GameSound"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))

local CrateBurst = {}

-- The pad, in studs. The crate stands on it.
CrateBurst.PAD_HIGH = 1
local PAD_WIDE, RIM = 21, 0.3
-- Sparks and scrap: what pulls them down, and how much speed each bounce leaves them, up and along.
local PULL, SPARK_KEEPS, SCRAP_KEEPS, SLIDES = 36, 0.42, 0.35, 0.58
-- A spark closer to the view than this doesn't show, in studs.
local CLOSEST = 13
-- The beam's layers, from the inside out: how wide each is, as a share of the whole, how bright, and how white. The first
-- three are one soft glow each, pulled long, and the others are moving light. Plain strips over each other showed as steps
-- at its sides in a recording.
local BEAM_WIDTHS = { 0.9, 1.5, 3, 1, 2.1 }
local BEAM_LIGHTS = { 1, 0.8, 0.5, 0.75, 0.4 }
local BEAM_WHITES = { 0.85, 0.6, 0, 0, 0 }
local GLOWS = 3
-- The glow is brightest in its middle, halfway up the beam. It reaches this many times as far as the beam is high, up and
-- down, and the tallest beam, which goes up to the roof, hardly fades on the way.
local REACH, ROOF_REACH = 2, 5
-- A bolt is a trunk of this many pieces, with branches that start at these places of it and have this many pieces each. It
-- jumps to a new path this often, in seconds. It gets thinner from the crate to its end, and so do its branches.
local TRUNK, BRANCHES, TWIGS, BOLT_EVERY = 10, { 4, 7 }, 3, 0.1
-- How far a bolt leaves the straight line in wide bends, and how far each of its corners jumps, in studs.
local BENDS, CORNERS = 3, 0.8
-- A bolt's layers: how wide each is at the crate, in studs, and how clear. The first is its white core. Neon parts that were
-- as thick from one end to the other looked like a bent wire to two blind critics.
local BOLT_WIDTHS, BOLT_CLEAR = { 0.26, 0.8, 2.1 }, { 0, 0.55, 0.86 }
-- Phones and players who want less motion get this share of the sparks, scrap and lightning.
local LIGHT_SHARE = 0.4
local SMOKE_PICTURE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK_PICTURE = "rbxasset://textures/particles/sparkles_main.dds"
-- Clean shards of steel and brass, like the crates. Rust with its spots looked like rocks next to them.
local SCRAP = { Color3.fromHex("59616c"), Color3.fromHex("2d333b"), Color3.fromHex("c9962e") }
-- A moment of the show that is this many seconds over makes no sound any more.
local LATE = 0.2
-- Roblox's own landing sound plays until our own sounds are uploaded. Slower is deeper.
local STAND_IN = "rbxasset://sounds/action_jump_land.mp3"

type Thrown = { part: Part, born: number, lasts: number, height: number, up: number, along: Vector3, spin: Vector3 }
-- `spots` are the corners of the trunk and then those of each branch.
type Bolt = { spots: { Attachment }, beams: { Beam }, at: number }
export type Burst = { update: (now: number) -> (), destroy: () -> () }

-- `root` is the deck under the crate, with +Z toward the player. `mouth` is how high above it the crate opens.
-- `lightShare` comes from `Celebration.lightShare`, and `times` says when everything happens.
function CrateBurst.build(
	root: CFrame,
	mouth: number,
	grade: number,
	color: Color3,
	lightShare: number,
	times: Celebration.Times
): Burst
	local look = Celebration.look(grade)
	local strength = Celebration.strength(grade)
	local isStill = GuiService.ReducedMotionEnabled
	-- No lightning and no flicker, which both flash.
	local isSteady = isStill or PlayerSettings.hasFewerFlashes()
	local isLight = isStill or UserInputService.PreferredInput == Enum.PreferredInput.Touch
	-- Nearly white. Half white would make red pink.
	local pale = color:Lerp(Color3.new(1, 1, 1), 0.85)
	local random = Random.new()
	local folder = Instance.new("Folder")
	folder.Name = "CrateBurst"
	folder.Parent = workspace

	local function make(material: Enum.Material, tint: Color3): Part
		local part = Instance.new("Part")
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Material = material
		part.Color = tint
		part.Parent = folder
		return part
	end
	local function spotAt(height: number): Attachment
		local spot = Instance.new("Attachment")
		spot.Name = "CrateBurst"
		-- The terrain sits at the middle of the world, so this is also where it is in the world. It looks up.
		spot.CFrame = CFrame.lookAlong(root.Position + Vector3.yAxis * height, Vector3.yAxis, Vector3.zAxis)
		spot.Parent = workspace.Terrain
		return spot
	end
	local function count(full: number): number
		return if isLight then math.ceil(full * LIGHT_SHARE) else full
	end

	-- Three bars turned by 60 degrees make a hexagon. A lit strip runs along each of its edges.
	local rim: { Part } = {}
	-- All of the pad, and where each piece lies when nothing presses it down.
	local pad: { BasePart }, lies: { CFrame } = {}, {}
	local side = PAD_WIDE / math.sqrt(3)
	for at = 0, 5 do
		local turned = root * CFrame.Angles(0, at * math.pi / 3, 0)
		if at < 3 then
			local bar = make(Enum.Material.DiamondPlate, Color3.fromHex("39434f"))
			bar.Size = Vector3.new(side, CrateBurst.PAD_HIGH, PAD_WIDE)
			bar.CFrame = turned * CFrame.new(0, CrateBurst.PAD_HIGH / 2, 0)
			table.insert(pad, bar)
			table.insert(lies, bar.CFrame)
		end
		local strip = make(Enum.Material.Neon, color)
		strip.Size = Vector3.new(side, RIM, RIM)
		strip.CFrame = turned * CFrame.new(0, CrateBurst.PAD_HIGH, PAD_WIDE / 2 - RIM / 2)
		table.insert(rim, strip)
		table.insert(pad, strip)
		table.insert(lies, strip.CFrame)
	end

	local top, beamTop = spotAt(mouth), spotAt(mouth)
	local glowTop, glowEnd = spotAt(mouth), spotAt(mouth)
	local lamp = Instance.new("PointLight")
	lamp.Color = color
	lamp.Range = 60
	lamp.Brightness = 0
	lamp.Shadows = not isLight
	lamp.Parent = top

	-- A bright core inside a glow, and two layers of moving light. The lower half of the glow is hidden under the deck.
	local beams: { Beam } = {}
	if look.beam > 0 then
		for layer, share in BEAM_WIDTHS do
			local beam = Instance.new("Beam")
			local isGlow = layer <= GLOWS
			beam.Attachment0 = if isGlow then glowEnd else top
			beam.Attachment1 = if isGlow then glowTop else beamTop
			beam.FaceCamera = true
			beam.Segments = 1
			beam.LightEmission = 1
			beam.LightInfluence = 0
			beam.Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), BEAM_WHITES[layer]))
			beam.Width0 = look.beamWidth * share
			beam.Width1 = look.beamWidth * share * (if isGlow then 1 else 1.25)
			if isGlow then
				beam.Texture = FxImages.Glow
				beam.TextureMode = Enum.TextureMode.Stretch
				-- A beam moves its picture by one length a second unless told otherwise, and this one pulsed.
				beam.TextureSpeed = 0
			else
				beam.Texture = SMOKE_PICTURE
				beam.TextureMode = Enum.TextureMode.Wrap
				beam.TextureLength = look.beamWidth * share * 2
				beam.TextureSpeed = if isStill then 0 else 2.4 / (layer - GLOWS + 1)
			end
			beam.Enabled = false
			beam.Parent = top
			table.insert(beams, beam)
		end
	end

	local embers: ParticleEmitter? = nil
	if look.embers > 0 then
		local emitter = Instance.new("ParticleEmitter")
		emitter.Enabled = false
		emitter.Texture = SPARK_PICTURE
		emitter.Color = ColorSequence.new(pale)
		emitter.LightEmission = 1
		emitter.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.3, 0.7),
			NumberSequenceKeypoint.new(1, 0),
		})
		emitter.Lifetime = NumberRange.new(1, 2.2)
		emitter.Rate = count(look.embers)
		emitter.Speed = NumberRange.new(3, 8)
		emitter.SpreadAngle = Vector2.new(70, 70)
		emitter.Acceleration = Vector3.yAxis * 3
		emitter.EmissionDirection = Enum.NormalId.Front
		emitter.Parent = top
		embers = emitter
	end

	-- Roblox only loads a picture for the first puff that uses it, and that takes up to 0.13 seconds, as in a recording. So
	-- each one is there from the start, too small and too clear to see, and the hits come on time.
	for _, picture in FxImages do
		local early = Instance.new("ParticleEmitter")
		early.Texture = picture
		early.Size = NumberSequence.new(0.05)
		early.Transparency = NumberSequence.new(0.99)
		early.Lifetime = NumberRange.new(0.2)
		early.Rate = 10
		early.Speed = NumberRange.new(0)
		early.Parent = top
	end

	local thrown: { Thrown } = {}
	local function throw(part: Part, speed: number, up: number, lasts: number, born: number)
		part.Transparency = 1
		local angle = random:NextNumber(0, 2 * math.pi)
		table.insert(thrown, {
			part = part,
			born = born,
			lasts = lasts,
			height = mouth,
			up = up,
			along = Vector3.new(math.cos(angle), 0, math.sin(angle)) * speed,
			spin = random:NextUnitVector() * random:NextNumber(3, 9),
		})
	end
	local force = 0.7 + strength * 0.22
	for at = 1, count(look.sparks) do
		local spark = make(Enum.Material.Neon, if at % 3 == 0 then pale else color)
		spark.Name = "Spark"
		-- Most fly at once, and the rest spit out after.
		local born = times.burst + (if at % 4 == 0 then random:NextNumber(0.1, 1.4) else 0)
		local up = random:NextNumber(10, 32) * force
		throw(spark, random:NextNumber(4, 24) * force, up, random:NextNumber(0.9, 1.9), born)
	end
	for at = 1, count(look.chunks) do
		local chunk = make(Enum.Material.SmoothPlastic, SCRAP[at % #SCRAP + 1])
		if at % 2 == 0 then
			chunk.Shape = Enum.PartType.Wedge
		end
		chunk.Size = Vector3.new(random:NextNumber(0.4, 1.2), random:NextNumber(0.1, 0.25), random:NextNumber(0.4, 1.1))
		throw(chunk, random:NextNumber(5, 13) * force, random:NextNumber(12, 22), math.huge, times.burst)
	end

	local bolts: { Bolt } = {}
	for _ = 1, if isSteady then 0 else count(look.bolts) do
		local bolt: Bolt = { spots = {}, beams = {}, at = -1 }
		for _ = 1, TRUNK + 1 + #BRANCHES * TWIGS do
			local corner = spotAt(mouth)
			corner.Name = "Bolt"
			table.insert(bolt.spots, corner)
		end
		-- One piece between two corners. The thickness is a share of the whole.
		local function link(from: Attachment, to: Attachment, thick: number, thin: number)
			for layer, wide in BOLT_WIDTHS do
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = from, to
				beam.FaceCamera = true
				beam.Segments = 1
				beam.Width0, beam.Width1 = wide * thick, wide * thin
				beam.Color = ColorSequence.new(if layer == 1 then Color3.new(1, 1, 1) else color)
				beam.Transparency = NumberSequence.new(BOLT_CLEAR[layer])
				beam.LightEmission = 0.6
				beam.LightInfluence = 0
				beam.Brightness = PlayerSettings.flash(2)
				beam.ZOffset = if layer == 1 then 0.2 else 0
				beam.Enabled = false
				beam.Parent = from
				table.insert(bolt.beams, beam)
			end
		end
		local function thick(at: number): number
			return 1 - 0.75 * at / TRUNK
		end
		for at = 1, TRUNK do
			link(bolt.spots[at], bolt.spots[at + 1], thick(at - 1), thick(at))
		end
		for number, start in BRANCHES do
			local last, full = bolt.spots[start + 1], 0.6 * thick(start)
			for at = 1, TWIGS do
				local corner = bolt.spots[TRUNK + 1 + (number - 1) * TWIGS + at]
				link(last, corner, full * (1 - 0.8 * (at - 1) / TWIGS), full * (1 - 0.8 * at / TWIGS))
				last = corner
			end
		end
		table.insert(bolts, bolt)
	end
	-- Runs from the open crate to somewhere on the deck or in the air.
	local function strike(bolt: Bolt, reach: number)
		local angle = random:NextNumber(0, 2 * math.pi)
		local height = if random:NextNumber() < 0.55 then 0.2 else random:NextNumber(8, 22)
		local from = root * Vector3.new(0, mouth, 0)
		local to = root * Vector3.new(math.cos(angle) * reach, height, math.sin(angle) * reach * 0.7)
		-- Never into the deck.
		local lowest = root.Position.Y + 0.2
		local function put(corner: Attachment, place: Vector3)
			corner.Position = Vector3.new(place.X, math.max(place.Y, lowest), place.Z)
		end
		local first, second = random:NextUnitVector() * BENDS, random:NextUnitVector() * BENDS
		for at = 0, TRUNK do
			local share = at / TRUNK
			local bend = if share < 1 / 3
				then first * share * 3
				elseif share < 2 / 3 then first:Lerp(second, share * 3 - 1)
				else second * (3 - share * 3)
			local jump = if at == 0 or at == TRUNK then 0 else CORNERS
			put(bolt.spots[at + 1], from:Lerp(to, share) + bend + random:NextUnitVector() * jump)
		end
		for number, start in BRANCHES do
			local place = bolt.spots[start + 1].Position
			local way = ((to - from).Unit + random:NextUnitVector() * 0.9) * (to - from).Magnitude * 0.1
			for at = 1, TWIGS do
				place += way + random:NextUnitVector() * CORNERS * 0.7
				put(bolt.spots[TRUNK + 1 + (number - 1) * TWIGS + at], place)
			end
		end
	end

	local function play(name: string, volume: number, speed: number)
		local own = ReplicatedStorage:FindFirstChild(name)
		local sound = if own and own:IsA("Sound") then own:Clone() else Instance.new("Sound")
		if sound.SoundId == "" then
			sound.SoundId = STAND_IN
			sound.PlaybackSpeed = speed
		end
		sound.Volume = volume
		sound.Parent = top
		sound:Play()
	end

	local floor = CFrame.lookAlong(root.Position + Vector3.yAxis * 0.2, Vector3.yAxis, Vector3.zAxis)
	-- No more lightning once the part is there. The crate is below the picture then, so only loose ends of it would show.
	local quiet = if times.show > times.burst then times.show else times.burst + 1.6
	local rattle = GameSound.rattle(grade)
	local hasLanded, hasRattled, hasBurst = false, false, false
	local function update(now: number)
		if now >= times.land and not hasLanded then
			hasLanded = true
			Bursts.show(Celebration.landing(grade), floor, 1, nil)
			-- The show that thanks a buyer starts after this and has no crate.
			if now < times.land + LATE and not GameSounds.play("CrateLand") then
				play("CrateLand", 0.8, 0.45)
			end
		end
		if now >= times.rattle and not hasRattled then
			hasRattled = true
			if now < times.rattle + LATE then
				GameSounds.play(rattle)
			end
		end
		local since = now - times.burst
		if since >= 0 and not hasBurst then
			hasBurst = true
			-- A quick opening bursts before the knocks are over.
			GameSounds.stop(rattle)
			local rgb = { color.R * 255, color.G * 255, color.B * 255 }
			Bursts.show(Celebration.burst(grade, rgb, lightShare), top.CFrame, 1, { floor = floor })
			-- A rarer part sounds deeper and louder.
			if not GameSounds.play(GameSound.crate(grade)) then
				play("CrateBurst", 0.8 + 0.3 * strength, 0.45 - 0.07 * strength)
			end
		end
		local knocked, glow = Celebration.knocked(times, look.knocks, now), Celebration.glow(times, now)
		local breath = Celebration.breath(times, now)
		local tint = Color3.new(1, 1, 1):Lerp(color, Celebration.tint(times, now))
		local flicker = if isSteady then 1 else 0.88 + 0.12 * math.sin(now * 37) * math.sin(now * 23)
		-- Whoever asked for less gets one light that grows instead of a flash with each knock.
		local leaks = if isSteady then Celebration.charge(times, now) * (1 - breath) else knocked.light
		-- Not much of it after the burst: the white floor turned into a bright pink sheet. It goes down once more when the
		-- part is there, so that the part stands out.
		local settled = 0.3 - 0.1 * math.clamp((now - times.show) / 0.6, 0, 1)
		local shine = look.light * lightShare * (if since < 0 then leaks * 0.25 else glow * settled) * flicker
		lamp.Brightness = PlayerSettings.flash(shine)
		lamp.Color = tint
		-- Each knock lights up a few more strips. They go out while the crate holds its breath.
		for at, strip in rim do
			local lit = math.clamp(knocked.near * #rim - at + 1, 0, 1) * (1 - breath)
			strip.Color = tint:Lerp(Color3.new(), 0.75 * (1 - math.max(lit, glow)))
		end

		for layer, beam in beams do
			beam.Enabled = since >= 0 and glow > 0
			-- The tallest beam reaches the roof. The others thin out on the way up, which the glow does by itself.
			local clear = 1 - BEAM_LIGHTS[layer] * glow * flicker * Celebration.column(times, now)
			local high = if layer <= GLOWS or strength == #Celebration.looks then clear else 1
			beam.Transparency = NumberSequence.new(math.clamp(clear, 0, 1), math.clamp(high, 0, 1))
		end
		if since >= 0 then
			local grown = if isStill then 1 else math.min(1, since * 7)
			beamTop.CFrame = floor.Rotation + root.Position + Vector3.yAxis * (mouth + look.beam * grown)
			local half = look.beam * grown / 2
			local reach = look.beam * grown * (if strength == #Celebration.looks then ROOF_REACH else REACH)
			glowTop.CFrame = floor.Rotation + root.Position + Vector3.yAxis * (mouth + half + reach)
			glowEnd.CFrame = floor.Rotation + root.Position + Vector3.yAxis * (mouth + half - reach)
		end
		if embers then
			embers.Enabled = since >= 0 and now < times.ends - 1.2
		end

		local camera = workspace.CurrentCamera
		local moved: { BasePart }, poses: { CFrame } = {}, {}
		if not isStill then
			local dip = Celebration.dip(times, look.knocks, now)
			for at, piece in pad do
				table.insert(moved, piece)
				table.insert(poses, lies[at] - Vector3.yAxis * dip)
			end
		end
		for _, piece in thrown do
			local age = now - piece.born
			local isSpark = piece.lasts < math.huge
			if age < 0 or age > piece.lasts then
				piece.part.Transparency = 1
				continue
			end
			local keep = if isSpark then SPARK_KEEPS else SCRAP_KEEPS
			local height, up, along = Celebration.thrown(piece.height, piece.up, PULL, keep, SLIDES, age)
			local place = root.Position + piece.along * along + Vector3.yAxis * (height + 0.2)
			if isSpark then
				-- Stretched along its flight, and thinner as it cools.
				local left = 1 - age / piece.lasts
				local flight = piece.along + Vector3.yAxis * up
				piece.part.Size = Vector3.new(0.1 * left + 0.02, 0.1 * left + 0.02, 0.3 + flight.Magnitude * 0.045)
				table.insert(poses, CFrame.lookAlong(place, flight))
				-- One that flew right past the view covered a third of the screen as a flat red shape.
				local isNear = camera ~= nil and (place - camera.CFrame.Position).Magnitude < CLOSEST
				piece.part.Transparency = if isNear then 1 else 1 - math.min(1, left * 2)
			else
				-- It stops turning once it lies still.
				local turned = math.min(age, 1.6)
				table.insert(
					poses,
					CFrame.new(place) * CFrame.fromAxisAngle(piece.spin.Unit, piece.spin.Magnitude * turned)
				)
				piece.part.Transparency = 0
			end
			table.insert(moved, piece.part)
		end
		workspace:BulkMoveTo(moved, poses, Enum.BulkMoveMode.FireCFrameChanged)

		for at, bolt in bolts do
			local beat = now + at * 0.17
			local isOn = (since < 0 and knocked.light > 0.35 and at <= 2)
				or (since > 0 and now < quiet and beat % 0.43 < 0.2)
			if isOn and now - bolt.at >= BOLT_EVERY then
				bolt.at = now
				strike(bolt, if since > 0 then random:NextNumber(12, 21) else random:NextNumber(7, 10))
			end
			for _, beam in bolt.beams do
				beam.Enabled = isOn
			end
		end
	end
	local function destroy()
		-- The player may skip a crate that still rattles.
		GameSounds.stop(rattle)
		folder:Destroy()
		top:Destroy()
		beamTop:Destroy()
		glowTop:Destroy()
		glowEnd:Destroy()
		for _, bolt in bolts do
			for _, corner in bolt.spots do
				corner:Destroy()
			end
		end
	end
	return { update = update, destroy = destroy }
end

return CrateBurst
