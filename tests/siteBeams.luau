--!strict
-- The lights over the places show the way across the map. In the pictures from Roblox of 2026-12-25 two critics took them for a
-- fault: up close they were see-through walls, up to 800 of 1,600 pixels wide. Robocraft has one thin beam. So a light is a thin
-- line from everywhere, gone right beside it, and still there from the far side of the arena, 16,000 studs away.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Beams = luau.load(fs.readFile("src/shared/SiteBeams.luau"), { debugName = "SiteBeams" })()

-- Pixels on a screen 900 high that shows 70 degrees from top to bottom.
local function pixels(distance: number): number
	return Beams.width(distance) / distance * 900 / (2 * math.tan(math.rad(35)))
end
assert(Beams.strength(300) == 0, "Beside its mast there is no light in the way")
assert(Beams.strength(2000) == 1, "From the next place it shines in full")
local before = 0
for distance = 500, 16000, 100 do
	local strength = Beams.strength(distance)
	assert(strength >= before, "It only gets stronger with the distance")
	before = strength
	if strength > 0 then
		assert(pixels(distance) <= 9, `It's a thin line from {distance} studs, not {pixels(distance)} pixels`)
		assert(pixels(distance) >= 2, `One still sees it from {distance} studs: {pixels(distance)} pixels`)
	end
end
