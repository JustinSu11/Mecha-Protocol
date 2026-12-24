--!strict
-- What the crate film is built from: painted pictures that stand in the world, particles, lamps and words. Everything stands in one
-- folder and one screen, so a film that ends or gets skipped leaves nothing behind.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local FilmPictures = require(script.Parent:WaitForChild("FilmPictures"))
local PartAuras = require(script.Parent:WaitForChild("PartAuras"))
local ShowpiecePlayer = require(script.Parent:WaitForChild("ShowpiecePlayer"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local FilmKit = {}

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
	TvScale.fit(gui)
	gui.Name = name
	gui.DisplayOrder = 10
	gui.IgnoreGuiInset = true
	-- What reaches past the page also covers the edges of a phone with a notch.
	gui.ClipToDeviceSafeArea = false
	gui.ResetOnSpawn = false
	local size = TvScale.at(screen)
	local scale = math.min(size.Y / FilmKit.HIGH, size.X / FilmKit.LEAST_WIDE)
	local page = Instance.new("Frame")
	page.Name = "Page"
	page.BackgroundTransparency = 1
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

-- Undoes what a film changed, the last change first. A step that fails is reported and never keeps the others from running, because
-- then the player would stay in the light of the film.
function FilmKit.undo(steps: { () -> () })
	for index = #steps, 1, -1 do
		local worked, problem = pcall(steps[index])
		if not worked then
			warn("The crate film couldn't undo a step:", problem)
		end
	end
	table.clear(steps)
end

-- ---------- in the world

function FilmKit.block(parent: Instance, size: Vector3, frame: CFrame, color: Color3, material: Enum.Material?): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.Material = material or Enum.Material.Neon
	part.Color = color
	part.Size = size
	part.CFrame = frame
	part.Parent = parent
	return part
end

local function anchor(parent: Instance, at: Vector3): Part
	local part = FilmKit.block(parent, Vector3.one, CFrame.new(at), Color3.new(1, 1, 1))
	part.Transparency = 1
	return part
end

-- A lamp that can be moved by the part it sits in. Roblox lights reach 60 studs at most.
function FilmKit.lamp(parent: Instance, at: Vector3, color: Color3, bright: number): (PointLight, Part)
	local holder = anchor(parent, at)
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Brightness, lamp.Range = color, bright, 60
	lamp.Parent = holder
	return lamp, holder
end

-- A see-through wall in the world for painted pictures, seen from its back.
local function panel(parent: Instance, bright: number): (Part, SurfaceGui)
	local wall = anchor(parent, Vector3.zero)
	local surface = Instance.new("SurfaceGui")
	surface.Face = Enum.NormalId.Back
	surface.LightInfluence = 0
	surface.Brightness = bright
	surface.MaxDistance = 1e6
	surface.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	surface.CanvasSize = Vector2.new(1024, 1024)
	surface.Enabled = false
	surface.Parent = wall
	return wall, surface
end

local function paint(surface: SurfaceGui, image: string, color: Color3): ImageLabel
	local picture = Instance.new("ImageLabel")
	picture.Size = UDim2.fromScale(1, 1)
	picture.BackgroundTransparency = 1
	picture.Image = image
	picture.ImageColor3 = color
	picture.Parent = surface
	return picture
end

-- A painted picture that stands in the world. `set` puts it somewhere, `wide` by `high` studs. Its picture faces the way back of
-- `frame`, and `clear` is how see-through it is: from 1 on it isn't drawn.
export type Card = { picture: ImageLabel, set: (frame: CFrame, wide: number, high: number, clear: number) -> () }
function FilmKit.card(parent: Instance, image: string, color: Color3, bright: number): Card
	local wall, surface = panel(parent, bright)
	local picture = paint(surface, image, color)
	return {
		picture = picture,
		set = function(frame: CFrame, wide: number, high: number, clear: number)
			surface.Enabled = clear < 1
			if clear < 1 then
				wall.Size = Vector3.new(wide, high, 0.2)
				wall.CFrame = frame
				picture.ImageTransparency = clear
			end
		end,
	}
end

-- Moving fire or smoke: `sheets` hold its moments in rows of `across`, all of one size. `age` goes from 0 to 1, and `clear` is as
-- for a card.
export type Flip = { set: (frame: CFrame, wide: number, high: number, age: number, clear: number) -> () }
function FilmKit.flip(parent: Instance, sheets: { string }, across: number, bright: number): Flip
	local wall, surface = panel(parent, bright)
	surface.CanvasSize = Vector2.new(512, 512)
	local cell = 1024 / across
	local pictures: { ImageLabel } = {}
	for index, sheet in sheets do
		local picture = paint(surface, sheet, Color3.new(1, 1, 1))
		picture.ImageRectSize = Vector2.new(cell, cell)
		pictures[index] = picture
	end
	local moments = across * across
	return {
		set = function(frame: CFrame, wide: number, high: number, age: number, clear: number)
			surface.Enabled = clear < 1
			if clear >= 1 then
				return
			end
			wall.Size = Vector3.new(wide, high, 0.2)
			wall.CFrame = frame
			local moment = math.clamp(age * moments * #sheets // 1, 0, moments * #sheets - 1)
			for index, picture in pictures do
				-- Roblox only loads a picture once it is drawn, so the sheets that wait are drawn too faint to see. With 1, the fire was gone
				-- for three frames each time the next sheet came.
				picture.ImageTransparency = if index == moment // moments + 1 then clear else 0.99
			end
			local now = moment % moments
			pictures[moment // moments + 1].ImageRectOffset = Vector2.new(now % across, now // across) * cell
		end,
	}
end

-- An explosion out of the ground: eight painted moments that melt into each other, and their heat on top. `age` goes from 0 to 1, and
-- outside of that nothing shows. The ground is `BLAST_GROUND` of its size above the lower edge.
local MOMENTS = 8
FilmKit.BLAST_GROUND = 0.06
export type Blast = (frame: CFrame, size: number, age: number, tint: Color3) -> ()
function FilmKit.blast(parent: Instance, hot: Color3): Blast
	local wall, surface = panel(parent, 1.5)
	local front, shine = panel(parent, 3)
	local smoke: { ImageLabel }, heat: { ImageLabel } = {}, {}
	for index = 0, MOMENTS - 1 do
		local body = paint(surface, if index < 4 then FilmPictures.blast1 else FilmPictures.blast2, hot)
		body.ImageRectSize = Vector2.new(512, 512)
		body.ImageRectOffset = Vector2.new(index % 2, index // 2 % 2) * 512
		body.ZIndex = index
		local glow = paint(shine, FilmPictures.heat, hot)
		glow.ImageRectSize = Vector2.new(256, 256)
		glow.ImageRectOffset = Vector2.new(index % 4, index // 4) * 256
		table.insert(smoke, body)
		table.insert(heat, glow)
	end
	return function(frame: CFrame, size: number, age: number, tint: Color3)
		local shows = age >= 0 and age < 1
		surface.Enabled, shine.Enabled = shows, shows
		if not shows then
			return
		end
		wall.Size, front.Size = Vector3.new(size, size, 0.2), Vector3.new(size, size, 0.2)
		wall.CFrame, front.CFrame = frame, frame * CFrame.new(0, 0, 1)
		local now = age * MOMENTS
		for index, body in smoke do
			-- From 0 to 1 and back to 0. The old moment stays until the new one covers it.
			local shown = if now < index - 1
				then now - index + 2
				elseif index == MOMENTS then index - now
				else 2 * (index + 0.5 - now)
			local clear = 1 - math.clamp(shown, 0, 1)
			body.ImageColor3 = tint
			body.ImageTransparency, heat[index].ImageTransparency = clear, clear
		end
	end
end

-- A frame at `at` that shows a card to the camera.
function FilmKit.facing(at: Vector3, eye: Vector3): CFrame
	return CFrame.lookAt(at, eye) * CFrame.Angles(0, math.pi, 0)
end

-- Particles out of a box, a disc or a ball. They only come when told to: `Emit` or `Enabled`.
export type Air = {
	image: string,
	color: Color3,
	lasts: NumberRange,
	speed: NumberRange,
	-- How big a particle is at its start and at its end, and how see-through while it is there.
	from: number,
	to: number,
	clear: number,
	rate: number?,
	-- How far they spread, in degrees. 180 is every way.
	spread: number?,
	drag: number?,
	pull: Vector3?,
	-- 1 glows, 0 is lit like the world around it.
	glows: number,
	-- Stretched along the way it flies, like a spark.
	isStreak: boolean?,
	-- Around the edge of a disc, away from its middle.
	isRing: boolean?,
	-- One of the four puffs of the dust picture.
	isDust: boolean?,
	-- A sheet of 8 by 8 moments that plays once.
	isMoving: boolean?,
	-- It appears at once instead of fading in.
	isSudden: boolean?,
}
function FilmKit.air(parent: Instance, frame: CFrame, size: Vector3, look: Air): (ParticleEmitter, Part)
	local box = anchor(parent, frame.Position)
	box.Size, box.CFrame = size, frame
	local air = Instance.new("ParticleEmitter")
	air.Enabled = false
	air.Texture = look.image
	air.Color = ColorSequence.new(look.color)
	air.Rate = look.rate or 0
	air.Lifetime = look.lasts
	air.Speed = look.speed
	air.Size = NumberSequence.new(look.from, look.to)
	air.Drag = look.drag or 0
	air.Acceleration = look.pull or Vector3.zero
	air.LightEmission, air.LightInfluence = look.glows, if look.glows > 0 then 0 else 0.12
	local spread = look.spread or 0
	air.SpreadAngle = Vector2.new(spread, spread)
	air.EmissionDirection = Enum.NormalId.Top
	if look.isStreak then
		air.Orientation = Enum.ParticleOrientation.VelocityParallel
		air.Squash = NumberSequence.new(2.6)
	else
		air.Rotation = NumberRange.new(0, 360)
		air.RotSpeed = NumberRange.new(-12, 12)
	end
	if look.isRing then
		air.Shape = Enum.ParticleEmitterShape.Cylinder
		air.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
		air.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	end
	if look.isDust then
		air.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2
		air.FlipbookMode = Enum.ParticleFlipbookMode.Random
		air.FlipbookFramerate = NumberRange.new(0)
		air.FlipbookStartRandom = true
		-- It is painted with its light from above.
		air.Rotation = NumberRange.new(-25, 25)
	end
	if look.isMoving then
		air.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8
		air.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		air.Rotation = NumberRange.new(-25, 25)
	end
	air.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, if look.isSudden then look.clear else 1),
		NumberSequenceKeypoint.new(0.12, look.clear),
		NumberSequenceKeypoint.new(0.6, look.clear + (1 - look.clear) * 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	air.Parent = box
	return air, box
end

-- A cone of light between two points, such as from a lamp. `aim` moves it.
export type Cone = { beam: Beam, aim: (from: Vector3, to: Vector3) -> () }
function FilmKit.cone(parent: Instance, image: string, wide: number, color: Color3, clear: number): Cone
	local from, to = anchor(parent, Vector3.zero), anchor(parent, Vector3.zero)
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Parent, b.Parent = from, to
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = a, b
	beam.Width0, beam.Width1 = wide, wide
	beam.Texture = image
	beam.TextureMode = Enum.TextureMode.Stretch
	beam.TextureLength, beam.TextureSpeed = 1, 0
	beam.Color = ColorSequence.new(color)
	beam.Transparency = NumberSequence.new(clear)
	beam.LightEmission, beam.LightInfluence = 1, 0
	beam.FaceCamera = true
	beam.Segments = 1
	beam.Parent = from
	return {
		beam = beam,
		aim = function(start: Vector3, stop: Vector3)
			from.Position, to.Position = start, stop
		end,
	}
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
