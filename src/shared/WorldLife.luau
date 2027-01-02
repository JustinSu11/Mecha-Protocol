--!strict
-- What moves in the world by itself: gusts of wind over the ground, flashes of cameras in the crowd and the welding in the
-- hangar. Justin sent a video on 2027-01-02 whose last point is "a frozen scene feels dead". The numbers are Claude's choice.
-- One wind drives all of it, as in Ghost of Tsushima: https://blog.playstation.com/?p=345372
local WorldLife = {}

-- A gust is about this wide, in studs, and this much of the ground is calm between two of them. The noise goes from -0.5 to 0.5.
local GUST, CALM, FULL = 900, 0.02, 0.3
-- Dust runs over the ground this fast on a calm day, in studs a second. The sky's wind comes on top. A mech is 100 studs high, so a
-- cloud at the speed of a real breeze would seem to stand still.
local SLOWEST, FASTER = 30, 1.6

-- Where the crowd sits, in the frame of one straight piece of the stadium (DECKS in models/map/stadium.py), in studs.
local SCALE, DECKS, BESIDE = 2.5, 7, 190
-- The arm's welding head, as shares of its size from its middle (robot_arm in models/map/bay.py).
WorldLife.WELD = Vector3.new(0, 0.169, -0.484)

-- Which way the wind blows, flat, and how fast it takes dust along. Without any wind it blows to +X.
function WorldLife.drift(wind: Vector3): Vector3
	local flat = Vector3.new(wind.X, 0, wind.Z)
	local way = if flat.Magnitude > 0.1 then flat.Unit else Vector3.new(1, 0, 0)
	return way * (SLOWEST + FASTER * flat.Magnitude)
end

-- How hard it blows at a place, from 0 to 1. A gust travels with the wind, so the same one comes to each place later.
function WorldLife.gust(at: Vector3, drift: Vector3, time: number): number
	local from = (at - drift * time) / GUST
	return math.clamp((math.noise(from.X, from.Z, 7.3) - CALM) / (FULL - CALM), 0, 1)
end

-- A seat in the stands, seen from the foot of a piece of the stadium: along the wall, up, and away from the arena. The three shares
-- go from 0 to 1.
function WorldLife.seat(along: number, deck: number, row: number): Vector3
	local index = math.min(math.floor(deck * DECKS), DECKS - 1)
	-- There is a floor of glass boxes above the second and the fourth deck.
	local boxes = (if index > 1 then 1 else 0) + (if index > 3 then 1 else 0)
	local out = 11 + 12 * index + 18 * row
	local up = 137 + 30 * index + 8.5 * boxes + 3 + 20 * row + 3
	return Vector3.new((along * 2 - 1) * BESIDE * SCALE, up * SCALE, out * SCALE)
end

-- Whether loose sand lies here, `above` studs over the camera. It slides off a cliff, and a puff on a ledge high up looks like steam.
function WorldLife.isOpen(normal: Vector3, above: number): boolean
	return normal.Y > 0.88 and above < 60
end

return WorldLife
