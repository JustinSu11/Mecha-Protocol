--!strict
-- The moon that the crate film shoots apart: a solid model in 46 pieces with fire, smoke and rocks between them. Nothing here
-- is a picture of a breaking moon, because Justin turned that down on 2026-12-24. `MoonBreak` holds how each piece flies, worked
-- out once in Blender's physics, so it looks the same on every device.
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateFilm = require(Shared:WaitForChild("CrateFilm"))
local MoonBreak = require(Shared:WaitForChild("MoonBreak"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local FilmPictures = require(script.Parent:WaitForChild("FilmPictures"))

local FilmMoon = {}

local V, CF, turned = Vector3.new, CFrame.new, CFrame.Angles
local share, smooth, early = CrateFilm.share, CrateFilm.smooth, CrateFilm.early
local hex = Color3.fromHex
local WHITE, GOLD, EMBER = Color3.new(1, 1, 1), hex("FFC460"), hex("FF6A24")

-- How bright the rock inside glows, in red, green and blue: in the cracks, when it bursts, and once it has cooled. Above 1 it
-- shines.
local CRACKS, HOT, COOLED = V(15, 5.6, 1.8), V(6.5, 5, 4.2), V(1.7, 1.6, 1.6)
-- It draws together for this long before it bursts, in seconds.
FilmMoon.GASPS = 0.22
-- How long the burst takes to reach the mech.
FilmMoon.ARRIVES = 0.5
-- The ring of the burst ends this many radii out.
local RING, RING_PIECES = 5.4, 36
-- What the loose rocks are made of: the smallest pieces.
local LOOSE = 7

-- The fires: where each is, in radii from the middle, with +z toward the mech, how big, when it starts and how long it burns.
type Fire = { x: number, y: number, z: number, size: number, starts: number, lasts: number }
local FIRES: { Fire } = {
	{ x = -0.12, y = 0.06, z = 0.2, size = 2.2, starts = 0, lasts = 1.95 },
	{ x = 0.6, y = 0.42, z = -0.4, size = 1.4, starts = 0.05, lasts = 2.3 },
	{ x = -0.7, y = -0.32, z = 0, size = 1.35, starts = 0.1, lasts = 2.2 },
	{ x = 0.3, y = -0.7, z = 0.1, size = 1.2, starts = 0.16, lasts = 2.3 },
	{ x = -0.45, y = 0.72, z = -0.2, size = 1.25, starts = 0.2, lasts = 2 },
	{ x = 1, y = -0.3, z = -0.2, size = 1, starts = 0.4, lasts = 2 },
	{ x = -1.15, y = 0.3, z = -0.1, size = 0.95, starts = 0.55, lasts = 2 },
	-- What still blows up in the last pictures.
	{ x = 0.1, y = 0.05, z = -0.3, size = 1.7, starts = 1.45, lasts = 2.4 },
	{ x = -0.8, y = 0.5, z = 0.2, size = 0.95, starts = 2.3, lasts = 1.9 },
	{ x = 0.75, y = 0.6, z = 0, size = 1.15, starts = 2.8, lasts = 2 },
	{ x = -0.35, y = -0.3, z = 0.3, size = 1.1, starts = 3.4, lasts = 2 },
	{ x = 0.45, y = 0.2, z = 0.2, size = 1, starts = 4.1, lasts = 1.9 },
	{ x = -0.95, y = 0.15, z = -0.2, size = 1.1, starts = 4.8, lasts = 1.9 },
}
-- Fire that shoots out of the cracks before it breaks: where each comes out, in radii from the middle with +z toward the mech, how
-- fast it is in radii per second, and when it starts while the shot burns into the moon.
type Jet = { x: number, y: number, fast: number, starts: number }
local JETS: { Jet } = {
	{ x = 0.3, y = 0.34, fast = 1.5, starts = 0.22 },
	{ x = -0.58, y = 0.36, fast = 1.9, starts = 0.34 },
	{ x = 0.02, y = -0.52, fast = 1.3, starts = 0.44 },
	{ x = 0.72, y = -0.06, fast = 2.2, starts = 0.54 },
	{ x = -0.42, y = -0.44, fast = 1.6, starts = 0.64 },
	{ x = 0.16, y = 0.82, fast = 2.4, starts = 0.72 },
	{ x = 0.52, y = -0.62, fast = 1.9, starts = 0.8 },
}
-- How fast the whole moon turns until the shot hits it, in degrees per second, and around which way.
local TURNS, AXIS = 3.4, Vector3.new(0.3, 1, 0.12).Unit
-- How bright its crust is. At 1 the side in the sun is plain white, without a crater left to see.
local CRUST = Vector3.new(0.74, 0.73, 0.8)

export type Moon = {
	-- Call it once a frame, after the camera. `cracked` goes from 0 to 1 while the shot burns into it, `broken` is how many seconds
	-- ago it broke, below 0 while it is whole, and `ahead` is how long until the shot hits it.
	show: (eye: Vector3, cracked: number, broken: number, ahead: number) -> (),
	-- Where the shot hits it.
	hole: Vector3,
}

-- A solid piece. Its rock can glow brighter than white.
local function solid(parent: Instance, mesh: string, picture: string, size: number): (Part, SpecialMesh)
	local part = FilmKit.block(parent, Vector3.one, CFrame.identity, WHITE, Enum.Material.Slate)
	local shape = Instance.new("SpecialMesh")
	shape.MeshType = Enum.MeshType.FileMesh
	shape.MeshId, shape.TextureId = mesh, picture
	shape.Scale = Vector3.one * size
	shape.Parent = part
	return part, shape
end

-- One of its loose rocks for another place of the film, `size` studs big, without the glow.
function FilmMoon.rock(parent: Instance, index: number, size: number): BasePart
	local like = MoonBreak.pieces[#MoonBreak.pieces - index % LOOSE]
	local rock, shape = solid(parent, FilmPictures.mesh(`{like.name}-rock`), FilmPictures.moonRock, size)
	shape.VertexColor = COOLED * 0.8
	return rock
end

-- `middle` is where it stands, with its back (+Z) toward the mech, and `hole` where the shot hits it, in radii.
function FilmMoon.new(
	parent: Instance,
	middle: CFrame,
	radius: number,
	hole: Vector2,
	color: Color3,
	isLight: boolean
): Moon
	local folder = Instance.new("Folder")
	folder.Name = "Moon"
	folder.Parent = parent
	local random = Random.new(7)
	local parts: { BasePart }, frames: { CFrame } = {}, {}
	local rocks: { SpecialMesh } = {}

	-- ---------- the pieces, and the smoke that some of them pull behind them
	type Piece = { data: MoonBreak.Piece, rest: Vector3, spin: Vector3, first: number, last: number }
	local pieces: { Piece } = {}
	local smokes: { ParticleEmitter } = {}
	for index, data in MoonBreak.pieces do
		local rock, glow = solid(folder, FilmPictures.mesh(`{data.name}-rock`), FilmPictures.moonRock, radius)
		table.insert(parts, rock)
		table.insert(rocks, glow)
		local first = #parts
		if data.crust then
			local crust, shade = solid(folder, FilmPictures.mesh(`{data.name}-crust`), FilmPictures.moonCrust, radius)
			shade.VertexColor = CRUST
			table.insert(parts, crust)
		end
		table.insert(pieces, {
			data = data,
			rest = V(data.rest[1], data.rest[2], data.rest[3]),
			spin = random:NextUnitVector() * random:NextNumber(0.12, 0.34),
			first = first,
			last = #parts,
		})
		local _, _, near = MoonBreak.sample(data, 1.2)
		-- Smoke right in front of the camera would only be a blur.
		if index % 3 == 2 and near < 0.4 and not isLight then
			local smoke = Instance.new("ParticleEmitter")
			smoke.Enabled = false
			smoke.Texture = FilmPictures.puff
			smoke.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8
			smoke.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
			smoke.Rate = 26
			smoke.Lifetime = NumberRange.new(0.9, 1.5)
			smoke.Speed = NumberRange.new(0, 60)
			smoke.SpreadAngle = Vector2.new(180, 180)
			smoke.Rotation = NumberRange.new(0, 360)
			smoke.RotSpeed = NumberRange.new(-30, 30)
			smoke.Size = NumberSequence.new(radius * 0.26, radius * 0.5)
			smoke.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.1),
				NumberSequenceKeypoint.new(0.5, 0.25),
				NumberSequenceKeypoint.new(1, 1),
			})
			smoke.LightEmission, smoke.LightInfluence, smoke.Brightness = 0.2, 0, 1.4
			smoke.Parent = rock
			table.insert(smokes, smoke)
		end
	end

	-- ---------- hundreds of studs of loose rock, some with a burning tail
	type Rock = { from: Vector3, way: Vector3, fast: number, spin: Vector3, first: number }
	local loose: { Rock } = {}
	local tails: { Trail } = {}
	for index = 1, if isLight then 26 else 84 do
		local like = MoonBreak.pieces[#MoonBreak.pieces - index % LOOSE]
		local size = radius * (0.12 + 0.34 * random:NextNumber() ^ 2)
		local rock, glow = solid(folder, FilmPictures.mesh(`{like.name}-rock`), FilmPictures.moonRock, size)
		table.insert(parts, rock)
		table.insert(rocks, glow)
		local out = random:NextUnitVector()
		-- Most of them fly across the picture, and few straight at the camera or away from it.
		local way = (out * V(1, 0.85, 0.45)).Unit
		table.insert(loose, {
			from = out * random:NextNumber(0.25, 0.9),
			way = way,
			fast = random:NextNumber(0.9, 3.1),
			spin = random:NextUnitVector() * random:NextNumber(1, 7),
			first = #parts,
		})
		if index % 5 == 0 and not isLight then
			local a, b = Instance.new("Attachment"), Instance.new("Attachment")
			a.Position, b.Position = V(0, size * 0.09, 0), V(0, -size * 0.09, 0)
			a.Parent, b.Parent = rock, rock
			local tail = Instance.new("Trail")
			tail.Enabled = false
			tail.Attachment0, tail.Attachment1 = a, b
			tail.FaceCamera = true
			tail.Lifetime = 0.55
			tail.Color = ColorSequence.new(hex("FFE2A0"), EMBER)
			tail.Transparency = NumberSequence.new(0.1, 1)
			tail.WidthScale = NumberSequence.new(1, 0.15)
			tail.LightEmission, tail.LightInfluence, tail.Brightness = 0.8, 0, 3
			tail.Parent = rock
			table.insert(tails, tail)
		end
	end

	-- ---------- fire, light and the ring
	local fires: { FilmKit.Flip } = {}
	local fireTurns: { number } = {}
	for index, _ in FIRES do
		if not isLight or index % 2 == 1 then
			fires[index] = FilmKit.flip(folder, FilmPictures.fireball, 4, 2.2)
			fireTurns[index] = random:NextNumber(0, math.pi * 2)
		end
	end
	-- Each jet comes out of a fire of its own that boils on the crack.
	local jets: { ParticleEmitter }, roots: { FilmKit.Flip } = {}, {}
	for index, jet in JETS do
		local up = math.sqrt(math.max(1 - jet.x ^ 2 - jet.y ^ 2, 0))
		local out = V(jet.x, jet.y, up)
		local mouth = FilmKit.block(folder, Vector3.one, CFrame.identity, WHITE)
		mouth.Transparency = 1
		-- Its top points out of the moon, and more to the side than at the mech.
		local way = (middle:VectorToWorldSpace(out * V(1.5, 1.5, 0.7))).Unit
		mouth.CFrame = CFrame.lookAlong((middle * CF(out * radius * 0.97)).Position, way) * turned(-math.pi / 2, 0, 0)
		local fire = Instance.new("ParticleEmitter")
		fire.Enabled = false
		fire.Texture = FilmPictures.puff
		fire.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8
		fire.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		fire.EmissionDirection = Enum.NormalId.Top
		fire.Rate = if isLight then 18 else 44
		fire.Lifetime = NumberRange.new(0.4, 0.75)
		fire.Speed = NumberRange.new(jet.fast * radius * 0.75, jet.fast * radius * 1.15)
		fire.Drag = 1.6
		fire.SpreadAngle = Vector2.new(9, 9)
		fire.Rotation = NumberRange.new(0, 360)
		fire.RotSpeed = NumberRange.new(-90, 90)
		fire.Size = NumberSequence.new(radius * 0.1, radius * 0.34)
		fire.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.6, 0.12),
			NumberSequenceKeypoint.new(1, 1),
		})
		fire.LightEmission, fire.LightInfluence, fire.Brightness = 0.3, 0, 2.6
		fire.Parent = mouth
		jets[index] = fire
		roots[index] = FilmKit.flip(folder, FilmPictures.fireball, 4, 3)
	end
	local crater = FilmKit.flip(folder, FilmPictures.fireball, 4, 3)
	local heart = FilmKit.card(folder, FilmPictures.glow, hex("FFF2D8"), 4)
	local glow = FilmKit.card(folder, FilmPictures.glow, hex("FF8A3C"), 1.5)
	local rays = FilmKit.card(folder, FilmPictures.rays, hex("FFD9A0"), 2)
	local embers, emberBox = FilmKit.air(folder, middle, Vector3.one * radius * 0.8, {
		image = FilmPictures.glow,
		color = GOLD,
		lasts = NumberRange.new(0.8, 2.6),
		speed = NumberRange.new(300, 1700),
		from = 22,
		to = 4,
		clear = 0,
		spread = 180,
		drag = 1.3,
		glows = 1,
		isStreak = true,
		isSudden = true,
	})
	emberBox.CFrame = middle

	-- The ring lies in a plane that goes through the clouds right below the mech, so it passes under its feet.
	local hub = FilmKit.block(folder, Vector3.one, middle * turned(0.075, 0, 0.16), WHITE)
	hub.Transparency = 1
	type Band = { points: { Attachment }, beams: { Beam }, wide: number, late: number }
	local bands: { Band } = {}
	for order, tint in { WHITE, color } do
		local band: Band = { points = {}, beams = {}, wide = if order == 1 then 34 else 130, late = 0.03 * (order - 1) }
		for index = 1, RING_PIECES do
			local point = Instance.new("Attachment")
			point.Parent = hub
			band.points[index] = point
		end
		for index = 1, RING_PIECES do
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = band.points[index], band.points[index % RING_PIECES + 1]
			beam.Texture = FilmPictures.Action.beam
			beam.TextureMode, beam.TextureLength, beam.TextureSpeed = Enum.TextureMode.Static, 500, 2
			beam.Color = ColorSequence.new(tint)
			beam.LightEmission, beam.LightInfluence, beam.Brightness = if order == 1 then 1 else 0.3, 0, 2.6
			beam.FaceCamera = true
			beam.Segments = 1
			beam.Transparency = NumberSequence.new(1)
			beam.Parent = hub
			table.insert(band.beams, beam)
		end
		table.insert(bands, band)
	end

	local holeAt = V(hole.X, hole.Y, math.sqrt(math.max(1 - hole.X ^ 2 - hole.Y ^ 2, 0)))
	local burst = false
	local function show(eye: Vector3, cracked: number, broken: number, ahead: number)
		local isWhole = broken < 0
		local age = math.max(broken, 0)
		-- It bursts at full speed and then flies on, heavy and slow.
		local time = if isWhole then cracked - 1 else 0.6 * age + 0.3 * (1 - math.exp(-age * 5))
		local gasp = if isWhole then math.sin(math.pi * 0.5 * share(-FilmMoon.GASPS, 0, broken)) else 0
		-- It turns until the shot hits it. Then the shot pushes it back, and it trembles harder and harder.
		local stands = middle
		if isWhole then
			local shakes = 0.007 * radius * cracked
			stands *= CF(
				shakes * math.sin(broken * 61),
				shakes * math.sin(broken * 73 + 1),
				-0.05 * radius * early(share(0, 0.5, cracked))
			) * CFrame.fromAxisAngle(AXIS, -math.rad(TURNS) * math.max(ahead, 0))
		end
		for _, piece in pieces do
			local x, y, z, qx, qy, qz, qw = MoonBreak.sample(piece.data, time)
			local at = V(x, y, z)
			if isWhole then
				-- The cracks open wider than in the simulation, so their light shows from far away.
				at = (piece.rest + (at - piece.rest) * 1.9) * (1 - 0.022 * gasp)
			end
			local frame = stands * CF(at.X * radius, at.Y * radius, at.Z * radius, qx, qy, qz, qw)
			if not isWhole then
				-- The simulation comes to rest, but nothing slows a piece of a moon down.
				frame *= turned(piece.spin.X * age, piece.spin.Y * age, piece.spin.Z * age)
			end
			for index = piece.first, piece.last do
				frames[index] = frame
			end
		end
		for index, rock in loose do
			local swings = rock.spin * (age * 0.7 + 0.5 * (1 - math.exp(-age * 3)))
			-- A part of them already flies out of the hole while the shot burns into it.
			local flies = if isWhole and index % 3 == 0 then cracked - 0.08 - 0.7 * index / #loose else 0
			if flies > 0 then
				local out = (holeAt + rock.way * V(1, 1, 0.3) * 1.1).Unit
				swings += rock.spin * flies * 2
				frames[rock.first] = middle
					* CF((holeAt + out * rock.fast * 0.9 * flies - Vector3.yAxis * 0.3 * flies * flies) * radius)
					* turned(swings.X, swings.Y, swings.Z)
				continue
			end
			local far = rock.fast * ((1 - math.exp(-age * 2.4)) * 0.62 + age * 0.13)
			local at = rock.from + rock.way * far - Vector3.yAxis * 0.03 * age * age
			frames[rock.first] = middle
				* CF(at * radius * (if isWhole then 0.6 else 1))
				* turned(swings.X, swings.Y, swings.Z)
		end
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)

		local heat = if isWhole
			then COOLED:Lerp(CRACKS, share(0, 0.25, cracked)) * (1 + 0.6 * gasp)
			else COOLED:Lerp(HOT, math.exp(-age * 1.5))
		for _, one in rocks do
			one.VertexColor = heat
		end

		-- Fire out of the hole and the cracks.
		local toEye = FilmKit.facing(middle * (holeAt * radius), eye)
		local burns = share(0.02, 0.2, cracked)
		if isWhole and burns > 0 then
			local size = radius * (0.34 + 0.3 * cracked) * burns
			-- Back and forth through the hottest moments, so it boils without a jump.
			local boils = math.abs(cracked * 3 % 2 - 1)
			crater.set(toEye * CF(0, 0, 30) * turned(0, 0, cracked * 2), size, size, 0.07 + 0.12 * boils, 0)
		else
			crater.set(middle, 1, 1, 0, 1)
		end
		for index, jet in JETS do
			local runs = share(jet.starts, 1, cracked)
			local isOn = isWhole and runs > 0
			jets[index].Enabled = isOn
			local mouth = V(jet.x, jet.y, math.sqrt(math.max(1 - jet.x ^ 2 - jet.y ^ 2, 0))) * radius * 1.01
			local root = radius * (0.2 + 0.05 * (index % 3)) * early(share(0, 0.3, runs))
			local boils = math.abs((cracked * 3 + index * 0.37) % 2 - 1)
			roots[index].set(
				FilmKit.facing(stands * mouth, eye) * turned(0, 0, index * 1.7 + cracked * 2),
				math.max(root, 1),
				math.max(root, 1),
				0.07 + 0.14 * boils,
				if isOn then 0 else 1
			)
		end
		for index, fire in FIRES do
			local flip = fires[index]
			if flip then
				local runs = (age - fire.starts) / fire.lasts
				local isOn = not isWhole and runs >= 0 and runs < 1
				-- It keeps growing and drifts out with the pieces around it.
				local out = 1 + 0.5 * early(math.clamp(runs, 0, 1))
				local size = fire.size * radius * (0.72 + 0.4 * early(math.clamp(runs, 0, 1)))
				flip.set(
					FilmKit.facing(middle * (V(fire.x, fire.y, fire.z) * out * radius), eye)
						* turned(0, 0, fireTurns[index] + 0.25 * runs),
					math.min(size, 2040),
					math.min(size, 2040),
					-- It burns for a long time and turns to smoke quickly.
					0.42 * share(0, 0.66, runs) + 0.5 * share(0.66, 1, runs),
					if isOn then smooth(share(0.7, 1, runs)) else 1
				)
			end
		end
		local shine = radius * 2.6
		heart.set(toEye * CF(0, 0, 60), shine, shine, if isWhole then 1 else share(0, 0.7, age))
		local behind = FilmKit.facing(middle.Position, eye)
		local shines = if isWhole then 0.35 * cracked else 0.35 + 0.55 * math.exp(-age * 1.2)
		glow.set(behind * CF(0, 0, -radius * 0.9), 2040, 2040, 1 - shines)
		rays.set(
			behind * CF(0, 0, -radius) * turned(0, 0, age * 0.07),
			2040,
			2040,
			if isWhole then 1 else 0.35 + 0.5 * share(0.2, 2.6, age)
		)
		for _, band in bands do
			local runs = share(0, 1.15, age - band.late)
			local isOn = not isWhole and runs > 0 and runs < 1
			local far = radius * (0.5 + (RING - 0.5) * early(runs))
			for index, point in band.points do
				local a = index / RING_PIECES * math.pi * 2
				point.Position = V(math.sin(a) * far, 0, math.cos(a) * far)
			end
			for _, beam in band.beams do
				beam.Enabled = isOn
				if isOn then
					beam.Width0, beam.Width1 = band.wide, band.wide
					beam.Transparency = NumberSequence.new(0.05 + 0.95 * runs ^ 2)
				end
			end
		end

		if not isWhole and not burst then
			burst = true
			embers:Emit(if isLight then 60 else 260)
			for _, tail in tails do
				tail.Enabled = true
			end
		end
		for _, smoke in smokes do
			smoke.Enabled = burst and age > 0.05 and age < 2.4
		end
	end

	-- It has the first seconds of the film to load, because the moon only shows later.
	task.spawn(function()
		ContentProvider:PreloadAsync({ folder })
	end)
	return { show = show, hole = middle * (holeAt * radius) }
end

return FilmMoon
