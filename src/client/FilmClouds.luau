--!strict
-- The clouds that the wind carries past the rock of the crate film. Each is painted by following light through a real volume of
-- cloud, at four moments that melt into each other, so it swells while it drifts. The painted sky behind them turns along. Without
-- them the clouds stood still, and Justin had turned down a moon that looked like an image on 2026-12-24.
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateFilm = require(Shared:WaitForChild("CrateFilm"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local FilmPictures = require(script.Parent:WaitForChild("FilmPictures"))

local FilmClouds = {}

local V = Vector3.new
local share, early = CrateFilm.share, CrateFilm.early

-- The size of one moment in its picture, in pixels.
local CELL = 512
-- How long one moment lasts, in seconds, and how fast the wind is, in studs per second.
local SWELLS, WIND = 4.5, 62
-- The film's middle. Every cloud is where the list below puts it at this time.
local MIDDLE = 7
-- How far the burst of the moon throws a cloud, and how fast the burst travels, in studs per second.
local THROWN, BURST = 620, 2600
-- How fast the clouds fall past the part while it shoots up into the sky, in studs per second.
local FALLS = 330

-- Seen from the rock, with the moon toward -Z. `y` is the middle of the picture, and the cloud fills its middle half.
type Cloud = { kind: number, x: number, y: number, z: number, wide: number }
local CLOUDS: { Cloud } = {
	-- In front of the moon and beside it.
	{ kind = 1, x = 300, y = 20, z = -820, wide = 680 },
	{ kind = 3, x = -620, y = 90, z = -900, wide = 860 },
	{ kind = 2, x = 700, y = -40, z = -960, wide = 940 },
	{ kind = 1, x = -250, y = -90, z = -560, wide = 480 },
	{ kind = 2, x = 60, y = -120, z = -420, wide = 420 },
	{ kind = 3, x = 1250, y = 40, z = -700, wide = 900 },
	{ kind = 2, x = -1150, y = 0, z = -620, wide = 900 },
	{ kind = 1, x = 520, y = -130, z = -380, wide = 460 },
	-- Behind the mech while it gets the part.
	{ kind = 1, x = -380, y = 40, z = 720, wide = 560 },
	{ kind = 3, x = 430, y = 60, z = 900, wide = 760 },
	{ kind = 2, x = 60, y = -30, z = 1150, wide = 980 },
	{ kind = 2, x = -950, y = 10, z = 700, wide = 760 },
	{ kind = 1, x = -90, y = 330, z = 900, wide = 460 },
	-- To the side, behind the shot.
	{ kind = 1, x = -760, y = 50, z = 90, wide = 560 },
	{ kind = 3, x = -1080, y = 120, z = -260, wide = 860 },
	{ kind = 2, x = -940, y = -30, z = 420, wide = 820 },
}

export type Clouds = {
	-- Call one of the two once a frame, after the camera. `broken` is how many seconds ago the moon broke, below 0 before that.
	drift: (eye: Vector3, now: number, broken: number) -> (),
	-- They fall past `spot` instead, with `right` and `up` as the camera sees it.
	fall: (eye: Vector3, spot: Vector3, since: number) -> (),
}

-- `at` gives a point of the place, `outer` is 1 or -1 for the side that the camera stands on, and `burst` is the middle of the moon.
function FilmClouds.new(
	parent: Instance,
	at: (x: number, y: number, z: number) -> Vector3,
	outer: number,
	burst: Vector3,
	isLight: boolean
): Clouds
	local folder = Instance.new("Folder")
	folder.Name = "Clouds"
	folder.Parent = parent
	type Shown = { cloud: Cloud, card: FilmKit.Card, next: ImageLabel, order: number }
	local shown: { Shown } = {}
	for order, cloud in CLOUDS do
		if not isLight or order % 2 == 1 then
			local card = FilmKit.card(folder, FilmPictures.clouds[cloud.kind], Color3.new(1, 1, 1), 1)
			card.picture.ImageRectSize = Vector2.new(CELL, CELL)
			local coming = card.picture:Clone()
			coming.ZIndex = card.picture.ZIndex + 1
			coming.Parent = card.picture.Parent
			table.insert(shown, { cloud = cloud, card = card, next = coming, order = order })
		end
	end
	task.spawn(function()
		ContentProvider:PreloadAsync({ folder })
	end)

	local function put(one: Shown, spot: Vector3, eye: Vector3, wide: number, clear: number, now: number)
		-- Moments 1 to 4 and back, and each cloud at another one.
		local age = (now / SWELLS + one.order * 1.37) % 6
		local moment, blend = age // 1, age % 1
		local function cell(which: number): Vector2
			local place = which % 6
			local back = if place > 3 then 6 - place else place
			return Vector2.new(back % 2, back // 2) * CELL
		end
		one.card.picture.ImageRectOffset, one.next.ImageRectOffset = cell(moment), cell(moment + 1)
		one.card.set(FilmKit.facing(spot, eye), wide, wide, clear)
		one.next.ImageTransparency = 1 - blend * (1 - math.min(clear, 1))
	end

	return {
		drift = function(eye: Vector3, now: number, broken: number)
			for _, one in shown do
				local cloud = one.cloud
				local spot = at((cloud.x + WIND * (now - MIDDLE)) * outer, cloud.y, cloud.z)
				local wide, clear = cloud.wide, 0
				local way = spot - burst
				local pushed = early(share(0, 1.6, broken - way.Magnitude / BURST))
				if pushed > 0 then
					-- The burst tears it apart and carries it along.
					spot += way.Unit * THROWN * pushed
					wide *= 1 + 0.5 * pushed
					clear = 0.5 * pushed
				end
				-- Right in front of the camera it would only be a blur.
				local near = (spot - eye).Magnitude
				put(one, spot, eye, wide, math.max(clear, 1 - share(120, 320, near)), now)
			end
		end,
		fall = function(eye: Vector3, spot: Vector3, since: number)
			local ahead = CFrame.lookAt(eye, spot)
			for place, one in shown do
				-- From close behind the part to far away, and left and right in turn.
				local far = 260 + 95 * place
				local side = (if place % 2 == 0 then 1 else -1) * (0.16 + 0.11 * (place % 5)) * far
				local start = (0.62 * place % 1.9 - 0.35) * far * 0.8
				put(
					one,
					spot + ahead.LookVector * far + ahead.RightVector * side + V(0, start - FALLS * since, 0),
					eye,
					0.34 * far + 90,
					0,
					since
				)
			end
		end,
	}
end

return FilmClouds
