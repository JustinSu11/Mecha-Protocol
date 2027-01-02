-- The world moves by itself (docs/design/arena.md, "The arena moves by itself"): dust in gusts, with calm ground between them, and cameras that
-- flash where the crowd sits.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Vector3 = roblox.Vector3

-- Lune has no noise of its own. Waves are enough to see that a gust moves with the wind.
local own = setmetatable({
	noise = function(x: number, y: number)
		return 0.5 * math.sin(x * 2) * math.cos(y * 2)
	end,
}, { __index = math })
local environment = setmetatable({ Vector3 = Vector3, math = own }, { __index = getfenv() })
local Life = luau.load(fs.readFile("src/shared/WorldLife.luau"), { environment = environment })()

local calm, strong = Life.drift(Vector3.zero), Life.drift(Vector3.new(21, 9, 5))
assert(calm.Magnitude > 0, "Some dust moves without any wind")
assert(strong.Magnitude > calm.Magnitude and strong.Y == 0, "More wind is faster, and dust stays on the ground")
assert(strong.X > 0 and math.abs(strong.Z / strong.X - 5 / 21) < 0.01, "Dust goes where the wind goes")

local windy, still = 0, 0
for x = 0, 40 do
	for z = 0, 40 do
		local at = Vector3.new(x * 200, 0, z * 200)
		local gust = Life.gust(at, strong, 0)
		assert(gust >= 0 and gust <= 1, `A gust is a share, not {gust}`)
		windy += if gust > 0 then 1 else 0
		still += if gust == 0 then 1 else 0
		local later = Life.gust(at + strong * 10, strong, 10)
		assert(math.abs(gust - later) < 0.01, "The same gust comes downwind later")
	end
end
assert(windy > 0 and still > 0, "There is calm ground between gusts")

assert(Life.isOpen(Vector3.new(0, 1, 0), -100), "Dust blows over flat ground")
assert(not Life.isOpen(Vector3.new(0.7, 0.7, 0), -100), "No dust comes out of a cliff")
assert(not Life.isOpen(Vector3.new(0, 1, 0), 400), "No dust on a ledge high above the camera")

-- The stands of the stadium go from about 340 studs high up to 885, under the roof at 1,075.
for _, share in { 0, 0.3, 0.5, 0.8, 1 } do
	local seat = Life.seat(share, share, share)
	assert(seat.Y > 340 and seat.Y < 1000, `A seat is {seat.Y} studs high`)
	assert(seat.Z > 0 and math.abs(seat.X) < 510, "A seat is behind the wall and inside its own piece of the stands")
end
print("ok: gusts travel with the wind, and flashes come from the seats")
