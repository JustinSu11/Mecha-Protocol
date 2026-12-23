--!strict
-- What every crate film is built from: plain glowing shapes, beams, lamps, dust and flat pictures. Everything stands in one folder and
-- one screen, so a film that ends or gets skipped leaves nothing behind.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local PartAuras = require(script.Parent:WaitForChild("PartAuras"))
local ShowpiecePlayer = require(script.Parent:WaitForChild("ShowpiecePlayer"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local FilmKit = {}

FilmKit.SMOKE = "rbxasset://textures/particles/smoke_main.dds"
FilmKit.SPARK = "rbxasset://textures/particles/sparkles_main.dds"
-- A page is this many units high on every screen, and at least this many wide.
FilmKit.HIGH, FilmKit.LEAST_WIDE = 1080, 1500
-- A label can't be larger than this. Bigger words are scaled up.
local LARGEST_TEXT = 100

-- `page` is the flat picture. Its units grow with the screen, so a film looks the same on a phone and on a TV. `wide` and `high` are
-- its size in those units.
export type Kit = { folder: Folder, gui: ScreenGui, page: Frame, wide: number, high: number }

function FilmKit.new(name: string, screen: Vector2): Kit
	local folder = Instance.new("Folder")
	folder.Name = name
	folder.Parent = workspace
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	gui.DisplayOrder = 10
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	TvScale.fit(gui)
	local size = TvScale.at(screen)
	local scale = math.min(size.Y / FilmKit.HIGH, size.X / FilmKit.LEAST_WIDE)
	local page = Instance.new("Frame")
	page.Name = "Page"
	page.BackgroundTransparency = 1
	page.ClipsDescendants = true
	local wide, high = size.X / scale, size.Y / scale
	page.Size = UDim2.fromOffset(wide, high)
	local grow = Instance.new("UIScale")
	grow.Scale = scale
	grow.Parent = page
	page.Parent = gui
	return { folder = folder, gui = gui, page = page, wide = wide, high = high }
end

function FilmKit.destroy(kit: Kit)
	kit.folder:Destroy()
	kit.gui:Destroy()
end

-- ---------- in the world

function FilmKit.block(kit: Kit, size: Vector3, frame: CFrame, color: Color3, material: Enum.Material?): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.Material = material or Enum.Material.Neon
	part.Color = color
	part.Size = size
	part.CFrame = frame
	part.Parent = kit.folder
	return part
end

-- A straight piece between two points.
function FilmKit.stretch(part: Part, from: Vector3, to: Vector3, thick: number)
	part.Size = Vector3.new(thick, thick, (to - from).Magnitude)
	part.CFrame = CFrame.lookAt((from + to) / 2, to)
end

local function anchor(kit: Kit, at: Vector3): Part
	local part = FilmKit.block(kit, Vector3.one, CFrame.new(at), Color3.new(1, 1, 1))
	part.Transparency = 1
	return part
end

function FilmKit.lamp(kit: Kit, at: Vector3, color: Color3, bright: number, range: number): PointLight
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Brightness, lamp.Range = color, bright, range
	lamp.Parent = anchor(kit, at)
	return lamp
end

-- A soft shaft of light. `clear` is how see-through it is at its start. At its end it is gone.
export type Shaft = { beam: Beam, from: Part, to: Part }
function FilmKit.shaft(kit: Kit, color: Color3, narrow: number, wide: number, clear: number): Shaft
	local from, to = anchor(kit, Vector3.zero), anchor(kit, Vector3.zero)
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Parent, b.Parent = from, to
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = a, b
	beam.Width0, beam.Width1 = narrow, wide
	beam.Color = ColorSequence.new(color)
	beam.Transparency = NumberSequence.new(clear, 1)
	beam.LightEmission, beam.LightInfluence = 1, 0
	beam.FaceCamera = true
	beam.Segments = 1
	beam.Parent = from
	return { beam = beam, from = from, to = to }
end
function FilmKit.aim(shaft: Shaft, from: Vector3, to: Vector3)
	shaft.from.CFrame, shaft.to.CFrame = CFrame.new(from), CFrame.new(to)
end

-- Dust or sparks out of a box. It starts switched off.
export type Air = {
	picture: string,
	color: Color3,
	rate: number,
	lasts: NumberRange,
	speed: NumberRange,
	size: NumberSequence,
	clear: number,
	pull: Vector3,
	glows: number,
}
function FilmKit.air(kit: Kit, frame: CFrame, size: Vector3, look: Air): ParticleEmitter
	local box = FilmKit.block(kit, size, frame, look.color)
	box.Transparency = 1
	local air = Instance.new("ParticleEmitter")
	air.Enabled = false
	air.Texture = look.picture
	air.Color = ColorSequence.new(look.color)
	air.Rate = look.rate
	air.Lifetime = look.lasts
	air.Speed = look.speed
	air.Size = look.size
	air.Acceleration = look.pull
	air.LightEmission = look.glows
	air.LightInfluence = 1 - look.glows
	air.Rotation = NumberRange.new(0, 360)
	air.SpreadAngle = Vector2.new(180, 180)
	air.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, look.clear),
		NumberSequenceKeypoint.new(1, 1),
	})
	air.Parent = box
	return air
end

-- The part from the crate, at its real size, with its effects. `play` moves them, called every frame with the time in seconds.
export type Shown = { model: Model, block: BasePart, size: Vector3, play: (now: number) -> () }
function FilmKit.part(id: string, frame: CFrame, isLight: boolean): Shown
	local block = PartBlock.create(id, 1, frame)
	block.Anchored = true
	local model = Instance.new("Model")
	model.Name = "CrateFilmPart"
	block.Parent = model
	model.PrimaryPart = block
	local _, size = model:GetBoundingBox()
	local play = if isLight then nil else ShowpiecePlayer.perform(block)
	if not play and not ShowpiecePlayer.dress(block, isLight) then
		PartAuras.dress(block, isLight)
	end
	return { model = model, block = block, size = size, play = play or function() end }
end

-- ---------- on the page

function FilmKit.font(name: string, weight: Enum.FontWeight, isItalic: boolean?): Font
	local style = if isItalic then Enum.FontStyle.Italic else Enum.FontStyle.Normal
	return Font.new(`rbxasset://fonts/families/{name}.json`, weight, style)
end

-- A flat bar. `x` and `y` are its middle.
function FilmKit.bar(
	parent: Instance,
	x: number,
	y: number,
	wide: number,
	high: number,
	color: Color3,
	layer: number
): Frame
	local bar = Instance.new("Frame")
	bar.AnchorPoint = Vector2.new(0.5, 0.5)
	bar.Position = UDim2.fromOffset(x, y)
	bar.Size = UDim2.fromOffset(wide, high)
	bar.BackgroundColor3 = color
	bar.BorderSizePixel = 0
	bar.ZIndex = layer
	bar.Parent = parent
	return bar
end

-- One line of words. `x` is where it starts, or its middle or end, and `y` is the middle of the line. It gets smaller if it is wider
-- than `most`.
export type Words = { label: TextLabel, scale: UIScale, size: number }
function FilmKit.words(
	parent: Instance,
	text: string,
	x: number,
	y: number,
	size: number,
	most: number,
	font: Font,
	color: Color3,
	layer: number,
	align: Enum.TextXAlignment?
): Words
	local side = align or Enum.TextXAlignment.Left
	local label = Instance.new("TextLabel")
	local anchorX = if side == Enum.TextXAlignment.Left then 0 elseif side == Enum.TextXAlignment.Right then 1 else 0.5
	label.AnchorPoint = Vector2.new(anchorX, 0.5)
	label.Position = UDim2.fromOffset(x, y)
	label.BackgroundTransparency = 1
	label.FontFace = font
	label.Text = text
	label.TextColor3 = color
	label.TextWrapped = false
	label.TextXAlignment = side
	label.ZIndex = layer
	local own = math.min(size, LARGEST_TEXT)
	label.TextSize = own
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, own * 1.2)
	label.Parent = parent
	local scale = Instance.new("UIScale")
	local params = Instance.new("GetTextBoundsParams")
	params.Text, params.Font, params.Size, params.Width = text, font, own, math.huge
	local worked, bounds = pcall(function(): Vector2
		return game:GetService("TextService"):GetTextBoundsAsync(params)
	end)
	-- Without the real width, it goes by a wide letter.
	local wide = if worked then bounds.X else #text * own * 0.75
	local grown = math.min(size / own, most / math.max(wide, 1))
	scale.Scale = grown
	scale.Parent = label
	return { label = label, scale = scale, size = grown }
end

return FilmKit
