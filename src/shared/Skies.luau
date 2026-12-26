--!strict
-- The skies of the arena, one a match. All of them are bright daylight: Justin said on 2026-12-24 that a dark sky
-- doesn't feel good to play on, and that the game should be lit like a casino floor. The values are Claude's choice,
-- tuned in Studio at the highest graphics quality until the pictures were as bright as Robocraft's. The first pictures of the new
-- arena looked flat and pale, so on 2026-12-25 the shade got darker and the sun stronger: the ground is as bright as before, and
-- rocks and armor have a dark side again. On 2026-12-26 two critics of three maps still measured 45 to 119 in the darkest spots, where
-- the best looking games have 5 to 23. So there is less light in the shade, a stronger sun and less haze. The next critics measured
-- 36 to 69 and called it flat, and the far rocks darker than the near ones. Now the shade has as little light as docs/DESIGN.md
-- allows and is a little bluer than the sun, and far rocks go toward the sky.
local Skies = {}

export type Sky = {
	-- The time of day in hours, which places the sun.
	clock: number,
	sun: number,
	-- What lights the shade: under a roof, and in the open.
	ambient: Color3,
	outdoors: Color3,
	wind: Vector3,
	clouds: { cover: number, density: number, color: Color3 },
	air: { density: number, haze: number, glare: number, color: Color3, decay: Color3 },
	grade: { contrast: number, saturation: number, tint: Color3 },
}

-- The same for every sky, because the hangar's light builds on them. In stops: 1 doubles the light.
Skies.EXPOSURE = 0.5
-- How much the light of the sky itself fills the shade and shows on metal, from 0 to 1. More of it on metal, or bluer air,
-- makes black paint look navy.
Skies.DIFFUSE = 0.6
Skies.SPECULAR = 0.4

-- The sun of all skies stands on the same side and about as high, so the shadows that are painted into the arena's ground fit
-- every one of them (models/map/arena_export.py). Their clocks count at this latitude.
Skies.LATITUDE = 0

-- How thick the haze is. Measured in Studio on 2026-12-24: a black and white board keeps about 3/4 of its contrast across
-- the 6,400 studs of the hangar's yard at 0.12. At 0.16 it kept 3/5, and at 0.22 under 1/5. At 0.08 the far rocks of the new
-- arena looked as sharp and red as the near ones, so nobody could tell how far away they are.
-- Critics measured the views from the air on 2026-12-26 and called them washed out. From the numbers above, haze takes about 13% of the
-- contrast at 3,000 studs and 30% at the stands, 8,000 studs away, at 0.12, and about 9% and 22% at 0.1. In the pictures of both, rocks
-- at 8,000 studs still have lighter shade than those at 3,400 with 0.1, 77 to 68 of 255, so one still sees how far away they are.
-- The next two critics still called the views from the air flat. A trial in Studio had 3/4 of the density, half of `haze` below and 0.8 of
-- the light in the shade. That light made pictures toward the sun too dark, so it stays. The haze gave the views from the air a darker
-- shade at the same brightness, but far rocks were hardly paler than near ones any more. So each sky has about 2/3 of that step.
Skies.HAZE = 0.085

Skies.list = {
	Clear = {
		clock = 9.8,
		sun = 5.6,
		ambient = Color3.fromRGB(126, 128, 134),
		outdoors = Color3.fromRGB(143, 145, 152),
		wind = Vector3.new(4, 0, 1),
		clouds = { cover = 0.3, density = 0.3, color = Color3.fromRGB(255, 255, 255) },
		air = {
			density = Skies.HAZE,
			haze = 1,
			glare = 0,
			color = Color3.fromRGB(206, 219, 234),
			decay = Color3.fromRGB(196, 190, 186),
		},
		grade = { contrast = 0.05, saturation = 0.1, tint = Color3.fromRGB(255, 250, 248) },
	},
	Cloudy = {
		clock = 9.9,
		sun = 5,
		ambient = Color3.fromRGB(136, 134, 135),
		outdoors = Color3.fromRGB(154, 152, 153),
		wind = Vector3.new(21, 0, 5),
		clouds = { cover = 0.62, density = 0.45, color = Color3.fromRGB(246, 246, 250) },
		air = {
			density = Skies.HAZE,
			haze = 1,
			glare = 0,
			color = Color3.fromRGB(216, 220, 226),
			decay = Color3.fromRGB(196, 188, 180),
		},
		grade = { contrast = 0.03, saturation = 0.1, tint = Color3.fromRGB(255, 251, 250) },
	},
	GoldenMorning = {
		clock = 8.9,
		sun = 4.8,
		ambient = Color3.fromRGB(132, 127, 130),
		outdoors = Color3.fromRGB(150, 144, 146),
		wind = Vector3.new(8, 0, 3),
		clouds = { cover = 0.5, density = 0.4, color = Color3.fromRGB(255, 232, 200) },
		air = {
			density = Skies.HAZE,
			haze = 0.75,
			glare = 0.25,
			color = Color3.fromRGB(255, 212, 160),
			decay = Color3.fromRGB(244, 180, 118),
		},
		grade = { contrast = 0.06, saturation = 0.1, tint = Color3.fromRGB(255, 244, 230) },
	},
} :: { [string]: Sky }

-- Their names in a fixed order.
function Skies.names(): { string }
	local names = {}
	for name in Skies.list do
		table.insert(names, name)
	end
	table.sort(names)
	return names
end

return Skies
