--!strict
-- What a crate film hangs in the sky: the film's own skies as walls far behind everything. Sun, black disc and rays are in
-- the pictures. Also the eclipse's clock.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmSky = {}

export type Sky = {
	-- Shows the sky of a shot around the camera. `t` is the time in the shot, and `sun` where the black sun stands while the
	-- crate falls, in the shot's own axes.
	behind: (shot: KingpinShots.Shot, t: number, sun: Vector3?) -> (),
	-- Whether all skies of this shot are there. Only counts while `behind` shows it.
	isLoaded: (shot: KingpinShots.Shot) -> boolean,
}

-- How dark the yard is in the film while the black disc slides over the sun, one value every 0.2 s.
-- stylua: ignore
local DUSK = { 0, 0.05, 0.14, 0.24, 0.38, 0.56, 0.68, 0.76, 0.8, 0.825, 0.85, 0.875, 0.91, 0.96, 1 }
-- How many cards make up one uploaded picture, across and down: a part can't be larger than 2,048 studs. A sky is two
-- pictures wide, each this many pixels wide and high.
local CARDS, PIXELS = 3, 1024
-- Weak devices don't draw a card this far away, and neither do most phones. They do draw a mesh whose box reaches around the
-- camera, which was tried in Studio on 2026-12-25. So every picture hangs behind the cards once more, on such a mesh.
-- These are their distances: the night, and the day's pictures. The next one of those comes in before the one of this moment,
-- and the one after it waits behind, so it is loaded by then.
local BACKUP = { night = 6100, now = 5700, next = 5640, waits = 5760 }
-- After the camera broke through the clouds, the day's sky goes away between these two moments: the night behind it has just come
-- into the world, and is black until the first one. The sky up there is turned a little, so that the black sun and the stars stay
-- where they were.
local DAY_GOES, DAY_GONE, DAY_TURNED = 0.17, 0.3, CFrame.Angles(0, 0.0427, 0)
-- Meanwhile it hangs at this share of its distance, just as large to see, before the black sun. Next to the night, Roblox draws some
-- cards of the night over it.
local DAY_NEAR = 0.15
-- The night's pictures end a little below the horizon, and between the clouds of the fall one can see farther down. There is
-- their lowest color, this many studs away, this high seen from one stud away, and this far over their edge.
local UNDER, UNDER_FAR, UNDER_HIGH, UNDER_LAPS = Color3.fromRGB(4, 16, 32), 950, 1.6, 0.01
-- The black sun of the fall is a card this far away, with edges this far from its middle when seen from one stud away.
-- Only the disc and its rays are on it.
local SUN_FAR, SUN_EDGE = 2000, 0.4
-- The black sun of the fall hangs nearer, so that weak devices draw it too: up to 1,200 studs at the third graphics level. The
-- crate is at most 770 studs away there.
local BLACK_FAR = 1100
-- The sun with the black disc moves too much for that: it has a small picture for every 0.09 s of the day shot, cut out of
-- the sky at this pixel. Each picture is this wide and high, and a border of 2 pixels isn't shown. Roblox
-- draws an uploaded picture at 1024 pixels at most, so a sheet holds four.
local SUN_EVERY, SUN_COUNT, SUN_PER_SHEET, SUN_ACROSS = 0.09, 32, 4, 2
local SUN_AT, SUN_PIXELS, SUN_SHOWN = Vector2.new(817, 157), 512, 508
-- Which of the day's pictures shows at each of these moments. 0.3 is the first one with 30% of the second over it.
-- stylua: ignore
local STEPS = {
	0, 0, 0, 0, 0.31, 0.83, 1.14, 1.42, 1.68, 1.87, 2, 2.28, 2.53, 2.75, 2.93, 3.12, 3.35, 3.58, 3.82, 4.03, 4.4, 4.68,
	4.89, 5.08, 5.47, 5.84, 6.2, 6.51, 6.73, 6.87, 6.97, 6.98,
}

-- How dark it is at this time of the day shot, from the bright day (0) to the night of the eclipse (1).
function FilmSky.dark(t: number): number
	local x = math.clamp(t / 0.2, 0, #DUSK - 1.001)
	return FilmKit.mix(DUSK[x // 1 + 1], DUSK[x // 1 + 2], x % 1)
end

function FilmSky.new(stage: FilmKit.Stage, camera: Camera): Sky
	local kit = stage.kit
	local frame = kit.frame

	-- A picture on a mesh: `own` is how it is turned, and the others are its middle and its size, seen from one stud away.
	type Sheet = { part: Part, mesh: SpecialMesh, own: CFrame, x: number, y: number, wide: number, high: number }
	type Pane = {
		group: Folder,
		cards: { { part: Part, own: CFrame, size: Vector3 } },
		-- The share of their distance that the cards hang at.
		away: number,
		faces: { SurfaceGui },
		-- For each step, its pieces on all cards.
		pictures: { { ImageLabel } },
		-- For each step, the same pictures on meshes.
		sheets: { { Sheet } },
		-- Its pictures as dots, there from two shots before its turn.
		dots: { ImageLabel },
	}
	-- A card of this many studs that carries pictures.
	local function card(pane: Pane, size: Vector2, own: CFrame, pixels: number): SurfaceGui
		local part = FilmKit.part()
		part.CastShadow = false
		part.Transparency = 1
		assert(math.max(size.X, size.Y) <= 2048, "a card of the sky is larger than a part can be")
		part.Size = Vector3.new(size.X, size.Y, 0.2)
		part.Parent = pane.group
		table.insert(pane.cards, { part = part, own = own, size = part.Size })
		local face = FilmKit.face(part, Enum.NormalId.Back, pixels, pixels)
		face.MaxDistance = 1e6
		face.ZOffset = -1
		face.ZIndexBehavior = Enum.ZIndexBehavior.Global
		table.insert(pane.faces, face)
		return face
	end
	local function empty(name: string): Pane
		return {
			group = FilmKit.group(stage, `Sky-{name}`),
			cards = {},
			away = 1,
			faces = {},
			pictures = {},
			sheets = {},
			dots = {},
		}
	end
	-- `away` keeps skies that lie over each other apart.
	local function hang(out: Pane, pane: KingpinShots.Pane, name: string, away: number)
		local steps = pane.steps or 1
		for step = 1, steps do
			out.pictures[step] = out.pictures[step] or {}
		end
		local across, down = 2 * CARDS, pane.rows * CARDS
		local wide, high = (pane.right - pane.left) * away / across, (pane.high - pane.low) * away / down
		local toward = CFrame.lookAlong(Vector3.zero, pane.facing, pane.up or Vector3.yAxis)
		for i = 0, across - 1 do
			for j = 0, down - 1 do
				local spot =
					Vector3.new(pane.left * away + (i + 0.5) * wide, pane.high * away - (j + 0.5) * high, -away)
				local face = card(out, Vector2.new(wide, high), toward * CFrame.new(spot), 512)
				for step = 1, steps do
					local own = if pane.steps then `{name}{step}` else name
					local number = j // CARDS * 2 + i // CARDS + 1
					local picture = FilmKit.image(kit.picture(`sky-{own}-{number}`), face)
					picture.ImageRectOffset = Vector2.new(i % CARDS, j % CARDS) * PIXELS / CARDS
					picture.ImageRectSize = Vector2.new(PIXELS, PIXELS) / CARDS
					picture.ZIndex = step
					table.insert(out.pictures[step], picture)
				end
			end
		end
		wide, high = (pane.right - pane.left) / 2, (pane.high - pane.low) / pane.rows
		for step = 1, steps do
			out.sheets[step] = out.sheets[step] or {}
			for number = 1, 2 * pane.rows do
				local part = FilmKit.part()
				part.CastShadow = false
				part.Material = Enum.Material.SmoothPlastic
				part.Transparency = 1
				part.Size = Vector3.one
				local mesh = kit.pane()
				local own = if pane.steps then `{name}{step}` else name
				mesh.TextureId = kit.picture(`sky-{own}-{number}`)
				table.insert(out.dots, FilmKit.dot(stage, `sky-{own}-{number}`))
				mesh.Parent = part
				part.Parent = out.group
				table.insert(out.sheets[step], {
					part = part,
					mesh = mesh,
					own = toward,
					x = pane.left + ((number - 1) % 2 + 0.5) * wide,
					y = pane.high - ((number - 1) // 2 + 0.5) * high,
					wide = wide,
					high = high,
				})
			end
		end
	end
	-- Hangs these pictures on their meshes, `away` from the camera at `around`. Light falls on a mesh, so it gets the color that
	-- makes up for it.
	local function hangSheets(sheets: { Sheet }, around: CFrame, away: number, transparency: number)
		for _, sheet in sheets do
			local place = around * sheet.own
			-- The part stands where the picture is seen, so that Roblox draws it before what is nearer.
			sheet.part.CFrame = place * CFrame.new(sheet.x * away, sheet.y * away, -away)
			sheet.part.Transparency = transparency
			sheet.mesh.Offset = Vector3.new(0, 0, away)
			sheet.mesh.Scale = Vector3.new(sheet.wide * away, sheet.high * away, away)
			sheet.mesh.VertexColor = FilmKit.unlit(place.LookVector)
		end
	end
	local panes: { [string]: Pane } = {}
	for key, pane in KingpinShots.PANES do
		panes[key] = empty(key)
		hang(panes[key], pane, key, KingpinShots.SKY)
	end
	local night = empty("night")
	for key, pane in KingpinShots.NIGHT do
		hang(night, pane, `night-{key}`, KingpinShots.SKY + 40)
	end

	-- The black sun of the fall, with its rays.
	local black = empty("sun")
	local blackFace = card(black, Vector2.one * 2 * SUN_EDGE * BLACK_FAR, CFrame.identity, PIXELS)
	FilmKit.image(kit.picture("sun"), blackFace)
	table.insert(black.dots, FilmKit.dot(stage, "sun"))

	-- The sun and what is around it, as small pictures that fade into each other: see SUN_EVERY.
	local dusk: { { ImageLabel } } = { {}, {} }
	do
		local pane, sky = KingpinShots.PANES.day, panes.day
		-- Much nearer than the sky it lies on. Next to it, it would be hidden by some of the sky's cards, and larger than a
		-- part can be.
		local wide, high = (pane.right - pane.left) * SUN_FAR / (2 * PIXELS), (pane.high - pane.low) * SUN_FAR / PIXELS
		local middle = SUN_AT + Vector2.new(SUN_PIXELS, SUN_PIXELS) / 2
		local spot = Vector3.new(pane.left * SUN_FAR + middle.X * wide, pane.high * SUN_FAR - middle.Y * high, -SUN_FAR)
		local own = CFrame.lookAlong(Vector3.zero, pane.facing) * CFrame.new(spot)
		local face = card(sky, Vector2.new(wide, high) * SUN_SHOWN, own, SUN_PIXELS)
		for sheet = 1, SUN_COUNT / SUN_PER_SHEET do
			table.insert(sky.dots, FilmKit.dot(stage, `dusk-{sheet}`))
		end
		for layer, sheets in dusk do
			for sheet = 1, SUN_COUNT / SUN_PER_SHEET do
				local picture = FilmKit.image(kit.picture(`dusk-{sheet}`), face)
				picture.ImageRectSize = Vector2.new(SUN_SHOWN, SUN_SHOWN)
				picture.ZIndex = layer
				sheets[sheet] = picture
			end
		end
	end
	local function drawSun(t: number, isDay: boolean)
		local at = math.clamp(t / SUN_EVERY, 0, SUN_COUNT - 1)
		for layer, sheets in dusk do
			local cell = math.min(at // 1 + layer - 1, SUN_COUNT - 1)
			for sheet, picture in sheets do
				local isShown = isDay and cell // SUN_PER_SHEET + 1 == sheet
				picture.ImageTransparency = if not isShown then 1 elseif layer == 1 then 0 else 1 - at % 1
				if isShown then
					local own = cell % SUN_PER_SHEET
					local border = (SUN_PIXELS - SUN_SHOWN) / 2
					picture.ImageRectOffset =
						Vector2.new(own % SUN_ACROSS * SUN_PIXELS + border, own // SUN_ACROSS * SUN_PIXELS + border)
				end
			end
		end
	end

	local under = empty("under")
	for _, pane in { KingpinShots.NIGHT.ahead, KingpinShots.NIGHT.aside } do
		local size = Vector2.new(pane.right - pane.left, UNDER_HIGH)
		local spot = Vector3.new((pane.left + pane.right) / 2, pane.low + UNDER_LAPS - UNDER_HIGH / 2, -1)
		local own = CFrame.lookAlong(Vector3.zero, pane.facing) * CFrame.new(spot * UNDER_FAR)
		local plain = Instance.new("Frame")
		plain.Size = UDim2.fromScale(1, 1)
		plain.BorderSizePixel = 0
		plain.BackgroundColor3 = UNDER
		plain.Parent = card(under, size * UNDER_FAR, own, 16)
	end

	local function place(pane: Pane, isShown: boolean, turned: CFrame, brightness: number, away: number)
		FilmKit.show(stage, pane.group, isShown)
		if not isShown then
			return
		end
		local around = CFrame.new(camera.CFrame.Position) * frame.Rotation * turned
		for _, one in pane.cards do
			one.part.CFrame = around * (one.own.Rotation + one.own.Position * away)
			if pane.away ~= away then
				one.part.Size = Vector3.new(one.size.X * away, one.size.Y * away, one.size.Z)
			end
		end
		pane.away = away
		for _, face in pane.faces do
			face.Brightness = brightness
		end
		-- The day's pictures change, so those hang themselves.
		if #pane.sheets == 1 then
			hangSheets(pane.sheets[1], around, if pane == night then BACKUP.night else BACKUP.now, 0)
		end
	end
	-- The day's picture of this step on its meshes, so far there as `own` says, with the next one that far over it.
	local function hangDay(turned: CFrame, step: number, own: number, next: number)
		local around = CFrame.new(camera.CFrame.Position) * frame.Rotation * turned
		for i, sheets in panes.day.sheets do
			if i == step then
				hangSheets(sheets, around, BACKUP.now, 1 - own)
			elseif i == step + 1 then
				hangSheets(sheets, around, BACKUP.next, 1 - next)
			else
				hangSheets(sheets, around, BACKUP.waits, if i == step + 2 then 0 else 1)
			end
		end
	end

	-- Not behind a sky of the shot's own: the two cross each other, and a cloud ended in a straight edge there.
	local function isAtNight(shot: KingpinShots.Shot): boolean
		return shot.place ~= "void" and shot.pane == nil
	end
	local function skiesOf(shot: KingpinShots.Shot): { Pane }
		local found: { Pane } = {}
		if shot.pane then
			table.insert(found, panes[shot.pane])
		end
		if isAtNight(shot) then
			table.insert(found, night)
		end
		if shot.name == "fall" then
			table.insert(found, black)
			table.insert(found, panes.day)
		end
		return found
	end
	local lastShot: KingpinShots.Shot? = nil
	local function fetch(shot: KingpinShots.Shot)
		if lastShot == shot then
			return
		end
		lastShot = shot
		local number = table.find(KingpinShots.SHOTS, shot) or 1
		local soon: { [Pane]: boolean } = {}
		for i = number, math.min(number + 2, #KingpinShots.SHOTS) do
			for _, pane in skiesOf(KingpinShots.SHOTS[i]) do
				soon[pane] = true
			end
		end
		for _, pane in { panes.day, panes.show, night, black } do
			for _, dot in pane.dots do
				dot.Visible = soon[pane] == true
			end
		end
	end

	return {
		isLoaded = function(shot)
			for _, pane in skiesOf(shot) do
				for _, dot in pane.dots do
					if not dot.IsLoaded then
						return false
					end
				end
			end
			return true
		end,
		behind = function(shot, t, sun)
			fetch(shot)
			local brightness = FilmKit.cardBrightness()
			local isFall = shot.name == "fall"
			for key, pane in panes do
				local goes = key == "day" and isFall and t < DAY_GONE
				local turned, away = CFrame.identity, 1
				if goes then
					turned, away = DAY_TURNED, DAY_NEAR
				end
				place(pane, key == shot.pane or goes, turned, brightness, away)
			end
			place(night, isAtNight(shot), KingpinShots.skyTurned(shot.at + t), brightness, 1)
			place(under, isFall, KingpinShots.skyTurned(shot.at + t), brightness, 1)
			if sun then
				black.cards[1].own = CFrame.lookAlong(Vector3.zero, sun) * CFrame.new(0, 0, -BLACK_FAR)
			end
			place(black, sun ~= nil, CFrame.identity, brightness, 1)
			if shot.pane == "day" or (isFall and t < DAY_GONE) then
				local stays = 1 - FilmKit.clamp((t - DAY_GOES) / (DAY_GONE - DAY_GOES))
				-- Each picture comes in over the one before it.
				local at = math.clamp(t / SUN_EVERY, 0, #STEPS - 1.001)
				local step = FilmKit.mix(STEPS[at // 1 + 1], STEPS[at // 1 + 2], at % 1)
				local steps = panes.day.pictures
				for i, pictures in steps do
					local shown = FilmKit.clamp(step - i + 2)
					if isFall then
						shown = if i == #steps then stays else 0
					end
					for _, picture in pictures do
						picture.ImageTransparency = 1 - shown
					end
				end
				if isFall then
					hangDay(DAY_TURNED, #steps, stays, 0)
				else
					hangDay(CFrame.identity, step // 1 + 1, 1, step % 1)
				end
				drawSun(t, not isFall)
			end
		end,
	}
end

return FilmSky
