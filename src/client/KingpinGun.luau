--!strict
-- The gun that comes out of the Kingpin crate, piece by piece, and the giant letters behind it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FilmTracks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FilmTracks"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local KingpinGun = {}

local vector = FilmKit.vector

-- Every piece has its own color, and is black until the light runs over it.
local COLORS: { [string]: Color3 } = {
	Accent = Color3.fromHex("C9A76A"),
	Primary = Color3.fromHex("55527A"),
	Hardware = Color3.fromHex("2A2C3A"),
	Glow = Color3.fromHex("5C4D95"),
}
local UNLIT = Color3.fromHex("020204")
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
	draw: (shot: KingpinShots.Shot, tracks: FilmTracks.Shot, t: number, x: number, base: CFrame) -> (),
	-- Lights the letters one after the other. `t` runs from KingpinShots.LETTERS on.
	drawLetters: (t: number) -> (),
}

function KingpinGun.new(stage: FilmKit.Stage, move: FilmKit.Move, away: CFrame): Gun
	local kit = stage.kit

	local group = FilmKit.group(stage, "Gun")
	type Piece = {
		part: MeshPart,
		-- Its column in the tracks.
		column: number,
		middle: Vector3,
		size: Vector3,
		-- When the light reaches it in the shot "build".
		lit: number,
		look: string,
		skin: SurfaceAppearance?,
		color: Color3,
		isOn: boolean,
		was: number?,
	}
	local gun: { Piece } = {}
	for _, one in kit.pieces.gun do
		local look = one.look
		local surface = if look == "Glow" then "neon" elseif look == "Void" then "void" else "steel"
		local part = FilmKit.piece(kit, FilmKit.name(one.m[1]), surface, COLORS[look], group)
		local skin = part:FindFirstChildOfClass("SurfaceAppearance")
		table.insert(gun, {
			part = part,
			column = one.at - 1,
			middle = vector(one.m[2]),
			size = vector(one.m[3]),
			lit = one.lit,
			look = look,
			skin = if skin and skin:IsA("SurfaceAppearance") then skin else nil,
			color = part.Color,
			isOn = true,
		})
	end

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

	local function draw(shot: KingpinShots.Shot, tracks: FilmTracks.Shot, t: number, x: number, base: CFrame)
		local track = tracks.track
		for _, one in gun do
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
			local isOn = shot.name ~= "build" or t >= one.lit
			if one.isOn ~= isOn then
				one.isOn = isOn
				if one.skin then
					one.skin.Parent = if isOn then one.part else nil
				end
				one.part.Color = if not isOn
					then UNLIT
					elseif one.look == "Glow" then FilmKit.shine(one.color)
					else one.color
				one.part.Material = if not isOn
					then Enum.Material.SmoothPlastic
					elseif one.look == "Glow" then Enum.Material.Neon
					else Enum.Material.Metal
			end
		end
	end

	local function drawLetters(t: number)
		local rows = kit.pieces.tubes.v
		local row = rows[math.clamp(math.floor(t * 30) + 1, 1, #rows)]
		for i, parts in tubes do
			local k = FilmKit.clamp((row[i] - 0.1) / 2)
			for _, part in parts do
				part.Color = FilmKit.shine(TUBE_OFF:Lerp(TUBE_ON, FilmKit.clamp(k * 1.2)))
				part.Material = if k > 0.05 then Enum.Material.Neon else Enum.Material.Glass
			end
			tubeLamps[i].Brightness = TUBE_LAMP * k
		end
	end

	return { group = group, words = words, draw = draw, drawLetters = drawLetters }
end

return KingpinGun
