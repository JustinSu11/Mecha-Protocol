--!strict
-- The lights over the places show the way across the map. In the pictures from Roblox of 2026-12-25 two critics took them for a
-- fault: up close they were see-through walls, up to 800 of 1,600 pixels wide. Robocraft has one thin beam. So a light is a thin
-- line from everywhere, gone right beside it, and still there from the far side of the arena, 16,000 studs away.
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
		if strength > 0 then
			local wide = pixels(distance, isNext)
			assert(wide <= 9, `It's a thin line from {distance} studs, not {wide} pixels`)
			assert(wide >= 2, `One still sees it from {distance} studs: {wide} pixels`)
		end
	end
end

-- Two critics counted up to six equal lines in one view (2026-12-26), and none said where to go. Only the next place shines in full, the
-- others at 30 to 40 percent and about half as wide.
local faint = Beams.strength(5000, false) / Beams.strength(5000, true)
assert(faint >= 0.3 and faint <= 0.4, `The other lights are faint: {faint}`)
local thin = Beams.width(5000, false) / Beams.width(5000, true)
assert(thin >= 0.45 and thin <= 0.6, `And about half as wide: {thin}`)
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
