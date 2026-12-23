--!strict
-- The pictures of a crate film: a live broadcast out of the player's own dock. The crane of the bay lowers the crate, it opens in
-- front of the camera, the best part shows as a flat black outline, and then the part itself stands there with its name.
-- After the calls of Zenless Zone Zero and the shows of THE FINALS (docs/screens/crate-film.md). `Shared.CrateFilm` has the timing.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateFilm = require(Shared:WaitForChild("CrateFilm"))
local Crates = require(Shared:WaitForChild("Crates"))
local GameSound = require(Shared:WaitForChild("GameSound"))
local Grades = require(Shared:WaitForChild("Grades"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local Parts = require(Shared:WaitForChild("Parts"))
local Cases = require(script.Parent:WaitForChild("CrateModels"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local CrateShow = {}

local V, CF, turned, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local share, smooth, early, over = CrateFilm.share, CrateFilm.smooth, CrateFilm.early, CrateFilm.over
local YELLOW, INK, CREAM = Color3.fromHex("FFE500"), Color3.fromHex("0B0C10"), Color3.fromHex("F6EFDC")
local WHITE = Color3.new(1, 1, 1)
local LOUD = FilmKit.font("Montserrat", Enum.FontWeight.Heavy, true)
local PLAIN = FilmKit.font("Montserrat", Enum.FontWeight.Bold)
-- The crate is this many times its size on the pad, so it fills the dock like the parts it holds. It hangs from the crane of the bay,
-- which is this high over the deck, and starts this high.
local BIG, CRANE_HIGH, HANGS_FROM = 4.6, 176, 112
-- The big words behind the crate and the part, in studs.
local SIGN = V(176, 56, 0.2)
-- When in the first shot it touches the deck, as a share of the shot.
local LANDS = 0.72
-- How long a card needs to wipe over the picture, in seconds.
local WIPE = 0.16

export type Film = { gui: ScreenGui, skipWords: TextLabel, draw: (now: number) -> (), destroy: () -> () }

-- A card of dots that get smaller from one row to the next, as in print.
local function dots(
	parent: Instance,
	x: number,
	y: number,
	across: number,
	down: number,
	color: Color3,
	layer: number
): Frame
	local holder = Instance.new("Frame")
	holder.BackgroundTransparency = 1
	holder.Position = UDim2.fromOffset(x, y)
	holder.ZIndex = layer
	holder.Parent = parent
	for row = 0, down - 1 do
		local size = 38 * (row + 1) / down
		for column = 0, across - 1 do
			local dot = FilmKit.bar(
				holder,
				(column + if row % 2 == 0 then 0.25 else 0.75) * 40,
				row * 40,
				size,
				size,
				color,
				layer
			)
			Ui.corner(dot, 20)
		end
	end
	return holder
end

-- The part as one flat shape in `color`, for the card with the outline.
local function flatPart(parent: Instance, id: string, color: Color3, layer: number): (ViewportFrame, Camera, number)
	local view = Instance.new("ViewportFrame")
	view.AnchorPoint = Vector2.new(0.5, 0.5)
	view.BackgroundTransparency = 1
	view.ImageColor3 = color
	view.Ambient, view.LightColor = WHITE, WHITE
	view.ZIndex = layer
	local model = Instance.new("Model")
	local block = PartBlock.create(id, 1, CFrame.identity)
	block.Parent = model
	for _, piece in model:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.Color, piece.Material, piece.MaterialVariant = WHITE, Enum.Material.SmoothPlastic, ""
		end
	end
	local _, size = model:GetBoundingBox()
	model.Parent = view
	local camera = Instance.new("Camera")
	camera.FieldOfView = 24
	camera.Parent = view
	view.CurrentCamera = camera
	view.Parent = parent
	return view, camera, size.Magnitude / 2 / math.tan(rad(12))
end

-- `deck` is the middle of the player's dock, with its front toward the arena. `best` is the ID of the best part inside.
function CrateShow.build(
	name: string,
	camera: Camera,
	deck: CFrame,
	id: string,
	best: string,
	shots: { CrateFilm.Shot }
): Film
	local part = Parts.list[best]
	local grade, strength = part.grade, CrateFilm.strength(part.grade)
	local color = Ui.gradeColor(grade)
	local isStill = GuiService.ReducedMotionEnabled
	local isLight = isStill or UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local kit = FilmKit.new(name, camera.ViewportSize)
	local page, wide, high = kit.page, kit.wide, kit.high
	local function at(x: number, y: number, z: number): Vector3
		return (deck * CF(x, y, z)).Position
	end
	local opens = assert(CrateFilm.starts(shots, "Open"))
	local outlines = CrateFilm.starts(shots, "Outline")
	local reveals = assert(CrateFilm.starts(shots, "Reveal"))
	local lands = shots[1].lasts * LANDS

	-- ---------- the dock
	local crate, lid = Cases.create(id)
	local cracks: { BasePart } = {}
	for _, piece in crate:GetDescendants() do
		if piece:IsA("BasePart") and piece.Name == "Cracks" then
			table.insert(cracks, piece)
		end
	end
	crate:ScaleTo(BIG)
	crate.Parent = kit.folder
	-- Its front is at +Z, and the dock's front at -Z.
	local stands = deck * turned(0, math.pi - rad(16), 0)
	local tall = crate:GetExtentsSize().Y
	local chains = {}
	for side = -1, 1, 2 do
		local chain = FilmKit.block(kit, Vector3.one, deck, Color3.fromHex("24262B"), Enum.Material.Metal)
		table.insert(chains, { part = chain, side = side })
	end
	FilmKit.lamp(kit, at(-50, 90, -110), Color3.fromHex("FFF2C0"), 1.2, 170)
	local rimLamp = FilmKit.lamp(kit, at(84, 60, -20), WHITE, 2, 100)
	local mouthLamp = FilmKit.lamp(kit, at(0, tall, 0), WHITE, 0, 70)
	local spots = {}
	for side = -1, 1, 2 do
		local spot = FilmKit.shaft(kit, if side < 0 then YELLOW else WHITE, 3, 66, 0.5)
		table.insert(spots, { shaft = spot, side = side })
	end
	local shafts = {}
	for order = 1, 2 + strength * 2 do
		local shaft = FilmKit.shaft(kit, if order % 2 == 0 then color else color:Lerp(WHITE, 0.7), 4, 24, 0.3)
		shaft.beam.Enabled = false
		table.insert(shafts, shaft)
	end
	local dust = FilmKit.air(kit, deck * CF(0, 3, 0), V(56, 2, 44), {
		picture = FilmKit.SMOKE,
		color = Color3.fromHex("B9AE9C"),
		rate = 0,
		lasts = NumberRange.new(0.8, 1.6),
		speed = NumberRange.new(14, 34),
		size = NumberSequence.new(6, 20),
		clear = 0.6,
		pull = V(0, 2, 0),
		glows = 0,
	})
	local sparks = FilmKit.air(kit, deck * CF(0, tall * 0.8, 0), V(40, 4, 26), {
		picture = FilmKit.SPARK,
		color = color:Lerp(WHITE, 0.5),
		rate = 0,
		lasts = NumberRange.new(0.7, 1.8),
		speed = NumberRange.new(20, 60),
		size = NumberSequence.new(1.4, 0),
		clear = 0,
		pull = V(0, -26, 0),
		glows = 1,
	})
	-- The part floats over the open crate. Its longest side runs across the picture.
	local shows = FilmKit.part(best, CFrame.identity, isLight)
	local reach = shows.size.Magnitude
	local partAt = math.max(tall * 0.62 + shows.size.Y / 2 + 6, 44)
	local across = if shows.size.Z > shows.size.X * 1.3 then V(1, 0.1, -0.42) else V(0.5, 0.05, -1)
	local rest = CFrame.lookAlong(at(4, partAt, -8), deck:VectorToWorldSpace(across).Unit)
	-- Behind the part stands the name of its grade, as big as the dock.
	local wall = FilmKit.block(kit, SIGN, deck * CF(0, partAt + 14, 44) * turned(0, 0, rad(5)), WHITE)
	wall.Transparency = 1
	local sign = Instance.new("SurfaceGui")
	sign.Face = Enum.NormalId.Front
	sign.LightInfluence = 0
	sign.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	-- Words can't be more than 100 pixels high, so a stud gets few of them.
	sign.PixelsPerStud = 120 / SIGN.Y
	sign.Parent = wall
	local gradeName = Instance.new("TextLabel")
	gradeName.AnchorPoint = Vector2.new(0.5, 0.5)
	gradeName.Position = UDim2.fromScale(0.5, 0.5)
	gradeName.Size = UDim2.fromScale(1, 1)
	gradeName.BackgroundTransparency = 1
	gradeName.FontFace = LOUD
	gradeName.TextScaled = true
	gradeName.TextColor3 = YELLOW
	gradeName.Text = "OPEN!"
	gradeName.Visible = false
	gradeName.Parent = sign
	local signEdge = Ui.stroke(gradeName, INK, 4)
	signEdge.LineJoinMode = Enum.LineJoinMode.Miter
	local signScale = Instance.new("UIScale")
	signScale.Parent = gradeName

	-- ---------- the broadcast
	local air = Instance.new("Frame")
	air.BackgroundTransparency = 1
	air.Size = UDim2.fromScale(1, 1)
	air.ZIndex = 5
	air.Parent = page
	for _, x in { 0, 1 } do
		for _, y in { 0, 1 } do
			local left, top = if x == 0 then 46 else wide - 46, if y == 0 then 84 else high - 46
			local toward, down = if x == 0 then 37 else -37, if y == 0 then 37 else -37
			FilmKit.bar(air, left + toward, top, 74, 8, WHITE, 5)
			FilmKit.bar(air, left, top + down, 8, 74, WHITE, 5)
		end
	end
	FilmKit.bar(air, 181, 153, 178, 62, Color3.fromHex("E0252C"), 6)
	local lit = FilmKit.bar(air, 123, 153, 22, 22, WHITE, 7)
	Ui.corner(lit, 11)
	FilmKit.words(air, "LIVE", 146, 153, 42, 120, LOUD, WHITE, 7)
	local skipWords = FilmKit.words(page, "", wide - 92, 40, 28, 600, PLAIN, WHITE, 12, Enum.TextXAlignment.Right).label
	Ui.stroke(skipWords, INK, 3)

	-- The name of the crate runs through at the bottom while it comes down.
	local ticker = FilmKit.bar(page, wide / 2, high - 128, wide * 1.2, 92, YELLOW, 6)
	ticker.Rotation = -3
	local tape = FilmKit.words(
		ticker,
		string.rep(`{string.upper(Crates.list[id].name)}   ///   `, 8),
		0,
		46,
		58,
		math.huge,
		LOUD,
		INK,
		7
	).label

	-- While it opens, black slabs and dots of print frame the picture.
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.Size = UDim2.fromScale(1, 1)
	frame.ZIndex = 3
	frame.Visible = false
	frame.Parent = page
	local function addSlab(x: number, lineAt: number, tint: Color3)
		local slab = FilmKit.bar(frame, x, high * 0.55, 420, high * 1.4, INK, 3)
		slab.Rotation = 12
		FilmKit.bar(slab, lineAt, high * 0.7, 26, high * 1.4, tint, 4)
	end
	addSlab(-50, 433, YELLOW)
	addSlab(wide + 60, -13, color)
	if not isLight then
		dots(frame, -30, high - 520, 9, 14, YELLOW, 5)
	end

	-- The card with the outline.
	local card = Instance.new("Frame")
	card.BackgroundColor3 = color:Lerp(INK, 0.12)
	card.BorderSizePixel = 0
	card.Size = UDim2.fromScale(1, 1)
	card.ClipsDescendants = true
	card.ZIndex = 8
	card.Visible = false
	card.Parent = page
	local rays: { Frame } = {}
	local views: { { view: ViewportFrame, camera: Camera, off: Vector2 } } = {}
	local distance = 0
	if outlines then
		for order = 0, 11 do
			local ray = FilmKit.bar(card, wide / 2, high * 0.47, wide * 1.6, 74, color:Lerp(INK, 0.32), 8)
			ray.Rotation = order * 15
			local thin = Instance.new("UIGradient")
			thin.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0),
				NumberSequenceKeypoint.new(0.42, 0.2),
				NumberSequenceKeypoint.new(0.5, 1),
				NumberSequenceKeypoint.new(0.58, 0.2),
				NumberSequenceKeypoint.new(1, 0),
			})
			thin.Parent = ray
			table.insert(rays, ray)
		end
		if not isLight then
			dots(card, 0, high - 460, math.ceil(wide / 40), 12, INK, 9)
		end
		local number = FilmKit.words(
			card,
			tostring(grade),
			wide / 2,
			high * 0.45,
			900,
			wide,
			LOUD,
			CREAM,
			9,
			Enum.TextXAlignment.Center
		)
		number.label.Rotation = -8
		-- A light copy behind the black one lifts it off the card.
		local function addFlat(tint: Color3, off: Vector2, layer: number)
			local view, eye, far = flatPart(card, best, tint, layer)
			view.Size = UDim2.fromOffset(high * 1.5, high * 0.95)
			table.insert(views, { view = view, camera = eye, off = off })
			distance = far
		end
		addFlat(CREAM, Vector2.new(-18, 16), 10)
		addFlat(INK, Vector2.zero, 11)
		local ask = FilmKit.bar(card, 380, 200, 1000, 112, INK, 12)
		ask.Rotation = -8
		FilmKit.words(ask, "WHAT'S IN IT?", 210, 56, 84, 700, LOUD, YELLOW, 13)
		local strap = FilmKit.bar(card, wide / 2, high - 90, wide, 84, INK, 12)
		FilmKit.words(
			strap,
			string.upper(Parts.jobs[best] or part.kind),
			wide / 2,
			42,
			52,
			wide * 0.8,
			LOUD,
			CREAM,
			13,
			Enum.TextXAlignment.Center
		)
	end

	-- The name of the part.
	local slab = FilmKit.bar(page, 0, high - 199, 1010, 150, INK, 6)
	slab.AnchorPoint = Vector2.new(0, 0.5)
	slab.Rotation = -4
	slab.Visible = false
	FilmKit.bar(slab, 430, 157, 860, 16, color, 7)
	FilmKit.words(slab, string.upper(part.name), 132, 75, 104, 820, LOUD, WHITE, 8)
	local label = FilmKit.bar(slab, 385, -34, 470, 56, YELLOW, 7)
	FilmKit.words(label, `{string.upper(Grades.names[grade])}  {grade}/12`, 20, 28, 38, 430, LOUD, INK, 8)

	-- Black slabs that wipe from one shot to the next.
	local wipes: { Frame } = {}
	for order, tint in { INK, YELLOW, color } do
		local wipe = FilmKit.bar(page, 0, high / 2, wide * 0.7, high * 1.5, tint, 15 + order)
		wipe.Rotation = 12
		wipe.Visible = false
		table.insert(wipes, wipe)
	end
	local cuts: { number } = { reveals }
	if outlines then
		table.insert(cuts, outlines)
	end

	-- ---------- every frame
	local done: { [string]: boolean } = {}
	local function once(what: string, from: number, now: number, run: () -> ())
		if now >= from and not done[what] then
			done[what] = true
			run()
		end
	end

	local function draw(now: number)
		local shot, since = CrateFilm.at(shots, now)
		local through = math.clamp(since / shot.lasts, 0, 1)
		local tint = WHITE:Lerp(color, CrateFilm.colored(shots, now))
		rimLamp.Color, mouthLamp.Color = tint, tint
		for _, crack in cracks do
			crack.Color = tint
		end
		lit.BackgroundTransparency = if now % 1 < 0.6 then 0 else 0.8

		-- The crane lets it down, and it swings out.
		local down = early(share(0, lands, now))
		local up = HANGS_FROM * (1 - down)
		local swing = if isStill then 0 else math.sin(now * 5) * 0.05 * (1 - down)
		local strain = if isStill or shot.name ~= "Open"
			then 0
			else share(0, 0.45, through) * (1 - share(0.45, 0.5, through))
		crate:PivotTo(
			stands
				* CF(math.sin(now * 71) * 0.4 * strain, up + math.abs(math.sin(now * 39)) * 0.7 * strain, 0)
				* turned(0, 0, swing + math.sin(now * 57) * 0.02 * strain)
		)
		local open = if now < opens then 0 else over(share(0.45, 0.8, since / CrateFilm.OPEN[strength]))
		local motion = Cases.motion(id, math.max(open, 0))
		lid:PivotTo(crate:GetPivot() * CF(motion.Position * BIG) * motion.Rotation)
		for _, chain in chains do
			chain.part.Transparency = if now > lands + 0.1 then 1 else 0
			FilmKit.stretch(
				chain.part,
				(crate:GetPivot() * CF(24 * chain.side, tall - 4, 0)).Position,
				at(6 * chain.side, CRANE_HIGH, 0),
				1.2
			)
		end
		once("land", lands, now, function()
			dust:Emit(if isLight then 20 else 60)
			GameSounds.play("CrateLand")
		end)
		once("rattle", opens, now, function()
			GameSounds.play("CrateRattle")
		end)
		local bursts = opens + CrateFilm.OPEN[strength] * 0.45
		once("burst", bursts, now, function()
			sparks:Emit((if isLight then 20 else 50) * strength)
			GameSounds.play(GameSound.crate(grade))
			gradeName.Visible = strength >= 2
		end)
		once("reveal", reveals, now, function()
			shows.model.Parent = kit.folder
			gradeName.Text = string.upper(Grades.names[grade])
			gradeName.TextColor3 = color
			gradeName.Visible = true
			slab.Visible = true
			GameSounds.play("Reveal")
		end)
		local lit2 = share(0, 0.25, now - bursts)
		mouthLamp.Brightness = lit2 * (1 + strength * 0.75)
		for order, shaft in shafts do
			shaft.beam.Enabled = now >= bursts and (shot.name == "Open" or strength >= 3)
			local x = (order - (#shafts + 1) / 2) * 50 / #shafts
			local lean = if isStill then 0 else math.sin(now * 1.4 + order * 2) * 6
			local mouth = crate:GetPivot() * CF(x, tall * 0.72, 0)
			FilmKit.aim(shaft, mouth.Position, (mouth * CF(x * 2 + lean, 70 * lit2, -8)).Position)
		end
		for _, spot in spots do
			local sweep = if isStill then 0 else math.sin(now * 1.1 + spot.side) * 10
			FilmKit.aim(spot.shaft, at(86 * spot.side, 148, -70), at(-6 * spot.side + sweep, 0, 0))
		end
		signScale.Scale = if shot.name == "Reveal"
			then over(share(0, 0.28, since))
			else over(share(0, 0.25, now - bursts))

		-- The part turns slowly the whole time it shows.
		if shot.name == "Reveal" then
			local rise = early(share(0, 0.5, since))
			local sway = if isStill then 0 else math.sin(since * 0.9) * 0.05
			shows.block.CFrame = (rest - deck.UpVector * 10 * (1 - rise)) * turned(sway * 0.5, sway, 0)
			shows.play(now)
		end

		-- ---------- the camera
		local from, to, field, roll
		if shot.name == "Arrive" then
			-- Low on the deck. It follows the crate down.
			local eased = if isStill then 1 else smooth(through)
			from = at(-34 - 4 * eased, 15, -158 + 16 * eased)
			to = at(4, math.max(up * 0.7 + tall * 0.5, tall * 0.5), 0)
			field, roll = 54, -5
		elseif shot.name == "Open" or shot.name == "Outline" then
			local eased = if isStill then 0 else early(through)
			from = at(-24 + 8 * eased, 12, -104 + 12 * eased)
			to = at(2, tall * 0.62, 0)
			field, roll = 58, 7
		else
			-- Far enough back for the longest part.
			local eased = if isStill then 1 else early(share(0, 0.7, since))
			local back = math.max(reach * 0.9, 34) + 22 * (1 - eased) - (if isStill then 0 else since * 1.2)
			local look = rest.Position
			from = look + deck:VectorToWorldSpace(V(-0.24, -0.16, -1)).Unit * back
			to = look - deck.UpVector * reach * 0.09
			field, roll = 56, -4
		end
		camera.FieldOfView = field
		camera.CFrame = CFrame.lookAt(from, to) * turned(0, 0, rad(roll))
		camera.Focus = CF(to)

		-- ---------- the page
		local isCard = shot.name == "Outline"
		card.Visible = isCard
		air.Visible = not isCard
		if isCard then
			local slide = if isStill then 0 else (through - 0.5) * 60
			for order, ray in rays do
				ray.Rotation = order * 15 + if isStill then 0 else since * 14
			end
			for _, each in views do
				each.view.Position = UDim2.fromOffset(wide / 2 + each.off.X + slide, high * 0.46 + each.off.Y)
				each.view.Rotation = -8
				each.camera.CFrame = CFrame.lookAt(V(1, 0.12, -0.16).Unit * distance * 1.05, Vector3.zero)
			end
		end
		frame.Visible = shot.name == "Open"
		frame.Position = UDim2.fromOffset(0, if isStill then 0 else 60 * (1 - early(share(0, 0.3, since))))
		ticker.Visible = shot.name == "Arrive"
		ticker.Position = UDim2.fromOffset(wide / 2 + wide * 1.3 * (1 - early(share(0.1, 0.4, now))), high - 128)
		tape.Position = UDim2.fromOffset(if isStill then 0 else -now * 160, 46)
		if slab.Visible then
			slab.Position = UDim2.fromOffset(-60 - 1100 * (1 - early(share(0.18, 0.5, since))), high - 199)
		end
		for order, wipe in wipes do
			wipe.Visible = false
			for _, cut in cuts do
				local moved = share(cut - WIPE, cut + WIPE, now - (order - 2) * 0.03)
				if moved > 0 and moved < 1 and not isStill then
					wipe.Visible = true
					wipe.Position = UDim2.fromOffset(wide * (-0.6 + 2.2 * moved), high / 2)
				end
			end
		end
	end

	return {
		gui = kit.gui,
		skipWords = skipWords,
		draw = draw,
		destroy = function()
			-- It isn't in the folder before the reveal.
			shows.model:Destroy()
			FilmKit.destroy(kit)
		end,
	}
end

return CrateShow
