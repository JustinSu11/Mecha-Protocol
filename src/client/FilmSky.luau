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
}

-- The eclipse's clock of the film, one value every 0.05 s.
-- stylua: ignore
local DUSK = {
	0.140, 0.147, 0.167, 0.199, 0.241, 0.288, 0.334, 0.375, 0.406, 0.426, 0.440, 0.454, 0.466, 0.478, 0.489, 0.500,
	0.509, 0.518, 0.526, 0.533, 0.540, 0.547, 0.553, 0.560, 0.566, 0.573, 0.579, 0.585, 0.591, 0.598, 0.605, 0.613,
	0.622, 0.633, 0.643, 0.654, 0.665, 0.675, 0.685, 0.696, 0.705, 0.715, 0.725, 0.735, 0.747, 0.759, 0.774, 0.792,
	0.813, 0.838, 0.864, 0.891, 0.918, 0.944, 0.966, 0.983, 1.000,
}
-- How far away the skies stand, in studs, and how many cards make up one uploaded picture: a part can't be larger than
-- 2,048 studs. A sky is two pictures wide, each this many pixels wide and high.
local FAR, CARDS, PIXELS = 4096, 3, 1024
-- After the camera broke through the clouds, the day's sky goes away in this many seconds. The sky up there is turned a
-- little, so that the black sun and the stars stay where they were.
local DAY_GOES, DAY_TURNED = 0.12, CFrame.Angles(0, 0.0427, 0)
-- The black sun of the fall is a card this far away, with edges this far from its middle when seen from one stud away. Its
-- second picture was made for a lower sun, and takes over between these seconds of the fall.
local SUN_FAR, SUN_EDGE, SUN_SINKS = 2000, 0.4, { 0.07, 0.82 }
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
	local x = math.clamp(t / 0.05, 0, #DUSK - 1.001)
	local u = FilmKit.mix(DUSK[x // 1 + 1], DUSK[x // 1 + 2], x % 1)
	return FilmKit.clamp((u - 0.12) / 0.74) ^ 1.5
end

function FilmSky.new(stage: FilmKit.Stage, camera: Camera): Sky
	local kit = stage.kit
	local frame = kit.frame

	type Pane = {
		group: Folder,
		cards: { { part: Part, own: CFrame } },
		faces: { SurfaceGui },
		-- For each step, its pieces on all cards.
		pictures: { { ImageLabel } },
	}
	-- A card of this many studs that carries pictures.
	local function card(pane: Pane, size: Vector2, own: CFrame, pixels: number): SurfaceGui
		local part = FilmKit.part()
		part.CastShadow = false
		part.Transparency = 1
		part.Size = Vector3.new(size.X, size.Y, 0.2)
		part.Parent = pane.group
		table.insert(pane.cards, { part = part, own = own })
		local face = FilmKit.face(part, Enum.NormalId.Back, pixels, pixels)
		face.MaxDistance = 1e6
		face.ZOffset = -1
		face.ZIndexBehavior = Enum.ZIndexBehavior.Global
		table.insert(pane.faces, face)
		return face
	end
	local function empty(name: string): Pane
		return { group = FilmKit.group(stage, `Sky-{name}`), cards = {}, faces = {}, pictures = {} }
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
	end
	local panes: { [string]: Pane } = {}
	for key, pane in KingpinShots.PANES do
		panes[key] = empty(key)
		hang(panes[key], pane, key, FAR)
	end
	local night = empty("night")
	for key, pane in KingpinShots.NIGHT do
		hang(night, pane, `night-{key}`, FAR + 40)
	end

	-- The black sun of the fall, with its rays.
	local black = empty("sun")
	local blackFace = card(black, Vector2.one * 2 * SUN_EDGE * SUN_FAR, CFrame.identity, PIXELS)
	local blackSuns: { ImageLabel } = {}
	for i = 1, 2 do
		blackSuns[i] = FilmKit.image(kit.picture(`sun-{i}`), blackFace)
		blackSuns[i].ZIndex = i
	end

	-- The sun and what is around it, as small pictures that fade into each other: see SUN_EVERY.
	local dusk: { { ImageLabel } } = { {}, {} }
	do
		local pane, sky = KingpinShots.PANES.day, panes.day
		local wide, high = (pane.right - pane.left) * FAR / (2 * PIXELS), (pane.high - pane.low) * FAR / PIXELS
		local middle = SUN_AT + Vector2.new(SUN_PIXELS, SUN_PIXELS) / 2
		-- A little nearer than the sky it lies on.
		local spot = Vector3.new(pane.left * FAR + middle.X * wide, pane.high * FAR - middle.Y * high, 4 - FAR)
		local own = CFrame.lookAlong(Vector3.zero, pane.facing) * CFrame.new(spot)
		local face = card(sky, Vector2.new(wide, high) * SUN_SHOWN, own, SUN_PIXELS)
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

	local function place(pane: Pane, isShown: boolean, turned: CFrame, brightness: number)
		FilmKit.show(stage, pane.group, isShown)
		if not isShown then
			return
		end
		local around = CFrame.new(camera.CFrame.Position) * frame.Rotation * turned
		for _, one in pane.cards do
			one.part.CFrame = around * one.own
		end
		for _, face in pane.faces do
			face.Brightness = brightness
		end
	end

	return {
		behind = function(shot, t, sun)
			local brightness = FilmKit.cardBrightness()
			local isFall = shot.name == "fall"
			for key, pane in panes do
				local goes = key == "day" and isFall and t < DAY_GOES
				place(pane, key == shot.pane or goes, if goes then DAY_TURNED else CFrame.identity, brightness)
			end
			local isNight = shot.place ~= "void" and shot.pane ~= "day"
			place(night, isNight, KingpinShots.skyTurned(shot.at + t), brightness)
			if sun then
				black.cards[1].own = CFrame.lookAlong(Vector3.zero, sun) * CFrame.new(0, 0, -SUN_FAR)
				local sinks = (t - SUN_SINKS[1]) / (SUN_SINKS[2] - SUN_SINKS[1])
				blackSuns[2].ImageTransparency = 1 - FilmKit.ease(sinks)
			end
			place(black, sun ~= nil, CFrame.identity, brightness)
			if shot.pane == "day" or (isFall and t < DAY_GOES) then
				-- Each picture comes in over the one before it.
				local at = math.clamp(t / SUN_EVERY, 0, #STEPS - 1.001)
				local step = FilmKit.mix(STEPS[at // 1 + 1], STEPS[at // 1 + 2], at % 1)
				local steps = panes.day.pictures
				for i, pictures in steps do
					local shown = FilmKit.clamp(step - i + 2)
					if isFall then
						shown = if i == #steps then 1 - t / DAY_GOES else 0
					end
					for _, picture in pictures do
						picture.ImageTransparency = 1 - shown
					end
				end
				drawSun(t, not isFall)
			end
		end,
	}
end

return FilmSky
