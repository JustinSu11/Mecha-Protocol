--!strict
-- The gun that comes out of the Kingpin crate, piece by piece, and the giant letters behind it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FilmTracks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FilmTracks"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinLamps = require(script.Parent:WaitForChild("KingpinLamps"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local KingpinGun = {}

local vector = FilmKit.vector

-- Every piece has its own color, and is a dark violet until the light runs over it: pure black looks like a hole cut into
-- the picture. That takes this many seconds for each one.
local LIGHTS_UP = 0.2
local COLORS: { [string]: Color3 } = {
	Accent = Color3.fromHex("C9A76A"),
	Primary = Color3.fromHex("55527A"),
	Hardware = Color3.fromHex("2A2C3A"),
	Glow = Color3.fromHex("5C4D95"),
}
local UNLIT, WHITE = Color3.fromHex("160428"), Color3.new(1, 1, 1)
-- What glows by itself is off until then.
local OFF = Color3.fromHex("020204")
local LETTER_COLORS: { [string]: Color3 } = {
	Body = Color3.fromHex("3D404C"),
	Dark = Color3.fromHex("23252E"),
	Plate = Color3.fromHex("8D929E"),
	Bolt = Color3.fromHex("C4C8D0"),
}
local TUBE_OFF, TUBE_ON = Color3.fromHex("2A0A0C"), Color3.fromHex("995A62")
-- How bright the lamp in front of each letter gets.
local TUBE_LAMP = 0.5

export type Gun = {
	group: Folder,
	words: Folder,
	-- All pieces wait in here, out of the world.
	waiting: Folder,
	-- Brings the pieces into the world bit by bit before they are seen, from none (0) to all of them (1), where they will
	-- stand first. All at once would stop the film for two frames. `tracks` and `base` are those of the shot "build".
	ready: (share: number, tracks: FilmTracks.Shot, base: CFrame) -> (),
	draw: (shot: KingpinShots.Shot, tracks: FilmTracks.Shot, t: number, x: number, base: CFrame) -> (),
	-- Lights the letters one after the other. `t` runs from KingpinShots.LETTERS on.
	drawLetters: (t: number) -> (),
}

function KingpinGun.new(stage: FilmKit.Stage, move: FilmKit.Move, away: CFrame): Gun
	local kit = stage.kit

	local group = FilmKit.group(stage, "Gun")
	local waiting = FilmKit.group(stage, "GunWaits")
	type Piece = {
		part: MeshPart,
		-- Its column in the tracks.
		column: number,
		middle: Vector3,
		size: Vector3,
		-- When it is half lit in the shot "build", and how far it is now.
		lit: number,
		light: number,
		look: string,
		skin: SurfaceAppearance?,
		color: Color3,
		-- The color of what glows on its surface.
		glow: Color3,
		was: number?,
	}
	local gun: { Piece } = {}
	for _, one in kit.pieces.gun do
		local look = one.look
		local surface = if look == "Glow" then "neon" elseif look == "Void" then "void" else "steel"
		local part = FilmKit.piece(kit, FilmKit.name(one.m[1]), surface, COLORS[look], waiting)
		local found = part:FindFirstChildOfClass("SurfaceAppearance")
		local skin = if found and found:IsA("SurfaceAppearance") then found else nil
		table.insert(gun, {
			part = part,
			column = one.at - 1,
			middle = vector(one.m[2]),
			size = vector(one.m[3]),
			lit = one.lit,
			light = 1,
			look = look,
			skin = skin,
			color = part.Color,
			glow = if skin then skin.EmissiveTint else WHITE,
		})
	end
	-- How many of them are in the world.
	local here = 0
	local throwsShadow = true

	local words = FilmKit.group(stage, "Letters")
	local out = kit.frame * CFrame.new(0, 0, -KingpinShots.OUT)
	local tubes: { { MeshPart } } = {}
	local tubeLamps: { PointLight } = {}
	for i, letter in kit.pieces.letters do
		tubes[i] = {}
		for kind, meshes in kit.pieces.glyphs[letter.ch] do
			for _, mesh in meshes do
				local look = if kind == "Tube" then "neon" elseif kind == "Bolt" then "metal" else "steel"
				local part = FilmKit.piece(kit, FilmKit.name(mesh[1]), look, LETTER_COLORS[kind], words)
				local spot = vector(mesh[2]) + Vector3.new(letter.x, 4, 0)
				part.CFrame = out * CFrame.Angles(0, math.pi, 0) * CFrame.new(spot)
				if kind == "Tube" then
					table.insert(tubes[i], part)
				end
			end
		end
		local holder = FilmKit.part()
		holder.Transparency = 1
		holder.Size = Vector3.new(1, 1, 1)
		holder.CFrame = out * CFrame.new(-letter.cx, 8, -26)
		holder.Parent = words
		local lamp = Instance.new("PointLight")
		lamp.Color = kit.color
		lamp.Range = 55
		lamp.Brightness = 0
		lamp.Parent = holder
		tubeLamps[i] = lamp
	end

	-- `isBuilt` says that all of it is lit, whatever the time.
	local function put(
		one: Piece,
		isBuilt: boolean,
		track: { [string]: FilmTracks.Track },
		t: number,
		x: number,
		base: CFrame
	)
		local size = FilmTracks.at(track.guns, x, one.column)
		local near = FilmTracks.get(track.guns, math.clamp(x // 1, 0, track.guns.moments - 1), one.column)
		if near < 0.01 then
			move(one.part, away)
		else
			if math.abs((one.was or 0) - size) > 0.002 then
				one.was = size
				one.part.Size = one.size * size
			end
			local pose = FilmTracks.pose(
				FilmTracks.vec(track.gunp, x, one.column * 3),
				FilmTracks.turn(track.gunq, x, one.column * 4)
			)
			move(one.part, base * pose * CFrame.new(one.middle * size))
		end
		local light = if isBuilt then 1 else FilmKit.ease((t - one.lit) / LIGHTS_UP + 0.5)
		if one.light ~= light then
			one.light = light
			one.part.Color = UNLIT:Lerp(one.color, light)
			-- A surface that comes into the world anew is white for a moment, so it stays and turns dark instead.
			if one.skin then
				one.skin.Color = UNLIT:Lerp(WHITE, light)
				one.skin.EmissiveTint = OFF:Lerp(one.glow, light)
			end
		end
		if one.look == "Glow" then
			one.part.Color = FilmKit.shine(OFF:Lerp(one.color, light))
		end
	end
	local function bring(count: number)
		for i = here + 1, count do
			gun[i].part.Parent = group
		end
		here = math.max(here, count)
	end

	local function ready(share: number, tracks: FilmTracks.Shot, base: CFrame)
		local count = math.floor(#gun * share)
		for i = here + 1, count do
			put(gun[i], false, tracks.track, 0, 0, base)
		end
		bring(count)
	end

	local function draw(shot: KingpinShots.Shot, tracks: FilmTracks.Shot, t: number, x: number, base: CFrame)
		-- Over the letters it throws no shadow on the ground, like in the film. From far away Roblox wouldn't draw it anyway, and then it
		-- would be there at once.
		if throwsShadow == (shot.name == "show") then
			throwsShadow = shot.name ~= "show"
			for _, one in gun do
				one.part.CastShadow = throwsShadow and one.look ~= "Glow"
			end
		end
		for _, one in gun do
			put(one, shot.name ~= "build", tracks.track, t, x, base)
		end
		bring(#gun)
	end

	local function drawLetters(t: number)
		for i, parts in tubes do
			local k = KingpinLamps.letter(i, t)
			for _, part in parts do
				part.Color = FilmKit.shine(TUBE_OFF:Lerp(TUBE_ON, k))
				part.Material = if k > 0.05 then Enum.Material.Neon else Enum.Material.Glass
			end
			tubeLamps[i].Brightness = TUBE_LAMP * k
		end
	end

	return { group = group, words = words, waiting = waiting, ready = ready, draw = draw, drawLetters = drawLetters }
end

return KingpinGun
