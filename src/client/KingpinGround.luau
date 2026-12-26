--!strict
-- The ground that the Kingpin crate breaks: slabs, rim, rocks, loose rods, the glowing card under them, and the
-- stones that rise.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FilmTracks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FilmTracks"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local KingpinGround = {}

local vector = FilmKit.vector
local HIT = KingpinShots.HIT

-- The broken ground is gone from here on: the gun is built where there is nothing.
local BROKEN_UNTIL = 17.45
local ROCK, ROD = Color3.fromHex("5F5757"), Color3.fromHex("3A2A24")
local RISING_ROCK = Color3.fromHex("4A4648")
-- How many rocks lie around, how many of them share one shape, how many rods there are and how many stones rise.
local ROCKS, ROCKS_PER_SHAPE, RODS, RISING = 240, 80, 14, 130

-- The stones that rise fly out of the strike and lie there until then. So long they fly, in seconds, from this share of
-- their way on, each in an arch between these heights, and tumble this far.
local FLIGHT, FLIES_FROM, ARCH, TUMBLE = 0.55, 0.25, { 12, 34 }, 5

export type Ground = {
	group: Folder,
	draw: (shot: KingpinShots.Shot, seconds: number, base: CFrame) -> (),
}

-- `was` is how large it is now, as a share of `size`.
type Stone = { part: MeshPart, middle: Vector3, size: Vector3, was: number }

function KingpinGround.new(
	stage: FilmKit.Stage,
	move: FilmKit.Move,
	away: CFrame,
	shots: { [string]: FilmTracks.Shot }
): Ground
	local kit = stage.kit
	local pieces = kit.pieces

	local group = FilmKit.group(stage, "Ground")
	local slabs: { { { part: MeshPart, middle: Vector3 } } } = {}
	for i, one in pieces.slabs do
		local top = FilmKit.piece(kit, FilmKit.name(one.top[1]), "ground", kit.groundColor, group)
		local side = FilmKit.piece(kit, FilmKit.name(one.side[1]), "side", kit.groundColor, group)
		slabs[i] = { { part = top, middle = vector(one.top[2]) }, { part = side, middle = vector(one.side[2]) } }
	end
	-- What lies still once the ground is broken.
	local still: { { part: BasePart, place: CFrame } } = {}
	for i, mesh in pieces.rim do
		local look = if i == 1 then "ground" else "side"
		local part = FilmKit.piece(kit, FilmKit.name(mesh[1]), look, kit.groundColor, group)
		table.insert(still, { part = part, place = kit.frame * CFrame.new(vector(mesh[2])) })
	end
	-- Each one has its size from the start, because hundreds that change it at once cost several frames.
	local landed, rise = shots.s_land.track, shots.s_rise.track
	local function stone(mesh: FilmKit.Mesh, look: string, color: Color3, size: number): Stone
		local part = FilmKit.piece(kit, FilmKit.name(mesh[1]), look, color, group)
		local full = vector(mesh[3])
		part.Size = full * size
		return { part = part, middle = vector(mesh[2]), size = full, was = size }
	end
	local rocks: { Stone } = {}
	for i = 0, ROCKS - 1 do
		local size = FilmTracks.at(landed.rockss, landed.rockss.moments - 1, i)
		rocks[i + 1] = stone(pieces.rocks[i // ROCKS_PER_SHAPE + 1], "ground", ROCK, size)
	end
	local rods: { Stone } = {}
	for i = 1, RODS do
		local size = FilmTracks.at(landed.looses, landed.looses.moments - 1, i - 1)
		rods[i] = stone(pieces.loose[(i - 1) % #pieces.loose + 1], "metal", ROD, size)
	end
	-- The stones that rise, and how large they are and where they lie until then.
	local risers: { Stone }, sizes: { number }, lies: { CFrame } = {}, {}, {}
	for i = 1, RISING do
		sizes[i] = FilmTracks.at(rise.rises, 0, i - 1)
		lies[i] =
			FilmTracks.pose(FilmTracks.vec(rise.risep, 0, (i - 1) * 3), FilmTracks.turn(rise.riseq, 0, (i - 1) * 4))
		risers[i] = stone(pieces.rocks[2], "ground", RISING_ROCK, sizes[i])
	end

	-- Under the slabs: dark, with light in the cracks.
	local card = FilmKit.part()
	card.Transparency = 1
	card.CastShadow = false
	card.Size = Vector3.new(104, 0.05, 104)
	card.Parent = group
	table.insert(still, { part = card, place = kit.frame * CFrame.new(0, 0.55, 0) })
	local underFace = FilmKit.face(card, Enum.NormalId.Top, 1024, 1024)
	underFace.Brightness = 2
	underFace.MaxDistance = 1e5
	local under = FilmKit.image(kit.picture("crater-heat"), underFace)
	FilmKit.dot(stage, "crater-heat")

	-- Until the crate strikes, all of it waits out of sight.
	local all: { BasePart } = {}
	for _, piece in group:GetChildren() do
		if piece:IsA("BasePart") then
			piece.CFrame = away
			table.insert(all, piece)
		end
	end

	-- Places stones by their tracks. One that is too small to see is put away. `step` is how much its size has to
	-- change before it is sized again. Without it a stone keeps its size.
	local function scatter(
		stones: { Stone },
		places: FilmTracks.Track,
		turns: FilmTracks.Track,
		sizes: FilmTracks.Track,
		x: number,
		base: CFrame,
		step: number?
	)
		for i, one in stones do
			local size = FilmTracks.at(sizes, x, i - 1)
			if size < 0.02 then
				move(one.part, away)
			else
				if step and math.abs(one.was - size) > step then
					one.was = size
					one.part.Size = one.size * size
				end
				local pose =
					FilmTracks.pose(FilmTracks.vec(places, x, (i - 1) * 3), FilmTracks.turn(turns, x, (i - 1) * 4))
				move(one.part, base * pose * CFrame.new(one.middle * one.was))
			end
		end
	end
	-- The stones that rise, this long after the strike.
	local function fling(since: number, base: CFrame)
		local passed = FilmKit.clamp(since / FLIGHT)
		local far = 1 - (1 - passed) ^ 2
		for i, one in risers do
			local rests = lies[i]
			local high = FilmKit.mix(ARCH[1], ARCH[2], i * 0.618 % 1) * math.sin(math.pi * passed)
			local share = FilmKit.mix(FLIES_FROM, 1, far)
			local spot = Vector3.new(rests.X * share, rests.Y + high, rests.Z * share)
			local size = sizes[i]
			if one.was ~= size then
				one.was = size
				one.part.Size = one.size * size
			end
			local tumbled = CFrame.Angles(TUMBLE * (1 - far), 0, 0)
			move(one.part, base * CFrame.new(spot) * rests.Rotation * tumbled * CFrame.new(one.middle * size))
		end
	end

	local isLaid = false
	local function draw(shot: KingpinShots.Shot, seconds: number, base: CFrame)
		if seconds < HIT and isLaid then
			isLaid = false
			for _, piece in all do
				move(piece, away)
			end
		end
		if seconds < HIT or seconds >= BROKEN_UNTIL then
			return
		end
		isLaid = true
		for _, one in still do
			move(one.part, one.place)
		end
		local since = seconds - HIT
		local heat = 0.16 + 1.05 * math.exp(-since * 1.7) + 0.03 * math.sin(since * 5.3)
		-- A shot without ground of its own keeps it as "lock" left it.
		local own = shots["s_" .. shot.name]
		local x: number
		if shot.name == "wide" then
			x = (seconds - HIT) * own.rate
		elseif own and own.track.slabsp then
			x = (seconds - own.a) * own.rate
		else
			own = shots.s_lock
			x = own.track.slabsp.moments - 1
		end
		local track = own.track
		for i, halves in slabs do
			local pose = base
				* FilmTracks.pose(
					FilmTracks.vec(track.slabsp, x, (i - 1) * 3),
					FilmTracks.turn(track.slabsq, x, (i - 1) * 4)
				)
			for _, half in halves do
				move(half.part, pose * CFrame.new(half.middle))
			end
		end
		scatter(rocks, track.rocksp, track.rocksq, track.rockss, x, base)
		scatter(rods, track.loosep, track.looseq, track.looses, x, base)
		if shot.name == "rise" then
			scatter(
				risers,
				rise.risep,
				rise.riseq,
				rise.rises,
				(seconds - shots.s_rise.a) * shots.s_rise.rate,
				base,
				0.02
			)
		else
			fling(since, base)
		end
		under.ImageColor3 = Color3.new(1, 1, 1):Lerp(Color3.new(0.25, 0.2, 0.2), FilmKit.clamp(1 - heat))
		-- Made for no exposure.
		underFace.Brightness = (0.6 + 2.4 * heat) / 2 ^ Lighting.ExposureCompensation
	end

	return {
		group = group,
		draw = draw,
	}
end

return KingpinGround
