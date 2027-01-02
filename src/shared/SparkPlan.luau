--!strict
-- The one burst of hot metal sparks for rewards and for BUY, as numbers. Justin picked the places on 2027-01-02 and
-- asked for the same sparks everywhere, so every screen gets its burst from here, with one color and one timing.
-- `UiSparks` shows it. Sizes are in pixels and times in seconds.
local SparkPlan = {}

-- How big a burst is. The special one is only for the best number of a match and for a new border.
SparkPlan.USUAL, SparkPlan.SPECIAL = 1.1, 1.4
-- The colors from the hottest to the coolest, and the smoke behind them.
SparkPlan.WHITE, SparkPlan.GOLD, SparkPlan.ORANGE, SparkPlan.SMOKE = "#fffaeb", "#ffc14d", "#ff6a1f", "#1b0f08"
-- How much the streaks and the embers light up what is behind them. Their pictures have dark edges: at 0 they looked like
-- brown twigs in Studio on 2027-01-02, and at 1 they turn white on a bright screen instead of gold.
SparkPlan.GLEAM = 0.85

-- A value at each moment of a particle's life, from 0 to 1.
export type Curve = { { number } }
export type Range = { number }
-- Particles of one kind. One layer is one emitter, because a particle can't turn along its path: each direction of
-- the streaks needs a layer of its own.
export type Layer = {
	picture: string,
	-- Where they start, as a share of the target's size from its middle, or anywhere on the target.
	x: number,
	y: number,
	isAnywhere: boolean,
	order: number,
	-- How much they light up what is behind them, from 0 to 1.
	shine: number,
	-- Bright and short, so players who asked for fewer flashes don't get it.
	isFlash: boolean,
	-- How many at once, or how many each second.
	count: number,
	rate: number,
	life: Range,
	speed: Range,
	-- Where they fly, in degrees clockwise from up, and how wide the fan is.
	angle: number,
	fan: number,
	drag: number,
	-- How fast they fall. Less than 0 is up.
	fall: number,
	turn: Range,
	spin: Range,
	-- How wide a particle is, and how much that differs from one to the next, as a share.
	size: Curve,
	differs: number,
	-- Above 0 is thinner and longer.
	squash: Curve,
	colors: { { at: number, hex: string } },
	-- How see-through they are.
	fade: Curve,
}

local HEAT = {
	{ at = 0, hex = SparkPlan.WHITE },
	{ at = 0.25, hex = SparkPlan.GOLD },
	{ at = 1, hex = SparkPlan.ORANGE },
}
local function one(hex: string): { { at: number, hex: string } }
	return { { at = 0, hex = hex }, { at = 1, hex = hex } }
end

-- A curve of pairs, each value times `by`.
local function curve(points: Curve, by: number): Curve
	local made = {}
	for at, point in points do
		made[at] = { point[1], point[2] * by }
	end
	return made
end

local function layer(picture: string, order: number): Layer
	return {
		picture = picture,
		x = 0,
		y = 0,
		isAnywhere = false,
		order = order,
		shine = if picture == "Needle" or picture == "Ember" then SparkPlan.GLEAM else 0,
		isFlash = false,
		count = 0,
		rate = 0,
		life = { 1, 1 },
		speed = { 0, 0 },
		angle = 0,
		fan = 0,
		drag = 0,
		fall = 0,
		turn = { 0, 0 },
		spin = { 0, 0 },
		size = { { 0, 1 }, { 1, 1 } },
		differs = 0,
		squash = { { 0, 0 }, { 1, 0 } },
		colors = HEAT,
		fade = { { 0, 0 }, { 1, 1 } },
	}
end

-- Whether the target is much longer than it is high, such as a button. It hides most of a burst behind it.
local function isLong(width: number, height: number): boolean
	return math.max(width, height) > 2 * math.min(width, height)
end

-- What a burst is measured in: a share of the target's short side, but never so small that a phone can't show it.
function SparkPlan.unit(width: number, height: number): number
	local short = math.min(width, height)
	return if isLong(width, height) then math.max(64, 1.05 * short) else math.max(34, 0.72 * short)
end

-- The burst behind something `width` by `height`. The streaks leave from its outline, so a button gets the same halo
-- as a picture.
function SparkPlan.burst(strength: number, width: number, height: number): { Layer }
	local unit = SparkPlan.unit(width, height)
	local big = unit * strength
	local more = math.max(width - height, 0)
	local long = math.max(more, height - width, 0)
	local spots = 1 + math.round(long / unit * 1.6)
	local isWide = spots > 1
	local layers: { Layer } = {}

	-- Dark smoke, so the sparks show on a bright screen too.
	local smoke = layer("Haze", -5)
	smoke.isAnywhere = isWide
	smoke.count = 4 + 2 * spots
	smoke.life, smoke.speed = { 0.6, 1 }, { 0.2 * unit, 0.9 * big }
	smoke.fan, smoke.drag = 360, 4.3
	smoke.turn, smoke.spin = { 0, 360 }, { -20, 20 }
	smoke.size = curve({ { 0, 0.8 }, { 1, 1.7 } }, big)
	smoke.colors = one(SparkPlan.SMOKE)
	smoke.fade = { { 0, 1 }, { 0.12, if isWide then 0.25 else 0.6 }, { 1, 1 } }
	table.insert(layers, smoke)

	-- The glow, and the white heat in its middle. A long target gets a row of them.
	for spot = 1, spots do
		local across = if isWide then (spot - 1) / (spots - 1) - 0.5 else 0
		local x = across * more / width
		local y = if more > 0 then 0 else across * long / height
		local glow = layer("Glow", -3)
		glow.x, glow.y, glow.count, glow.life = x, y, 1, { 0.48, 0.48 }
		glow.size = curve({ { 0, 2 }, { 0.15, 3.9 }, { 1, 3.4 } }, big)
		glow.colors = one(SparkPlan.ORANGE)
		local thin = spots ^ 0.2
		glow.fade = { { 0, 1 - 0.9 / thin }, { 0.3, 1 - 0.6 / thin }, { 1, 1 } }
		table.insert(layers, glow)
		local core = layer("Glow", -1)
		core.x, core.y, core.count, core.life = x, y, 1, { 0.24, 0.24 }
		core.shine, core.isFlash = 1, true
		core.size = curve({ { 0, if isWide then 2 else 1.5 }, { 0.4, if isWide then 3.1 else 2.5 }, { 1, 2 } }, big)
		core.colors = { { at = 0, hex = SparkPlan.WHITE }, { at = 1, hex = SparkPlan.GOLD } }
		core.fade = { { 0, 0 }, { 0.5, 0.15 }, { 1, 1 } }
		table.insert(layers, core)
	end

	local flare = layer("Flare", 3)
	flare.count, flare.life, flare.shine, flare.isFlash = 1, { 0.24, 0.24 }, 1, true
	flare.size = {
		{ 0, 3 * big + 1.2 * more },
		{ 0.3, 5 * big + 1.9 * more },
		{ 1, 3 * big + 1.2 * more },
	}
	flare.squash = if more > 0 then { { 0, -0.35 }, { 1, -0.35 } } else flare.squash
	flare.colors = one(SparkPlan.WHITE)
	flare.fade = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } }
	table.insert(layers, flare)

	local streaks = if isWide then 34 else 20
	for at = 0, streaks - 1 do
		local turn = at / streaks * 2 * math.pi
		local x, y = math.sin(turn), -math.cos(turn)
		local out = if isWide then 0.47 / math.max(math.abs(x), math.abs(y)) else 0.42
		x, y = x * out, y * out
		local angle = math.deg(math.atan2(x * width / (1 + more / unit * 0.35), -y * height))
		local streak = layer("Needle", 2)
		streak.x, streak.y = x, y
		streak.count = 2 + at % 2
		streak.life, streak.speed = { 0.28, 0.62 }, { 3.2 * unit, 9 * big }
		streak.angle, streak.fan, streak.drag = angle, 18, 7.2
		-- The picture's bright end points down.
		streak.turn = { angle + 177, angle + 183 }
		streak.size = curve(
			if isWide then { { 0, 1.7 }, { 0.3, 2.4 }, { 1, 1 } } else { { 0, 1.2 }, { 0.3, 1.6 }, { 1, 0.6 } },
			0.85 * unit
		)
		streak.differs = 0.47
		streak.squash = { { 0, -0.4 }, { 1, 0.5 } }
		streak.fade = { { 0, 0 }, { 0.6, 0.05 }, { 1, 1 } }
		table.insert(layers, streak)
	end

	-- Embers stay the longest and drift up as they go out.
	local embers = layer("Ember", 2)
	embers.isAnywhere, embers.count = true, math.round(22 * strength)
	embers.life, embers.speed = { 0.7, 1.5 }, { 1.2 * unit, 5 * big }
	embers.fan, embers.drag, embers.fall = 360, 4.6, -0.5 * unit
	embers.size, embers.differs = curve({ { 0, 0.21 }, { 0.5, 0.16 }, { 1, 0 } }, 0.825 * unit), 0.7
	embers.fade = { { 0, 0 }, { 0.7, 0.1 }, { 1, 1 } }
	table.insert(layers, embers)
	return layers
end

-- The heat on the face of a pressed button, under its words, because the button hides the middle of the burst.
function SparkPlan.face(strength: number, height: number): { Layer }
	local big = height * strength
	local layers: { Layer } = {}
	for spot = -1, 1 do
		local glow = layer("Glow", 1)
		glow.x, glow.count, glow.life, glow.isFlash = spot * 0.3, 1, { 0.34, 0.34 }, true
		glow.size = curve({ { 0, 1.6 }, { 0.3, 2.6 }, { 1, 2.2 } }, big)
		glow.colors = {
			{ at = 0, hex = SparkPlan.WHITE },
			{ at = 0.5, hex = SparkPlan.GOLD },
			{ at = 1, hex = SparkPlan.ORANGE },
		}
		glow.fade = { { 0, 0.05 }, { 0.35, 0.3 }, { 1, 1 } }
		table.insert(layers, glow)
	end
	local embers = layer("Ember", 2)
	embers.isAnywhere, embers.count = true, math.round(16 * strength)
	embers.life, embers.speed = { 0.3, 0.7 }, { 0.6 * height, 3 * big }
	embers.fan, embers.drag = 360, 4.3
	embers.size, embers.differs = curve({ { 0, 0.2 }, { 0.5, 0.15 }, { 1, 0 } }, 0.9 * height), 0.55
	embers.colors = { { at = 0, hex = SparkPlan.WHITE }, { at = 1, hex = SparkPlan.GOLD } }
	embers.fade = { { 0, 0 }, { 0.7, 0.1 }, { 1, 1 } }
	table.insert(layers, embers)
	return layers
end

-- The welding spark at the tip of a bar that fills.
function SparkPlan.weld(unit: number): { Layer }
	local glow = layer("Glow", -1)
	glow.rate, glow.life = 30, { 0.09, 0.09 }
	glow.size = { { 0, 2.6 * unit }, { 1, 2.6 * unit } }
	glow.colors, glow.fade = one(SparkPlan.ORANGE), { { 0, 0.5 }, { 1, 0.7 } }
	local tip = layer("Flare", 3)
	tip.rate, tip.life, tip.turn = 40, { 0.06, 0.06 }, { -8, 8 }
	tip.shine, tip.isFlash = 1, true
	tip.size, tip.differs = curve({ { 0, 2 }, { 1, 1.6 } }, 0.95 * unit), 0.26
	tip.colors, tip.fade = one(SparkPlan.WHITE), { { 0, 0 }, { 1, 0 } }
	local layers = { glow, tip }
	-- They fly back over what is filled already.
	for _, angle in { -100, -78, -56, -34, -12 } do
		local streak = layer("Needle", 2)
		streak.rate, streak.life, streak.speed = 16, { 0.16, 0.34 }, { 2.5 * unit, 6 * unit }
		streak.angle, streak.fan, streak.drag = angle, 20, 5.8
		streak.turn = { angle + 180, angle + 180 }
		streak.size, streak.differs = curve({ { 0, 1 }, { 1, 0.4 } }, 0.75 * unit), 0.47
		streak.squash = { { 0, -0.2 }, { 1, 0.6 } }
		streak.fade = { { 0, 0 }, { 0.6, 0.1 }, { 1, 1 } }
		table.insert(layers, streak)
	end
	local embers = layer("Ember", 2)
	embers.rate, embers.life, embers.speed = 34, { 0.4, 0.9 }, { unit, 3 * unit }
	embers.angle, embers.fan, embers.drag, embers.fall = -50, 120, 2.2, 7 * unit
	embers.size, embers.differs = curve({ { 0, 0.2 }, { 1, 0.06 } }, 0.85 * unit), 0.41
	embers.fade = { { 0, 0 }, { 0.7, 0.1 }, { 1, 1 } }
	table.insert(layers, embers)
	return layers
end

-- How long the emitters of a burst are on. Roblox's own way to let particles go at once, `Emit`, shows nothing on a
-- screen: tried in Studio on 2027-01-02.
SparkPlan.PULSE = 0.1

-- The rate that lets `count` particles go in that time. The half more is for frames that don't end right on time.
function SparkPlan.pulseRate(count: number): number
	return (count + 0.5) / SparkPlan.PULSE
end

-- How long it takes until the last particle is gone, after the emitters stopped.
function SparkPlan.tail(layers: { Layer }): number
	local longest = 0
	for _, made in layers do
		longest = math.max(longest, made.life[2])
	end
	return longest
end

return SparkPlan
