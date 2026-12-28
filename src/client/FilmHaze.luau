--!strict
-- The air of the yard at night, as it is in the film: warm dusk inside the bays around the crate, and in the last picture dark
-- blue air before all the gates, which gets warm like embers at the ground. It lets the crate, the letters and the gun
-- stand out. Roblox's own fog would cover the film's skies too, so these are rings of see-through cards at the gates.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmHaze = {}

export type Haze = {
	-- `dark` goes from the bright day (0) to the night (1).
	draw: (shot: KingpinShots.Shot, seconds: number, dark: number, camera: Camera) -> (),
}
-- A card at each of `count` places on a circle around the middle of the yard, `turn` apart. `light` is its light at these heights in studs, from the ground up.
-- It ends between the two heights in `ends`.
type Ring = {
	away: number,
	count: number,
	turn: number,
	wide: number,
	high: number,
	light: { { number } },
	ends: { number }?,
}

-- How far the gates and the crate are from the middle of the yard.
local GATES, CRATE = 3202, 2642
-- Every light here was measured on the approved film against the same picture in Studio on 2026-12-25.
-- Inside the frame of a gate, which is this wide and high. Its air covers this share of the bay behind it.
local BAYS: Ring = {
	away = GATES - 2,
	count = 9,
	turn = math.rad(11.25),
	wide = 372,
	high = 370,
	light = { { 0, 0.115, 0.016, 0.002 }, { 185, 0.074, 0.01, 0.014 }, { 370, 0.06, 0.008, 0.016 } },
}
local BAYS_SHARE = 0.45
-- Before the gates. No card reaches their foremost pillars. Over the gates the air ends, because the film's sky has none.
local AWAY, TURN, HIGH = 3028, math.rad(22.5), 560
local YARD: Ring = {
	away = AWAY,
	count = 5,
	turn = TURN,
	wide = 2 * AWAY * math.tan(TURN / 2),
	high = HIGH,
	light = {
		{ 0, 0.115, 0.045, 0.008 },
		{ 60, 0.095, 0.036, 0.014 },
		{ 100, 0.083, 0.025, 0.018 },
		{ 140, 0.066, 0.017, 0.025 },
		{ 180, 0.055, 0.016, 0.04 },
		{ 220, 0.045, 0.016, 0.058 },
		{ 260, 0.034, 0.016, 0.07 },
		{ 340, 0.024, 0.017, 0.075 },
		{ HIGH, 0.017, 0.02, 0.078 },
	},
	ends = { 440, 490 },
}
-- How thick the film's air is before the gates.
local THICK = 0.0004
-- The brightest light that fits on a card, so that its dark colors stay smooth.
local BRIGHTEST = 0.12

local function channel(light: number): number
	local share = math.clamp(light / BRIGHTEST, 0, 1)
	return if share <= 0.0031308 then share * 12.92 else 1.055 * share ^ (1 / 2.4) - 0.055
end

-- Builds the ring in `group`. Call the result with how much it covers of what is behind it, and with its brightness.
local function build(group: Folder, middle: CFrame, ring: Ring): (share: number, brightness: number) -> ()
	local colors: { ColorSequenceKeypoint } = {}
	for i = #ring.light, 1, -1 do
		local one = ring.light[i]
		local color = Color3.new(channel(one[2]), channel(one[3]), channel(one[4]))
		table.insert(colors, ColorSequenceKeypoint.new(1 - one[1] / ring.high, color))
	end
	local faces: { SurfaceGui }, airs: { Frame } = {}, {}
	for i = 1, ring.count do
		local part = FilmKit.part()
		part.CastShadow = false
		part.Transparency = 1
		part.Size = Vector3.new(ring.wide, ring.high, 0.2)
		local turned = CFrame.Angles(0, (i - (ring.count + 1) / 2) * ring.turn, 0)
		part.CFrame = middle * turned * CFrame.new(0, ring.high / 2, ring.away)
		part.Parent = group
		-- Toward the middle of the yard.
		local face = FilmKit.face(part, Enum.NormalId.Front, 64, 256)
		face.MaxDistance = 1e6
		local air = Instance.new("Frame")
		air.Size = UDim2.fromScale(1, 1)
		air.BorderSizePixel = 0
		air.BackgroundColor3 = Color3.new(1, 1, 1)
		air.BackgroundTransparency = 1
		air.Parent = face
		local fade = Instance.new("UIGradient")
		fade.Rotation = 90
		fade.Color = ColorSequence.new(colors)
		if ring.ends then
			fade.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(1 - ring.ends[2] / ring.high, 1),
				NumberSequenceKeypoint.new(1 - ring.ends[1] / ring.high, 0),
				NumberSequenceKeypoint.new(1, 0),
			})
		end
		fade.Parent = air
		faces[i], airs[i] = face, air
	end
	return function(share, brightness)
		for i, face in faces do
			face.Brightness = brightness
			airs[i].BackgroundTransparency = 1 - share
		end
	end
end

-- `crate` is where the crate stands. The letters of the last picture stand farther from the gates.
function FilmHaze.new(stage: FilmKit.Stage, crate: CFrame): Haze
	local middle = crate * CFrame.new(0, 0, -CRATE)
	local bays, yard = FilmKit.group(stage, "HazeBays"), FilmKit.group(stage, "HazeYard")
	local drawBays, drawYard = build(bays, middle, BAYS), build(yard, middle, YARD)
	local gate = (middle * CFrame.new(0, 0, GATES)).Position

	return {
		draw = function(shot, seconds, dark, camera)
			-- A card that just came into the world is black for a moment. So they come while something hides the yard.
			local isLast = shot.place == "out" or shot.place == "void"
			FilmKit.show(stage, bays, not isLast)
			FilmKit.show(stage, yard, isLast)
			local brightness = FilmKit.cardBrightness(BRIGHTEST)
			if shot.place == "yard" then
				drawBays(BAYS_SHARE * dark, brightness * (1 - KingpinShots.taken(seconds)))
			elseif shot.place == "out" then
				local distance = (camera.CFrame.Position - gate).Magnitude
				drawYard(1 - math.exp(-((distance * THICK) ^ 2)), brightness)
			end
		end,
	}
end

return FilmHaze
