--!strict
-- The lights over the places show the way across the map. Up close a light would be a see-through wall (2026-12-25), so beside
-- its mast it goes out. Thin pale lines vanished in the sky (2026-12-26): from every distance each light is at least 10 of 1,600
-- pixels wide, the next one 16 to 18, its edges are saturated and darker than the sky, and at least 70 of 255 steps away from it.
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
local places = 0
for hex in
	string.gmatch(assert(string.match(fs.readFile("models/map/wrecks.py"), "PLACES = (%b{})")), '"#%x+", "#(%x+)"%)')
do
	places += 1
	local color = {}
	for part = 1, 3 do
		color[part] = tonumber(string.sub(hex, part * 2 - 1, part * 2), 16) :: number / 255
	end
	local edge = { Beams.edge(color[1], color[2], color[3]) }
	local value = math.max(table.unpack(edge))
	local saturation = (value - math.min(table.unpack(edge))) / value
	assert(value >= 0.449 and value <= 0.601, `#{hex}: the edge is darker than the sky: {value}`)
	assert(saturation >= 0.7, `#{hex}: and full of color: {saturation}`)
	-- The difference to the sky, as the mean of red, green and blue.
	local opacity, away = Beams.opacity(false, false), 0
	for part = 1, 3 do
		away += math.abs(edge[part] - SKY[part]) * opacity * 255 / 3
	end
	assert(away >= 70, `#{hex} against the sky: {away} steps`)
end
assert(places == 12, `Every place was checked: {places}`)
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
local function apart(signs: { typeof(sign(0, 0)) }, screen: number): { number }
	local rows = Beams.rows(signs, screen)
	for a, first in signs do
		assert(rows[a] - first.high / 2 >= screen * 0.05, `Sign {a} is on the screen: {rows[a]}`)
		for b = a + 1, #signs do
			local besides, over = math.abs(first.x - signs[b].x), math.abs(rows[a] - rows[b])
			assert(besides >= 160 or over >= 40, `Signs {a} and {b} overlap: {over} pixels`)
		end
	end
	return rows
end
local alone = apart({ sign(200, 300), sign(900, 300) }, 900)
assert(alone[1] == 300 and alone[2] == 300, "Signs that cover nobody stay where they are")
assert(apart({ sign(200, 300), sign(260, 310) }, 900)[1] == 300, "The next place's sign stays")
assert(apart({ sign(200, -80) }, 900)[1] > 0, "A sign over the edge comes back onto the screen")
apart({ sign(200, 300), sign(260, 310), sign(320, 290), sign(180, 305) }, 900)
apart({ sign(200, 20), sign(260, 10), sign(320, -40) }, 900)

-- Pictures from Roblox on 2026-12-26: signs were cut off at the sides ("ONTAINERS"). No text is cut off (Justin's screen rules).
for x = 0, 1600, 5 do
	local column = assert(Beams.column(x, 160, 1600), "A light on the screen has its sign")
	assert(column - 80 >= 6 and column + 80 <= 1594, `All of the sign is on the screen, with a gap: {column}`)
end
assert(Beams.column(700, 160, 1600) == 700, "A sign with room stays on its light")
assert(Beams.column(-10, 160, 1600) == nil, "A light left of the screen has no sign")
assert(Beams.column(1610, 160, 1600) == nil, "A light right of the screen has no sign")
-- All twelve places behind each other, at the top of the screen and in its middle.
for _, y in { 0, 450 } do
	local crowd = {}
	for index = 1, 12 do
		crowd[index] = sign(86, y)
	end
	apart(crowd, 900)
end
