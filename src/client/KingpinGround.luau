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
local ROCK, ROD = Color3.fromHex("8D8580"), Color3.fromHex("3A2A24")
local RISING_ROCK = Color3.fromHex("4A4648")
-- How many rocks lie around, how many of them share one shape, how many rods there are and how many stones rise.
local ROCKS, ROCKS_PER_SHAPE, RODS, RISING = 240, 80, 14, 130

export type Ground = {
	group: Folder,
	rising: Folder,
	draw: (shot: KingpinShots.Shot, seconds: number, base: CFrame) -> (),
	drawRising: (seconds: number, base: CFrame) -> (),
}

type Stone = { part: MeshPart, middle: Vector3, size: Vector3, was: number? }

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
	for i, mesh in pieces.rim do
		local look = if i == 1 then "ground" else "side"
		local part = FilmKit.piece(kit, FilmKit.name(mesh[1]), look, kit.groundColor, group)
		part.CFrame = kit.frame * CFrame.new(vector(mesh[2]))
	end
	local function stone(mesh: FilmKit.Mesh, look: string, color: Color3, parent: Folder): Stone
		local part = FilmKit.piece(kit, FilmKit.name(mesh[1]), look, color, parent)
		return { part = part, middle = vector(mesh[2]), size = vector(mesh[3]) }
	end
	local rocks: { Stone } = {}
	for i = 0, ROCKS - 1 do
		rocks[i + 1] = stone(pieces.rocks[i // ROCKS_PER_SHAPE + 1], "ground", ROCK, group)
	end
	local rods: { Stone } = {}
	for i = 1, RODS do
		rods[i] = stone(pieces.loose[(i - 1) % #pieces.loose + 1], "metal", ROD, group)
	end
	local rising = FilmKit.group(stage, "Rising")
	local risers: { Stone } = {}
	for i = 1, RISING do
		risers[i] = stone(pieces.rocks[2], "ground", RISING_ROCK, rising)
	end

	-- Under the slabs: dark, with light in the cracks.
	local card = FilmKit.part()
	card.Transparency = 1
	card.CastShadow = false
	card.Size = Vector3.new(104, 0.05, 104)
	card.CFrame = kit.frame * CFrame.new(0, 0.55, 0)
	card.Parent = group
	local underFace = FilmKit.face(card, Enum.NormalId.Top, 1024, 1024)
	underFace.Brightness = 2
	underFace.MaxDistance = 1e5
	local under = FilmKit.image(kit.picture("crater-heat"), underFace)
	FilmKit.dot(stage, "crater-heat")

	-- Places stones by their tracks. One that is too small to see is put away. `step` is how much its size has to
	-- change before it is sized again.
	local function scatter(
		stones: { Stone },
		places: FilmTracks.Track,
		turns: FilmTracks.Track,
		sizes: FilmTracks.Track,
		x: number,
		base: CFrame,
		step: number
	)
		for i, one in stones do
			local size = FilmTracks.at(sizes, x, i - 1)
			if size < 0.02 then
				move(one.part, away)
			else
				if math.abs((one.was or 0) - size) > step then
					one.was = size
					one.part.Size = one.size * size
				end
				local pose =
					FilmTracks.pose(FilmTracks.vec(places, x, (i - 1) * 3), FilmTracks.turn(turns, x, (i - 1) * 4))
				move(one.part, base * pose * CFrame.new(one.middle * size))
			end
		end
	end

	local function draw(shot: KingpinShots.Shot, seconds: number, base: CFrame)
		local isBroken = seconds >= HIT and seconds < BROKEN_UNTIL
		FilmKit.show(stage, group, isBroken)
		if not isBroken then
			return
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
		scatter(rocks, track.rocksp, track.rocksq, track.rockss, x, base, 0.01)
		scatter(rods, track.loosep, track.looseq, track.looses, x, base, 0.01)
		under.ImageColor3 = Color3.new(1, 1, 1):Lerp(Color3.new(0.25, 0.2, 0.2), FilmKit.clamp(1 - heat))
		-- Made for no exposure.
		underFace.Brightness = (0.6 + 2.4 * heat) / 2 ^ Lighting.ExposureCompensation
	end

	return {
		group = group,
		rising = rising,
		draw = draw,
		drawRising = function(seconds, base)
			local own = shots.s_rise
			local track, x = own.track, (seconds - own.a) * own.rate
			scatter(risers, track.risep, track.riseq, track.rises, x, base, 0.02)
		end,
	}
end

return KingpinGround
