--!strict
-- The lights over the places show the way across the map. Up close a light would be a see-through wall (2026-12-25), so beside
-- its mast it goes out. Thin pale lines vanished in the sky (2026-12-26): the light over the next place is at least 14 of 1,600
-- pixels wide from every distance.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Beams = luau.load(fs.readFile("src/shared/SiteBeams.luau"), { debugName = "SiteBeams" })()

-- Pixels on a screen 900 high that shows 70 degrees from top to bottom.
local function pixels(distance: number, isNext: boolean): number
	return Beams.width(distance, isNext) / distance * 900 / (2 * math.tan(math.rad(35)))
end
assert(Beams.strength(300, true) == 0, "Beside its mast there is no light in the way")
assert(Beams.strength(2000, true) == 1, "From the next place it shines in full")
for _, isNext in { true, false } do
	local before = 0
	for distance = 500, 16000, 100 do
		local strength = Beams.strength(distance, isNext)
		assert(strength >= before, "It only gets stronger with the distance")
		before = strength
		if strength > 0 and isNext then
			local wide = pixels(distance, isNext)
			assert(wide >= 14 and wide <= 18, `The next light is found from {distance} studs: {wide} pixels`)
		end
	end
end

-- Two critics counted up to six equal lines in one view (2026-12-26), and none said where to go. Only the next place shines in full, the
-- others at under 20 percent and about half as wide or less.
local faint = Beams.strength(5000, false) / Beams.strength(5000, true)
assert(faint > 0 and faint < 0.2, `The other lights are faint: {faint}`)
local thin = Beams.width(5000, false) / Beams.width(5000, true)
assert(thin <= 0.6, `And thinner: {thin}`)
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
