--!strict
-- The Kingpin crate that opens: its case, pistons, cables, gas struts and the pieces that glow.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FilmTracks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FilmTracks"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local KingpinCrate = {}

local vector = FilmKit.vector

local GOLD, STEEL = Color3.fromHex("E8AD48"), Color3.fromHex("C2C6D0")
local DARK, BLACK = Color3.fromHex("2B2D36"), Color3.fromHex("33363E")
local CABLE = Color3.fromHex("4A4C58")
-- The strips of light, off, high above the yard and in it, and the stones, off and on.
local GLOW_OFF = Color3.fromHex("2A0608")
local GLOW_HIGH, GLOW_LOW = Color3.fromHex("9A7038"), Color3.fromHex("924E4F")
local STONE_OFF, STONE_ON = Color3.fromHex("5A0A10"), Color3.fromHex("FF2A2A")
-- How many straight links draw one cable.
local LINKS = 12
-- The column of the light track for each stone, by the finger or bar it sits on. The body has 0 and the lid 1.
local STONE_LIGHT: { [string]: number } =
	{ body = 0, lid = 1, finger0 = 3, finger1 = 4, finger2 = 5, finger3 = 6, bar0 = 2, bar1 = 2 }
local UP = Vector3.new(0, 1, 0)
-- Right before the strike its shadow lay on the yard as a black patch, where its own fire shines brightest. So in these seconds of the
-- film its pieces stop throwing one, a few at a time while the fire covers them, and start again under the fire of the strike.
local SHADOW_GOES, SHADOW_COMES = { 5.3, 6.4 }, { 7.55, 7.95 }

export type Crate = {
	group: Folder,
	-- Returns the spot the crate's lamps stand around.
	draw: (shot: KingpinShots.Shot, tracks: FilmTracks.Shot, x: number, base: CFrame) -> CFrame,
	-- Which of its pieces throw a shadow at this second of the film.
	shade: (seconds: number) -> (),
}

-- A piece that was made along +y, turned to point `way`.
local function along(from: Vector3, way: Vector3): CFrame
	way = way.Unit
	local axis = UP:Cross(way)
	if axis.Magnitude < 1e-5 then
		return CFrame.new(from) * (if way.Y < 0 then CFrame.Angles(math.pi, 0, 0) else CFrame.new())
	end
	return CFrame.new(from) * CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(way.Y, -1, 1)))
end

local function onCurve(a: Vector3, b: Vector3, c: Vector3, d: Vector3, u: number): Vector3
	local w = 1 - u
	return a * (w * w * w) + b * (3 * w * w * u) + c * (3 * w * u * u) + d * (u * u * u)
end

function KingpinCrate.new(stage: FilmKit.Stage, move: FilmKit.Move, shots: { [string]: FilmTracks.Shot }): Crate
	local kit = stage.kit
	local hard = kit.pieces.hard
	local joints = kit.heads.PIV
	local group = FilmKit.group(stage, "Crate")

	-- A piece that is moved and sized by its own middle and size.
	type Fixed = { part: MeshPart, middle: Vector3, size: Vector3 }
	local function fixed(mesh: FilmKit.Mesh, color: Color3): Fixed
		local part = FilmKit.piece(kit, FilmKit.name(mesh[1]), "metal", color, group)
		return { part = part, middle = vector(mesh[2]), size = vector(mesh[3]) }
	end

	type Case = { part: MeshPart, at: string, middle: Vector3, size: Vector3, was: number? }
	local case: { Case } = {}
	local glows: { { part: MeshPart, at: string, isGem: boolean } } = {}
	for _, one in kit.pieces.rig do
		local look = if one.look == "Case" then "case" else "neon"
		local part = FilmKit.piece(kit, FilmKit.name(one.m[1]), look, nil, group)
		table.insert(case, { part = part, at = one.at, middle = vector(one.m[2]), size = vector(one.m[3]) })
		if one.look ~= "Case" then
			table.insert(glows, { part = part, at = one.at, isGem = one.look == "Gem" })
		end
	end
	local pistons: { { one: FilmKit.Piston, sleeve: Fixed, rod: Fixed } } = {}
	for _, one in hard.pist do
		table.insert(pistons, { one = one, sleeve = fixed(one.m[1], DARK), rod = fixed(one.m[2], STEEL) })
	end
	local cables: { { one: FilmKit.Cable, links: { Part }, ends: { Fixed } } } = {}
	for _, one in hard.cables do
		local links: { Part } = {}
		for i = 1, LINKS do
			local link = FilmKit.part()
			link.Shape = Enum.PartType.Cylinder
			link.Material = Enum.Material.Metal
			link.Color = CABLE
			link.CastShadow = false
			link.Parent = group
			links[i] = link
		end
		local ends = { fixed(hard.ferrule, GOLD), fixed(hard.ferrule, GOLD) }
		table.insert(cables, { one = one, links = links, ends = ends })
	end
	local struts: { { pieces: { Fixed }, eyes: { Fixed } } } = {}
	for side = 1, 2 do
		local pieces: { Fixed } = {}
		for i, mesh in hard.st do
			pieces[i] = fixed(mesh, BLACK)
		end
		struts[side] = { pieces = pieces, eyes = { fixed(hard.eye, BLACK), fixed(hard.eye, BLACK) } }
	end

	local throws: { BasePart } = {}
	for _, item in group:GetDescendants() do
		if item:IsA("BasePart") and item.CastShadow then
			table.insert(throws, item)
		end
	end
	local function shade(seconds: number)
		local function passed(span: { number }): number
			return #throws * FilmKit.clamp((seconds - span[1]) / (span[2] - span[1]))
		end
		local gone, back = passed(SHADOW_GOES), passed(SHADOW_COMES)
		for i, part in throws do
			local isThrown = i > gone or i <= back
			if part.CastShadow ~= isThrown then
				part.CastShadow = isThrown
			end
		end
	end

	-- Where the lid stands while shut, seen in the shot "lock".
	local lid = table.find(joints, "lid")
	assert(lid, "the crate has no lid")

	local function draw(shot: KingpinShots.Shot, tracks: FilmTracks.Shot, x: number, base: CFrame): CFrame
		local track = tracks.track
		local from = base * FilmTracks.pose(FilmTracks.vec(track.crate, x, 0), FilmTracks.turn(track.crate, x, 3))
		local size = FilmTracks.at(track.crate, x, 7)

		-- Shots without joints of their own keep the crate as it is when "lock" starts.
		local rig, moment = track, x
		if not track.pivp then
			rig, moment = shots.lock.track, 0
		end
		local posed: { [string]: CFrame } = { body = CFrame.new() }
		for i, key in joints do
			posed[key] = FilmTracks.pose(
				FilmTracks.vec(rig.pivp, moment, (i - 1) * 3),
				FilmTracks.turn(rig.pivq, moment, (i - 1) * 4)
			)
		end
		local function spot(at: FilmKit.Spot): Vector3
			return posed[FilmKit.name(at[1])] * vector(at[2])
		end

		for _, one in case do
			local joint = posed[one.at]
			if one.was ~= size then
				one.was = size
				one.part.Size = one.size * size
			end
			move(one.part, from * CFrame.new(joint.Position * size) * joint.Rotation * CFrame.new(one.middle * size))
		end
		-- `place` is in the crate's own small size.
		local function put(one: Fixed, place: CFrame)
			if one.part.Size ~= one.size * size then
				one.part.Size = one.size * size
			end
			move(one.part, from * CFrame.new(place.Position * size) * place.Rotation * CFrame.new(one.middle * size))
		end

		for _, piston in pistons do
			local one = piston.one
			local a = posed[one.o0] * vector(one.p0)
			local b = posed[one.o1] * vector(one.p1)
			put(piston.sleeve, along(a, b - a))
			put(piston.rod, along(b, a - b))
		end
		for _, cable in cables do
			local one = cable.one
			local a, c1, c2, b = spot(one.a), spot(one.c1), spot(one.c2), spot(one.b)
			for i, link in cable.links do
				local p, q = onCurve(a, c1, c2, b, (i - 1) / LINKS), onCurve(a, c1, c2, b, i / LINKS)
				link.Size = Vector3.new((q - p).Magnitude * size * 1.15, 0.1 * size, 0.1 * size)
				local turned = CFrame.lookAlong(Vector3.zero, q - p, Vector3.new(1, 0, 0))
				move(link, from * CFrame.new((p + q) / 2 * size) * turned * CFrame.Angles(0, math.pi / 2, 0))
			end
			put(cable.ends[1], along(a, c1 - a))
			put(cable.ends[2], along(b, c2 - b))
		end

		local shut = shots.lock.track
		local lidRest =
			FilmTracks.pose(FilmTracks.vec(shut.pivp, 0, (lid - 1) * 3), FilmTracks.turn(shut.pivq, 0, (lid - 1) * 4))
		for side, strut in struts do
			local a = vector(hard.gas.P[side])
			local b = posed.lid * (lidRest:Inverse() * vector(hard.gas.Q[side]))
			local way, long = (b - a).Unit, (b - a).Magnitude
			put(strut.pieces[1], along(a, way))
			put(strut.pieces[2], along(a + way * math.max(0, long - hard.gas.LP) / 2, way))
			put(strut.pieces[3], along(b, -way))
			put(strut.eyes[1], CFrame.new(a) * CFrame.Angles(0, 0, math.pi / 2))
			put(strut.eyes[2], CFrame.new(b) * CFrame.Angles(0, 0, math.pi / 2))
		end

		-- Its light: body, lid, then the stone on each finger.
		for _, one in glows do
			local column = if one.isGem then STONE_LIGHT[one.at:sub(1, 7)] or 2 elseif one.at == "lid" then 1 else 0
			local on = FilmKit.clamp(FilmTracks.at(track.glow, x, column))
			if one.isGem then
				-- A stone stays glass, so that its cut shows. Neon has no light and dark sides.
				one.part.Color = STONE_OFF:Lerp(STONE_ON, on)
				one.part.Material = Enum.Material.Glass
			else
				local color = GLOW_OFF:Lerp(if shot.place == "sky" then GLOW_HIGH else GLOW_LOW, on)
				one.part.Color = FilmKit.shine(color)
				one.part.Material = if on > 0.12 then Enum.Material.Neon else Enum.Material.Glass
			end
		end

		return CFrame.new(from.Position) * base.Rotation
	end

	return { group = group, draw = draw, shade = shade }
end

return KingpinCrate
