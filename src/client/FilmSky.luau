--!strict
-- What a crate film hangs in the sky: the night that comes in as walls far behind everything, and the sun with the
-- black disc and its rays. Also the eclipse's clock.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmSky = {}

export type Sky = {
	night: Folder,
	suns: Folder,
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
-- How far away the night's walls stand, in studs.
local NIGHT_FAR = 4096
local NIGHT_SIDES: { [string]: CFrame } = {
	Ft = CFrame.Angles(0, 0, 0),
	Bk = CFrame.Angles(0, math.pi, 0),
	Rt = CFrame.Angles(0, -math.pi / 2, 0),
	Lf = CFrame.Angles(0, math.pi / 2, 0),
	Up = CFrame.Angles(math.pi / 2, 0, 0),
}

-- From the time in the day shot: where the black disc stands (in sun radii), how dark it is, and the rays.
function FilmSky.clock(t: number): (number, number, number)
	local x = math.clamp(t / 0.05, 0, #DUSK - 1.001)
	local u = FilmKit.mix(DUSK[x // 1 + 1], DUSK[x // 1 + 2], x % 1)
	return 2.3 * (1 - FilmKit.ease(u / 0.80)), FilmKit.clamp((u - 0.12) / 0.74) ^ 1.5, FilmKit.smoothstep(0.72, 0.90, u)
end

function FilmSky.new(stage: FilmKit.Stage, camera: Camera): Sky
	local kit = stage.kit
	local frame = kit.frame

	local night = FilmKit.group(stage, "Night")
	local walls: { { part: Part, own: CFrame, picture: ImageLabel } } = {}
	-- The day's camera looks between the gate and the sky over it, so only the walls over there are needed.
	local seen = frame:VectorToWorldSpace(Vector3.new(0.15, 0.55, 0.8).Unit)
	for side, turn in NIGHT_SIDES do
		for i = 0, 3 do
			for j = 0, 3 do
				local across, up = (i - 1.5) * NIGHT_FAR / 2, (1.5 - j) * NIGHT_FAR / 2
				local own = frame.Rotation * turn * CFrame.new(across, up, -NIGHT_FAR)
				if own.Position.Unit:Dot(seen) > 0.35 then
					local part = FilmKit.part()
					part.CastShadow = false
					part.Transparency = 1
					part.Size = Vector3.new(NIGHT_FAR / 2, NIGHT_FAR / 2, 0.2)
					part.Parent = night
					local face = FilmKit.face(part, Enum.NormalId.Back, 512, 512)
					face.MaxDistance = 1e6
					face.ZOffset = -1
					local picture = FilmKit.image(kit.picture(`torn-{side}`), face)
					picture.ImageRectOffset = Vector2.new(i, j) * 512
					picture.ImageRectSize = Vector2.new(512, 512)
					table.insert(walls, { part = part, own = own, picture = picture })
				end
			end
		end
	end

	local suns = FilmKit.group(stage, "Suns")
	type Card = { part: Part, picture: ImageLabel }
	local function card(image: string, brightness: number): Card
		local part = FilmKit.part()
		part.CastShadow = false
		part.Transparency = 1
		part.Parent = suns
		local face = FilmKit.face(part, Enum.NormalId.Back, 1024, 1024)
		face.Brightness = brightness
		face.MaxDistance = 1e6
		return { part = part, picture = FilmKit.image(kit.picture(image), face) }
	end
	local sun, disc = card("sun", 3), card("disc", 1)
	local raysA, raysB = card("corona-1", 1), card("corona-2", 1)

	-- Hangs a card `far` away toward `way`. `radius` is how big it looks, `side` moves it and `turn` rolls it.
	local function hang(one: Card, way: Vector3, far: number, radius: number, clear: number, side: number, turn: number)
		local eye = camera.CFrame.Position
		one.part.Size = Vector3.new(radius * far * 2, radius * far * 2, 0.2)
		one.part.CFrame = CFrame.lookAt(eye + way * far, eye)
			* CFrame.Angles(0, math.pi, 0)
			* CFrame.new(side, 0, 0)
			* CFrame.Angles(0, 0, turn)
		one.picture.ImageTransparency = clear
	end

	return {
		night = night,
		suns = suns,
		eclipse = function(covered, dark, rays)
			local eye = camera.CFrame.Position
			for _, wall in walls do
				wall.part.CFrame = CFrame.new(eye) * wall.own
				wall.picture.ImageTransparency = 1 - FilmKit.smoothstep(0.35, 1, dark)
			end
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
