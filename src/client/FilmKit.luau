--!strict
-- What a crate film gets from its caller, and the small things its parts share.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FilmTracks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FilmTracks"))

local FilmKit = {}

-- A mesh as the list of pieces names it: its name, then where its middle is and how big it is.
export type Mesh = { string | { number } }
-- A joint of the crate by name, and a spot on it.
export type Spot = { string | { number } }
export type Piston = { o0: string, p0: { number }, o1: string, p1: { number }, m: { Mesh } }
export type Cable = { a: Spot, c1: Spot, c2: Spot, b: Spot }
export type Pieces = {
	rig: { { at: string, look: string, m: Mesh } },
	hard: {
		pist: { Piston },
		cables: { Cable },
		ferrule: Mesh,
		eye: Mesh,
		-- The three pieces of a gas strut.
		st: { Mesh },
		gas: { P: { { number } }, Q: { { number } }, LP: number },
	},
	slabs: { { top: Mesh, side: Mesh } },
	rim: { Mesh },
	rocks: { Mesh },
	loose: { Mesh },
	gun: { { look: string, at: number, m: Mesh, lit: number } },
	letters: { { ch: string, x: number, cx: number } },
	-- For each letter, its meshes by kind.
	glyphs: { [string]: { [string]: { Mesh } } },
	-- For each piece of the gun, when it snaps into place, how big it is and where.
	sparks: { { number } },
}
-- One set of sheets of pictures. `t` says when each picture shows.
export type Plate = {
	w: number,
	h: number,
	cols: number,
	rows: number,
	px: number,
	py: number,
	-- When each picture starts, and how long the last one shows. Where something flies fast there are more of them.
	t: { number },
	step: number,
	-- Set for what is far away, such as clouds: it lies behind the other pictures and moves along with the sky.
	far: boolean?,
	-- Set for one that comes over the run before it: how many seconds that takes. Without it, it takes over at once.
	comes: number?,
	-- The same pictures at half the size, for phones: how they lie on their own sheets.
	light: { w: number, h: number, cols: number, rows: number, px: number, py: number }?,
}
export type Plates = { [string]: Plate }
-- Where the digits of the gate's number lie on the pictures of `runs`, see FilmNumber: at the second `at` and then every `step`
-- seconds the middle and the height of both, in heights of the screen.
export type Digits = { runs: { string }, at: number, step: number, spots: { { number } } }
-- The light of the bright day.
export type Day = {
	grade: { contrast: number, saturation: number, tint: Color3 },
	ambient: Color3,
	outdoors: Color3,
	sun: number,
	specular: number,
	diffuse: number,
	exposure: number,
}
export type Kit = {
	mesh: (name: string) -> MeshPart, -- a fresh copy, ready to change
	surface: (name: string) -> SurfaceAppearance, -- a fresh copy
	picture: (name: string) -> string, -- the address of a picture
	pane: () -> SpecialMesh, -- a fresh, flat square one stud away, whose box reaches around where it is seen from
	pieces: Pieces,
	plates: Plates,
	digits: Digits,
	number: number, -- of the gate that the crate lands at
	heads: FilmTracks.Heads,
	tracks: buffer,
	day: Day,
	frame: CFrame, -- where the crate lands, z toward the gate
	gui: ScreenGui, -- the pictures go in here. The caller makes and destroys it: IgnoreGuiInset, ZIndexBehavior Global
	color: Color3, -- of the grade
	groundColor: Color3,
	label: { grade: string, type: string, name: string },
}
-- What every part of a film is built on. `undo` runs from last to first when the film is cleared.
export type Stage = {
	kit: Kit,
	folder: Folder,
	undo: { () -> () },
}
-- Puts a part somewhere at the end of this frame.
export type Move = (part: BasePart, place: CFrame) -> ()

-- How wide the pictures of the film are for their height.
FilmKit.SHAPE = 678 / 308

function FilmKit.mix(a: number, b: number, t: number): number
	return a + (b - a) * t
end

function FilmKit.clamp(x: number): number
	return math.clamp(x, 0, 1)
end

-- Eases in and out between 0 and 1.
function FilmKit.ease(x: number): number
	x = FilmKit.clamp(x)
	return x * x * (3 - 2 * x)
end

function FilmKit.vector(value: string | { number }): Vector3
	assert(type(value) == "table", "not three numbers")
	return Vector3.new(value[1], value[2], value[3])
end

function FilmKit.name(value: string | { number }): string
	assert(type(value) == "string", "not a name")
	return value
end

-- A folder for things that show and hide together. It starts out of the world.
function FilmKit.group(stage: Stage, name: string): Folder
	local folder = Instance.new("Folder")
	folder.Name = name
	table.insert(stage.undo, function()
		folder:Destroy()
	end)
	return folder
end

-- Hidden groups leave the world, so they cost nothing.
function FilmKit.show(stage: Stage, group: Folder, isShown: boolean)
	local parent = if isShown then stage.folder else nil
	if group.Parent ~= parent then
		group.Parent = parent
	end
end

-- Hundreds of pieces that come into the world at once cost several frames, and so do as many that leave. So those of this group
-- come bit by bit. Call the result with the share of them that is to be there.
function FilmKit.trickle(stage: Stage, group: Folder): (share: number) -> ()
	local pieces = group:GetChildren()
	local waiting = FilmKit.group(stage, `{group.Name}Waits`)
	for _, piece in pieces do
		piece.Parent = waiting
	end
	FilmKit.show(stage, group, true)
	local here = 0
	return function(share)
		local count = math.round(#pieces * FilmKit.clamp(share))
		for i = here + 1, count do
			pieces[i].Parent = group
		end
		for i = here, count + 1, -1 do
			pieces[i].Parent = waiting
		end
		here = count
	end
end

-- Nothing of a film falls or gets in anyone's way.
local function still(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
end

function FilmKit.part(): Part
	local part = Instance.new("Part")
	still(part)
	return part
end

-- A piece of the film. `look` is "neon", "metal" or the name of a surface.
function FilmKit.piece(kit: Kit, name: string, look: string, color: Color3?, parent: Instance): MeshPart
	local part = kit.mesh(name)
	still(part)
	part.Name = name
	part.Color = color or Color3.new(1, 1, 1)
	if look == "neon" then
		part.Material = Enum.Material.Neon
		part.CastShadow = false
	elseif look == "metal" then
		part.Material = Enum.Material.Metal
		part.Reflectance = 0.12
	else
		part.Material = Enum.Material.Metal
		kit.surface(look).Parent = part
	end
	part.Parent = parent
	return part
end

-- A picture drawn on a side of a part, which the world's light doesn't touch.
function FilmKit.face(part: BasePart, side: Enum.NormalId, width: number, height: number): SurfaceGui
	local face = Instance.new("SurfaceGui")
	face.Face = side
	face.LightInfluence = 0
	face.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	face.CanvasSize = Vector2.new(width, height)
	face.Parent = part
	return face
end

-- Pictures on cards in the world are drawn for this brightness and no exposure. Roblox's tone curve then gives back the
-- film's colors. It was measured with a color chart in Studio.
local CARD_BRIGHTNESS = 3

-- `brightest` is another brightness that a card was drawn for.
function FilmKit.cardBrightness(brightest: number?): number
	return (brightest or CARD_BRIGHTNESS) / 2 ^ Lighting.ExposureCompensation
end

-- The VertexColor of a mesh with a picture that is seen in this direction, so that it looks like the same picture on a card.
-- Light falls on a mesh, and this makes up for it. Measured in Studio on 2026-12-25 with a chart in the light of 31 moments
-- of the film: on average it is 5 percent off. With `share`, only that much of its red, green and blue light is left.
local SUN_SHARE, SKY_SHARE = 0.175, 0.38
function FilmKit.unlit(toward: Vector3, share: Vector3): Vector3
	local sun = SUN_SHARE * Lighting.Brightness * math.max(0, toward:Dot(Lighting:GetSunDirection()))
	local wanted, others = FilmKit.cardBrightness(), sun + SKY_SHARE * Lighting.EnvironmentDiffuseScale
	local function channel(shade: number, part: number): number
		local light = ((shade + 0.055) / 1.055) ^ 2.4 + others
		return 1.055 * (wanted * part / math.max(light, 0.001)) ^ (1 / 2.4) - 0.055
	end
	local shade = Lighting.OutdoorAmbient
	return Vector3.new(channel(shade.R, share.X), channel(shade.G, share.Y), channel(shade.B, share.Z))
end

-- A neon color that looks the same at any exposure as `color` does at none. Measured in Studio too: neon shines with the
-- square of its color's light.
function FilmKit.shine(color: Color3): Color3
	local share = 2 ^ (-Lighting.ExposureCompensation / 4.4)
	return Color3.new(color.R * share, color.G * share, color.B * share)
end

-- A picture that fills what it is in.
function FilmKit.image(image: string, parent: Instance): ImageLabel
	local label = Instance.new("ImageLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Image = image
	label.Parent = parent
	return label
end

-- A picture as one dot in the corner of the screen. Roblox only keeps what is seen in memory, so this has it ready before its turn.
function FilmKit.dot(stage: Stage, name: string): ImageLabel
	local label = FilmKit.image(stage.kit.picture(name), stage.kit.gui)
	label.Size = UDim2.fromOffset(1, 1)
	table.insert(stage.undo, function()
		label:Destroy()
	end)
	return label
end

return FilmKit
