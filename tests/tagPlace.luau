--!strict
-- Tags over squadmates that stand close together stay readable.
local TagPlace = require("../src/shared/TagPlace")

local function box(x: number, y: number): { x: number, y: number, width: number, height: number }
	return { x = x, y = y, width = 84, height = 40 }
end
local function covers(one: typeof(box(0, 0)), other: typeof(box(0, 0))): boolean
	return one.x < other.x + other.width
		and other.x < one.x + one.width
		and one.y < other.y + other.height
		and other.y < one.y + one.height
end

local apart = { box(0, 100), box(200, 100) }
TagPlace.stack(apart)
assert(apart[1].y == 100 and apart[2].y == 100, "Tags that don't touch have to stay over their mechs")

-- A whole squad in a row, seen from behind, and a crowd of spotted enemies at any distance.
for count = 2, 12 do
	local tags = {}
	for index = 1, count do
		table.insert(tags, box(300 + (index * 37) % 90, 200 + (index * 23) % 50))
	end
	local x, y = tags[1].x, tags[1].y
	TagPlace.stack(tags)
	assert(tags[1].x == x and tags[1].y == y, "The closest mech's tag has to stay where it is")
	for one = 1, count do
		for other = one + 1, count do
			assert(not covers(tags[one], tags[other]), `Of {count} tags, {one} and {other} cover each other`)
		end
	end
end
print("ok: tags stay apart")
