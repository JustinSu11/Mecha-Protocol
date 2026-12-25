--!strict
-- What a crate film hangs in the sky: the film's own skies as walls far behind everything. Sun, black disc and rays are in
-- the pictures. Also the eclipse's clock.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmSky = {}

export type Sky = {
	-- Shows the sky of a shot around the camera. `t` is the time in the shot.
	behind: (shot: KingpinShots.Shot, t: number) -> (),
}

-- The eclipse's clock of the film, one value every 0.05 s.
-- stylua: ignore
local DUSK = {
	0.140, 0.147, 0.167, 0.199, 0.241, 0.288, 0.334, 0.375, 0.406, 0.426, 0.440, 0.454, 0.466, 0.478, 0.489, 0.500,
	0.509, 0.518, 0.526, 0.533, 0.540, 0.547, 0.553, 0.560, 0.566, 0.573, 0.579, 0.585, 0.591, 0.598, 0.605, 0.613,
	0.622, 0.633, 0.643, 0.654, 0.665, 0.675, 0.685, 0.696, 0.705, 0.715, 0.725, 0.735, 0.747, 0.759, 0.774, 0.792,
	0.813, 0.838, 0.864, 0.891, 0.918, 0.944, 0.966, 0.983, 1.000,
}
-- How far away the skies stand, in studs, and how many cards make up one: a part can't be larger than 2,048 studs.
local FAR, ACROSS, DOWN = 4096, 6, 3
-- The left half of a sky is one picture and the right half another, each this many pixels wide and high.
local PIXELS = 1024
-- The sun with the black disc moves too much for that: it has a small picture for every 0.09 s of the day shot, cut out of
-- the sky at this pixel. Each picture is this wide and high, and a border of 2 pixels isn't shown. Roblox
-- draws an uploaded picture at 1024 pixels at most, so a sheet holds four.
local SUN_EVERY, SUN_COUNT, SUN_PER_SHEET, SUN_ACROSS = 0.09, 32, 4, 2
local SUN_AT, SUN_PIXELS, SUN_SHOWN = Vector2.new(787, 197), 512, 508
-- Which of the day's pictures shows at each of these moments. 0.3 is the first one with 30% of the second over it.
-- stylua: ignore
local STEPS = {
	0, 0, 0, 0, 0.3, 0.83, 1.13, 1.41, 1.67, 1.86, 2, 2.29, 2.53, 2.75, 2.93, 3.13, 3.37, 3.59, 3.82, 4.04, 4.41, 4.68,
	4.89, 5.1, 5.5, 5.84, 6.18, 6.46, 6.64, 6.85, 6.98, 7,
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
	local panes: { [string]: Pane } = {}
	for key, pane in KingpinShots.PANES do
		local steps = pane.steps or 1
		local out: Pane = { group = FilmKit.group(stage, `Sky-{key}`), cards = {}, faces = {}, pictures = {} }
		for step = 1, steps do
			out.pictures[step] = {}
		end
		local wide, high = (pane.right - pane.left) * FAR / ACROSS, (pane.high - pane.low) * FAR / DOWN
		local half = ACROSS / 2
		for i = 0, ACROSS - 1 do
			for j = 0, DOWN - 1 do
				local part = FilmKit.part()
				part.CastShadow = false
				part.Transparency = 1
				part.Size = Vector3.new(wide, high, 0.2)
				part.Parent = out.group
				local spot = Vector3.new(pane.left * FAR + (i + 0.5) * wide, pane.high * FAR - (j + 0.5) * high, -FAR)
				local own = CFrame.lookAlong(Vector3.zero, pane.facing) * CFrame.new(spot)
				table.insert(out.cards, { part = part, own = own })
				local face = FilmKit.face(part, Enum.NormalId.Back, 512, 512)
				face.MaxDistance = 1e6
				face.ZOffset = -1
				face.ZIndexBehavior = Enum.ZIndexBehavior.Global
				table.insert(out.faces, face)
				for step = 1, steps do
					local name = if pane.steps then `{key}{step}` else key
					local picture = FilmKit.image(kit.picture(`sky-{name}-{i // half + 1}`), face)
					picture.ImageRectOffset = Vector2.new(i % half * PIXELS / half, j * PIXELS / DOWN)
					picture.ImageRectSize = Vector2.new(PIXELS / half, PIXELS / DOWN)
					picture.ZIndex = step
					table.insert(out.pictures[step], picture)
				end
			end
		end
		panes[key] = out
	end

	-- The sun and what is around it, as small pictures that fade into each other: see SUN_EVERY.
	local dusk: { { ImageLabel } } = { {}, {} }
	do
		local pane, sky = KingpinShots.PANES.day, panes.day
		local wide, high = (pane.right - pane.left) * FAR / (2 * PIXELS), (pane.high - pane.low) * FAR / PIXELS
		local part = FilmKit.part()
		part.CastShadow = false
		part.Transparency = 1
		part.Size = Vector3.new(wide * SUN_SHOWN, high * SUN_SHOWN, 0.2)
		part.Parent = sky.group
		local middle = SUN_AT + Vector2.new(SUN_PIXELS, SUN_PIXELS) / 2
		-- A little nearer than the sky it lies on.
		local spot = Vector3.new(pane.left * FAR + middle.X * wide, pane.high * FAR - middle.Y * high, 4 - FAR)
		local own = CFrame.lookAlong(Vector3.zero, pane.facing) * CFrame.new(spot)
		table.insert(sky.cards, { part = part, own = own })
		local face = FilmKit.face(part, Enum.NormalId.Back, SUN_PIXELS, SUN_PIXELS)
		face.MaxDistance = 1e6
		face.ZOffset = -1
		face.ZIndexBehavior = Enum.ZIndexBehavior.Global
		table.insert(sky.faces, face)
		for layer, sheets in dusk do
			for sheet = 1, SUN_COUNT / SUN_PER_SHEET do
				local picture = FilmKit.image(kit.picture(`dusk-{sheet}`), face)
				picture.ImageRectSize = Vector2.new(SUN_SHOWN, SUN_SHOWN)
				picture.ZIndex = layer
				sheets[sheet] = picture
			end
		end
	end
	local function drawSun(t: number)
		local at = math.clamp(t / SUN_EVERY, 0, SUN_COUNT - 1)
		for layer, sheets in dusk do
			local cell = math.min(at // 1 + layer - 1, SUN_COUNT - 1)
			for sheet, picture in sheets do
				local isShown = cell // SUN_PER_SHEET + 1 == sheet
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

	return {
		behind = function(shot, t)
			for key, pane in panes do
				FilmKit.show(stage, pane.group, key == shot.pane)
			end
			if not shot.pane then
				return
			end
			local pane = panes[shot.pane]
			local place = CFrame.new(camera.CFrame.Position) * frame.Rotation
			for _, one in pane.cards do
				one.part.CFrame = place * one.own
			end
			local brightness = FilmKit.cardBrightness()
			for _, face in pane.faces do
				face.Brightness = brightness
			end
			if shot.pane == "day" then
				-- Each picture comes in over the one before it.
				local at = math.clamp(t / SUN_EVERY, 0, #STEPS - 1.001)
				local step = FilmKit.mix(STEPS[at // 1 + 1], STEPS[at // 1 + 2], at % 1)
				for i, pictures in pane.pictures do
					for _, picture in pictures do
						picture.ImageTransparency = 1 - FilmKit.clamp(step - i + 2)
					end
				end
				drawSun(t)
			end
		end,
	}
end

return FilmSky
