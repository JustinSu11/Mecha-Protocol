--!strict
-- What a crate film hangs in the sky: the film's own skies as walls far behind everything, and the sun with the black disc
-- and its rays. Also the eclipse's clock.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmSky = {}

export type Sky = {
	suns: Folder,
	-- Shows the sky of a shot around the camera. `t` is the time in the shot.
	behind: (shot: KingpinShots.Shot, t: number) -> (),
	-- The day shot. `covered` is where the disc stands, in sun radii.
	eclipse: (covered: number, dark: number, rays: number) -> (),
	-- The shots high above the yard.
	high: (shot: KingpinShots.Shot, place: CFrame, seconds: number) -> (),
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
local FAR, ACROSS, DOWN = 4096, 6, 2
-- The left half of a sky is one picture and the right half another, each this many pixels wide and high.
local PIXELS = 1024

-- From the time in the day shot: where the black disc stands (in sun radii), how dark it is, and the rays.
function FilmSky.clock(t: number): (number, number, number)
	local x = math.clamp(t / 0.05, 0, #DUSK - 1.001)
	local u = FilmKit.mix(DUSK[x // 1 + 1], DUSK[x // 1 + 2], x % 1)
	return 2.3 * (1 - FilmKit.ease(u / 0.80)), FilmKit.clamp((u - 0.12) / 0.74) ^ 1.5, FilmKit.smoothstep(0.72, 0.90, u)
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
		local steps = if pane.steps then #pane.steps else 1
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

	local suns = FilmKit.group(stage, "Suns")
	type Card = { part: Part, face: SurfaceGui, picture: ImageLabel }
	local function card(image: string): Card
		local part = FilmKit.part()
		part.CastShadow = false
		part.Transparency = 1
		part.Parent = suns
		local face = FilmKit.face(part, Enum.NormalId.Back, 1024, 1024)
		face.MaxDistance = 1e6
		return { part = part, face = face, picture = FilmKit.image(kit.picture(image), face) }
	end
	local sun, disc = card("sun"), card("disc")
	local raysA, raysB = card("corona-1"), card("corona-2")

	-- Hangs a card `far` away toward `way`. `radius` is how big it looks, `side` moves it and `turn` rolls it.
	local function hang(one: Card, way: Vector3, far: number, radius: number, clear: number, side: number, turn: number)
		local eye = camera.CFrame.Position
		one.part.Size = Vector3.new(radius * far * 2, radius * far * 2, 0.2)
		one.part.CFrame = CFrame.lookAt(eye + way * far, eye)
			* CFrame.Angles(0, math.pi, 0)
			* CFrame.new(side, 0, 0)
			* CFrame.Angles(0, 0, turn)
		one.picture.ImageTransparency = clear
		one.face.Brightness = FilmKit.cardBrightness()
	end

	return {
		suns = suns,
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
			-- Each picture comes in over the one before it.
			local steps = KingpinShots.PANES[shot.pane].steps
			if steps then
				for i = 2, #steps do
					local clear = 1 - FilmKit.clamp((t - steps[i - 1]) / (steps[i] - steps[i - 1]))
					for _, picture in pane.pictures[i] do
						picture.ImageTransparency = clear
					end
				end
			end
		end,
		eclipse = function(covered, dark, rays)
			local way, radius = frame:VectorToWorldSpace(Vector3.new(0.10, 0.60, 0.79).Unit), 0.038
			hang(sun, way, 2030, 9 * radius, FilmKit.smoothstep(0.55, 0.9, dark), 0, 0)
			hang(disc, way, 2010, 1.035 * radius, 0, covered * radius * 2010, 0)
			hang(raysA, way, 2000, 9 * radius, 1 - rays, 0, 0)
			hang(raysB, way, 1999, 9 * radius, 1, 0, 0)
		end,
		high = function(shot, place, seconds)
			local isFall = shot.name == "fall"
			local toward = if isFall then Vector3.new(0.16, 0.30, 0.94).Unit else Vector3.new(0.1, 0.9, 0.32).Unit
			local way = place:VectorToWorldSpace(toward)
			local radius = if isFall then 0.040 else 0.055
			hang(sun, way, 3000, 0.0001, 1, 0, 0)
			hang(disc, way, 3000, 0.0001, 1, 0, 0)
			hang(raysA, way, 3001, 9 * radius, 0, 0, -0.012 * seconds)
			hang(raysB, way, 3002, 9 * radius, 0.5 - 0.5 * math.sin(seconds * 2.1), 0, 0.012 * seconds)
		end,
	}
end

return FilmSky
