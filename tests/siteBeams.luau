--!strict
-- The lights over the places show the way across the map. Up close a light would be a see-through wall (2026-12-25), so beside
-- its mast it goes out. Thin pale lines vanished in the sky (2026-12-26): from every distance each light is at least 10 of 1,600
-- pixels wide, the next one 16 to 18, its edges are darker than the sky and at least 70 of 255 steps away from it. A place's sign,
-- its light and its masts share one color that players can learn: critics saw two blue signs side by side (2026-12-26).
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Beams = luau.load(fs.readFile("src/shared/SiteBeams.luau"), { debugName = "SiteBeams" })()

-- Pixels on a screen 1,600 wide and 900 high that shows 70 degrees from top to bottom.
local function pixels(distance: number, isNext: boolean): number
	return Beams.width(distance, isNext) / distance * 900 / (2 * math.tan(math.rad(35)))
end
assert(Beams.strength(300) == 0, "Beside its mast there is no light in the way")
assert(Beams.strength(2000) == 1, "Farther away it shines in full")
local before = 0
for distance = 500, 16000, 100 do
	local strength = Beams.strength(distance)
	assert(strength >= before, "It only gets stronger with the distance")
	before = strength
	if strength > 0 then
		local next_, other = pixels(distance, true), pixels(distance, false)
		assert(next_ >= 16 and next_ <= 18, `The next light from {distance} studs: {next_} pixels`)
		assert(other >= 10 and other <= next_ - 4, `The others from {distance} studs: {other} pixels`)
	end
end
for _, isNext in { true, false } do
	local opacity = Beams.opacity(false, isNext)
	assert(opacity >= 0.6 and opacity <= 0.8, `The edges cover the sky: {opacity}`)
	assert(Beams.core(isNext) > 0 and Beams.core(isNext) < 0.6, "With an edge on both sides")
end
assert(Beams.opacity(false, true) > Beams.opacity(false, false), "The next one is stronger")

-- Every place's own color, as the builder of the arena has it.
local SKY = { 0.35, 0.80, 0.93 }
type Tone = { name: string, hue: number, full: number, bright: number }
local tones: { Tone } = {}
for name, hex in
	string.gmatch(
		assert(string.match(fs.readFile("models/map/wrecks.py"), "PLACES = (%b{})")),
		'"([%w_]+)": %("%a+", "#%x+", "#(%x+)"%)'
	)
do
	local color = {}
	for part = 1, 3 do
		color[part] = tonumber(string.sub(hex, part * 2 - 1, part * 2), 16) :: number / 255
	end
	local r, g, b = color[1], color[2], color[3]
	local high, range = math.max(r, g, b), math.max(r, g, b) - math.min(r, g, b)
	local hue = if high == r
		then ((g - b) / range) % 6
		elseif high == g then (b - r) / range + 2
		else (r - g) / range + 4
	local tone = { name = name, hue = hue * 60, full = range / high, bright = Beams.luminance(r, g, b) }
	table.insert(tones, tone)
	local edge = { Beams.edge(r, g, b) }
	local value = math.max(table.unpack(edge))
	local saturation = (value - math.min(table.unpack(edge))) / value
	assert(value <= 0.601, `#{hex}: the edge is darker than the sky: {value}`)
	if tone.full >= 0.45 then
		assert(value >= 0.449 and saturation >= 0.7, `#{hex}: and full of color: {value}, {saturation}`)
	end
	-- The difference to the sky, as the mean of red, green and blue.
	local opacity, away = Beams.opacity(false, false), 0
	for part = 1, 3 do
		away += math.abs(edge[part] - SKY[part]) * opacity * 255 / 3
	end
	assert(away >= 70, `#{hex} against the sky: {away} steps`)
	-- The name on the sign can be read (WCAG asks for 4.5 to 1).
	local read = Beams.contrast(tone.bright, Beams.luminance(Beams.letters(r, g, b)))
	assert(read >= 4.5, `The letters on the sign of {name}: {read} to 1`)
end
assert(#tones == 12, `Every place was checked: {#tones}`)
-- No two places look alike: 30 degrees apart on the color wheel, or one is pale and the other full, or one is much brighter.
for a, one in tones do
	for b = a + 1, #tones do
		local other = tones[b]
		local apart = math.abs((one.hue - other.hue + 180) % 360 - 180)
		local bright = Beams.contrast(one.bright, other.bright)
		local isPaler = math.abs(one.full - other.full) >= 0.2
		assert(
			apart >= 30 or bright >= 1.5 or isPaler,
			`{one.name} and {other.name}: {apart} degrees apart, {bright} to 1 in brightness`
		)
	end
end
assert(Beams.signHeight(4000) / 4000 == Beams.signHeight(6000) / 6000, "A sign keeps its place on the screen")
assert(Beams.next({ port = 3000, town = 2000, mine = 7000 }) == "town", "The next place is the closest one")
assert(Beams.next({ port = 3000, town = 200, mine = 7000 }, "town") == "port", "Under a mast it is the one after that")
assert(
	Beams.next({ port = 3000, town = 2900 }, "port") == "port",
	"Between two places the lights don't swap back and forth"
)
assert(
	Beams.next({ port = 3000, town = 2000 }, "port") == "town",
	"Clearly closer to another place, that one takes over"
)
assert(Beams.next({ port = 100 }) == nil, "With nothing else on the map there is no next place")

-- The signs show in front of everything. The farthest spot of the arena is 3,800 studs from a place, and from the hangar the
-- closest place is over 8,000 away, where a sign would shine through the wall.
assert(Beams.isInside(3800), "Everywhere in the arena the signs show")
assert(not Beams.isInside(8000), "From the hangar they don't")

-- No sign covers another one, and none is cut off at the top of the screen (Justin's screen rules: nothing overlaps).
local function sign(x: number, y: number)
	return { x = x, y = y, wide = 160, high = 40 }
end
local function apart(signs: { typeof(sign(0, 0)) }, screen: number, pieces: { any }?): { [number]: number }
	local rows = Beams.rows(signs, screen, pieces or {}, {})
	for a, first in signs do
		if not rows[a] then
			continue -- it stays away
		end
		assert(rows[a] - first.high / 2 >= screen * 0.05, `Sign {a} is on the screen: {rows[a]}`)
		for b = a + 1, #signs do
			if not rows[b] then
				continue
			end
			local besides, over = math.abs(first.x - signs[b].x), math.abs(rows[a] - rows[b])
			-- Each has a rim of 3 pixels, and two signs whose rims touched looked like one (2026-12-26).
			local other = signs[b]
			assert(
				besides >= (first.wide + other.wide) / 2 + 12 or over >= (first.high + other.high) / 2 + 12,
				`Signs {a} and {b} touch: {besides} and {over} pixels`
			)
		end
	end
	return rows
end
local alone = apart({ sign(200, 300), sign(900, 300) }, 900)
assert(alone[1] == 300 and alone[2] == 300, "Signs that cover nobody stay where they are")
assert(apart({ sign(200, 300), sign(260, 310) }, 900)[1] == 300, "The next place's sign stays")
assert(apart({ sign(200, -80) }, 900)[1] > 0, "A sign over the edge comes back onto the screen")
for _, some in
	{
		{ sign(200, 300), sign(260, 310), sign(320, 290), sign(180, 305) },
		{ sign(200, 20), sign(260, 10), sign(320, -40) },
	}
do
	local rows = apart(some, 900)
	for index = 1, #some do
		assert(rows[index], `Sign {index} of a few finds a spot`)
	end
end

-- Pictures from Roblox on 2026-12-26: signs were cut off at the sides ("ONTAINERS"). No text is cut off (Justin's screen rules).
for x = 0, 1600, 5 do
	local column = Beams.column(x, 160, 1600)
	assert(column - 80 >= 6 and column + 80 <= 1594, `All of the sign is on the screen, with a gap: {column}`)
end
assert(Beams.column(700, 160, 1600) == 700, "A sign with room stays on its light")
-- All twelve places behind each other, at the top of the screen and in its middle.
for _, y in { 0, 450 } do
	local crowd = {}
	for index = 1, 12 do
		crowd[index] = sign(86, y)
	end
	local rows = apart(crowd, 900)
	-- The closest ones have a sign, and none goes down to where the mechs are, or a tower of signs would hide them.
	for index = 1, 6 do
		assert(rows[index] and rows[index] <= 450, `Sign {index} of twelve: {rows[index]}`)
	end
end

-- On a phone the fight screen has its scores and weapons where the signs are. A sign never lies behind a piece of it: nothing overlaps
-- (Justin's screen rules), and players tap the weapons there. Sizes on a screen of 844 by 390.
local weapons = { left = 380, right = 844, top = 62, bottom = 124 }
local function small(x: number, y: number, wide: number)
	return { x = x, y = y, wide = wide, high = 29 }
end
assert(not Beams.isClear(small(600, 90, 90), { weapons }, true), "A sign behind the weapons goes away")
assert(not Beams.isClear(small(360, 90, 90), { weapons }, true), "Also when only its end is behind them")
assert(Beams.isClear(small(360, 90, 30), { weapons }, true), "Its icon alone has room there")
assert(Beams.isClear(small(600, 140, 90), { weapons }, true), "A sign below them stays")
assert(Beams.isClear(small(600, 90, 90), {}, true), "Without a fight screen every sign has room")
-- One that goes in and out by a pixel doesn't flicker.
local edge = small(364, 90, 30)
assert(
	Beams.isClear(edge, { weapons }, true) and not Beams.isClear(edge, { weapons }, false),
	"It comes back with a gap"
)
-- Nor one whose spot is taken twice a second for a tenth of a second, while a mech turns for ten seconds.
local changes, isShown, lost = 0, true, nil :: number?
for frame = 1, 600 do
	local isFree, now = frame % 30 >= 6, frame / 60
	lost = if isFree then lost else now
	local isNow = isFree and Beams.isRested(lost, now)
	changes += if isNow ~= isShown then 1 else 0
	isShown = isNow
end
assert(changes <= 2, `It went on and off {changes} times`)
assert(Beams.isRested(nil, 0) and Beams.isRested(0, 2), "With room it shows at once, or again after a moment")
-- On a small phone (705 by 338) Roblox's own buttons take the top left corner up to here, and signs lay behind them for 45% of a turn
-- (Studio, 2026-12-26).
local buttons = Beams.buttons({ left = 164, right = 705, top = 0, bottom = 58 })
for x = 0, 705, 5 do
	local column = Beams.column(x, 90, 705)
	local row = Beams.rows({ small(column, 20, 90) }, 338, { buttons }, { true })[1]
	assert(row and row <= 169, `The sign at {x} has a spot in the upper half`)
	assert(column - 45 >= 164 or row - 14 >= 58, `The sign at {x} lies behind Roblox's buttons at {row}`)
end
-- Signs show in front of mechs, so none is where the pilot aims. A mech 100 studs high is 64 pixels high from 1,000 studs away.
local mark = { left = 781, right = 819, top = 431, bottom = 469 }
assert(not Beams.isClear(small(800, 400, 90), { Beams.aim(mark, 900) }, true), "Not on a mech at the crosshair")
assert(Beams.isClear(small(800, 360, 90), { Beams.aim(mark, 900) }, true), "Above it there is room")
-- On a phone a sign stays a finger's width of 48 pixels away from the crosshair's middle, in every direction (35 in Studio,
-- 2026-12-27).
local phone = Beams.aim({ left = 403, right = 441, top = 176, bottom = 214 }, 390)
for _, reach in { 422 - phone.left, phone.right - 422, 195 - phone.top, phone.bottom - 195 } do
	assert(reach >= 48, `A sign can stand {reach} pixels from the crosshair`)
end
-- The first view on a phone, with the scores, three weapons, FIRE and the kill feed: the sign of the next place moves next to them.
local pieces = {
	{ left = 278, right = 565, top = 10, bottom = 35 },
	{ left = 590, right = 830, top = 62, bottom = 124 },
	{ left = 678, right = 836, top = 5, bottom = 35 },
	{ left = 683, right = 775, top = 139, bottom = 229 },
	Beams.aim({ left = 403, right = 441, top = 176, bottom = 214 }, 390),
}
local view = { small(533, 45, 36), small(422, 101, 106), small(590, 90, 30), small(295, 61, 30), small(749, 45, 30) }
local first = apart(view, 390, pieces)
assert(first[1] and first[1] < 170, "The next place always has its sign there")
for index, y in first do
	local spot = { x = view[index].x, y = y, wide = view[index].wide, high = view[index].high }
	assert(Beams.isClear(spot, pieces, true), `Sign {index} lies behind the fight screen at {y}`)
end
assert(first[2] == 101 and first[4] == 61, "Signs with room stay on their lights")
-- No sign lies behind a notice of the fight: whatever the kill list keeps clear of, the signs do too (the warning of the closing
-- arena covered them on a phone in Studio on 2026-12-27). Each name has to be a screen that the game makes.
local source = fs.readFile("src/client/SiteBeams.luau")
local wanted = { "CloseWarning", "TipPrompt", "KillFeed" }
for name in string.gmatch(fs.readFile("src/client/KillFeed.luau"), 'screen = "(%w+)"') do
	table.insert(wanted, name)
end
assert(#wanted > 6, "The kill list names no screens")
for _, name in wanted do
	assert(
		string.find(source, `"{name}"`, 1, true) or string.find(source, `\t{name} = \{`, 1, true),
		`Signs lie behind {name}`
	)
end
local made = ""
for _, file in fs.readDir("src/client") do
	if string.find(file, "%.luau$") then
		made ..= fs.readFile(`src/client/{file}`)
	end
end
local plates = assert(string.match(source, "local PLATES = (%b{})"), "SiteBeams has no list of screens")
for name in string.gmatch(plates, '"(%w+)"') do
	assert(
		string.find(made, `.Name = "{name}"`, 1, true) or string.find(made, `InviteAlert.create("{name}"`, 1, true),
		`No screen is called {name}`
	)
end
print("ok: signs cover neither each other nor the fight screen")
