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

-- One tag of a phone, 60 by 39 pixels, on a screen 750 wide. A phone held sideways had its weapon pictures over the names
-- of mechs above the crosshair in a playtest: they were at 309 to 543 across and 62 to 125 down.
local lines = { x = 225, y = 20, width = 300, height = 34 }
local pictures = { x = 309, y = 62, width = 234, height = 63 }
local function place(x: number, top: number, middle: number): (number, number)
	return TagPlace.over(x, top, middle, 60, 39, 750, { lines, pictures })
end
local left, y = place(100, 200, 260)
assert(left == 70 and y == 161, "A tag hangs over the middle of its mech, and its lower edge is at the mech's top")
for x = 0, 750, 10 do
	for top = -300, 380, 5 do
		for tall = 5, 400, 25 do
			local middle = top + tall / 2
			if middle < 0 then
				continue
			end
			local where = `mech at {x}, {top} to {top + tall}`
			left, y = place(x, top, middle)
			assert(left >= 0 and left + 60 <= 750 and y >= 0, `The tag is cut off: {where}`)
			assert(math.abs(left + 30 - x) <= 30, `The tag went to the side: {where}`)
			assert(y <= middle, `The tag lost its mech: {where}`)
			-- A mech whose middle is behind the pictures is hidden by them itself.
			if middle < 130 then
				continue
			end
			local tag = { x = left, y = y, width = 60, height = 39 }
			assert(not covers(tag, lines) and not covers(tag, pictures), `Something covers the tag: {where}`)
		end
	end
end
-- A mech beside or above the screen has no tag on it.
for _, mech in { { -20, 100, 150 }, { 770, 100, 150 }, { 300, -200, -10 } } do
	left, y = place(mech[1], mech[2], mech[3])
	assert(left + 60 < 60 or left > 690 or y + 39 < 0, "A mech off the screen has a tag on it")
end
print("ok: tags stay apart, on their mechs and clear of the top of the screen")
