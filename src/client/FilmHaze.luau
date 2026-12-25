--!strict
-- The air of the yard at night in the film's last picture: the farther away the gates are, the more of them it covers, dark
-- blue at the top and warm like embers at the ground. It lets the letters and the gun stand out. Roblox's own fog would
-- cover the film's skies too, so this is a ring of see-through cards just in front of the gates.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmHaze = {}

export type Haze = {
	-- `place` is where the letters stand.
	draw: (shot: KingpinShots.Shot, camera: Camera, place: CFrame) -> (),
}

-- The middle of the yard seen from the letters, how far from it the cards and the gates stand, how high a card is, in studs,
-- how many cards there are, and how far each is turned from the next one. No card reaches the gates' foremost pillars.
local MIDDLE, AWAY, GATES, HIGH = -1142, 3028, 3202, 560
local COUNT, TURN = 5, math.rad(22.5)
-- How thick the film's air is.
local THICK = 0.0004
-- Its light at these heights in studs, measured on the approved film against the same picture in Studio on 2026-12-25. Over
-- the gates it ends, because the film's sky has none.
local LIGHT: { { number } } = {
	{ 0, 0.115, 0.045, 0.008 },
	{ 60, 0.095, 0.036, 0.014 },
	{ 100, 0.083, 0.025, 0.018 },
	{ 140, 0.066, 0.017, 0.025 },
	{ 180, 0.055, 0.016, 0.04 },
	{ 220, 0.045, 0.016, 0.058 },
	{ 260, 0.034, 0.016, 0.07 },
	{ 340, 0.024, 0.017, 0.075 },
	{ HIGH, 0.017, 0.02, 0.078 },
}
local ENDS = { 440, 490 }
-- The brightest light that fits on a card, so that its dark colors stay smooth.
local BRIGHTEST = 0.12

-- How much of the gates the air covers for an eye this many studs away from them: 0 is none, 1 is all.
function FilmHaze.share(distance: number): number
	return 1 - math.exp(-((distance * THICK) ^ 2))
end

local function byte(light: number): number
	local share = math.clamp(light / BRIGHTEST, 0, 1)
	return if share <= 0.0031308 then share * 12.92 else 1.055 * share ^ (1 / 2.4) - 0.055
end

function FilmHaze.new(stage: FilmKit.Stage): Haze
	local group = FilmKit.group(stage, "Haze")
	local colors: { ColorSequenceKeypoint } = {}
	for i = #LIGHT, 1, -1 do
		local one = LIGHT[i]
		local color = Color3.new(byte(one[2]), byte(one[3]), byte(one[4]))
		table.insert(colors, ColorSequenceKeypoint.new(1 - one[1] / HIGH, color))
	end
	local wide = 2 * AWAY * math.tan(TURN / 2)
	local cards: { { part: Part, own: CFrame, face: SurfaceGui, air: Frame } } = {}
	for i = 1, COUNT do
		local part = FilmKit.part()
		part.CastShadow = false
		part.Transparency = 1
		part.Size = Vector3.new(wide, HIGH, 0.2)
		part.Parent = group
		-- Toward the middle of the yard.
		local face = FilmKit.face(part, Enum.NormalId.Front, 64, 256)
		face.MaxDistance = 1e6
		local air = Instance.new("Frame")
		air.Size = UDim2.fromScale(1, 1)
		air.BorderSizePixel = 0
		air.BackgroundColor3 = Color3.new(1, 1, 1)
		air.Parent = face
		local fade = Instance.new("UIGradient")
		fade.Rotation = 90
		fade.Color = ColorSequence.new(colors)
		fade.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(1 - ENDS[2] / HIGH, 1),
			NumberSequenceKeypoint.new(1 - ENDS[1] / HIGH, 0),
			NumberSequenceKeypoint.new(1, 0),
		})
		fade.Parent = air
		local turned = CFrame.Angles(0, (i - (COUNT + 1) / 2) * TURN, 0)
		cards[i] = {
			part = part,
			own = CFrame.new(0, 0, MIDDLE) * turned * CFrame.new(0, HIGH / 2, AWAY),
			face = face,
			air = air,
		}
	end

	return {
		draw = function(shot, camera, place)
			-- A card that just came into the world is black for a moment, so it is there while the gun hides the yard.
			FilmKit.show(stage, group, shot.place == "out" or shot.place == "void")
			if shot.place ~= "out" then
				return
			end
			local gate = (place * CFrame.new(0, 0, MIDDLE + GATES)).Position
			local share = FilmHaze.share((camera.CFrame.Position - gate).Magnitude)
			local brightness = FilmKit.cardBrightness(BRIGHTEST)
			for _, one in cards do
				one.part.CFrame = place * one.own
				one.face.Brightness = brightness
				one.air.BackgroundTransparency = 1 - share
			end
		end,
	}
end

return FilmHaze
