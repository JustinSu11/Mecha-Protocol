--!strict
-- The ADMIN button never covers the match lines, the clock, a squad or a button at the edge. Playtests found it on the
-- clock on a PC, on the friendly squad on a phone (HANDOFF D144), and on Daily on a phone (HANDOFF D147).
local ScreenFit = require("../src/shared/ScreenFit")

type Box = ScreenFit.Box
local admin: Box = { x = 12, y = 12, width = 96, height = 44 }

local function check(name: string, blockers: { Box }, width: number, height: number): (number, number)
	-- The left thumb steers in the lowest 96 pixels of a phone.
	local x, y = ScreenFit.free(admin, blockers, height - 96, 8)
	assert(x >= 0 and x + admin.width <= width and y >= 0 and y + admin.height <= height - 96, `{name}: on the screen`)
	for at, blocker in blockers do
		local apart = x >= blocker.x + blocker.width
			or blocker.x >= x + admin.width
			or y >= blocker.y + blocker.height
			or blocker.y >= y + admin.height
		assert(apart, `{name}: covers {at} from {x}, {y}`)
	end
	return x, y
end

-- A fight on a 750 wide phone, from the handoff's measured layout: the match lines at the top left and the squads in
-- the middle.
local lines, squads = { x = 10, y = 8, width = 172, height = 82 }, { x = 200, y = 8, width = 350, height = 40 }
check("a fight on a phone", { lines, squads }, 750, 338)

-- The hangar on the phone of the playtest, 668 by 308: four buttons down the left edge and the next match in the middle.
local phone: { Box } = { { x = 283, y = 0, width = 105, height = 28 }, { x = 260, y = 28, width = 150, height = 66 } }
for at = 0, 3 do
	table.insert(phone, { x = 10, y = 2 + at * 46, width = 150, height = 44 })
end
check("the hangar on a phone", phone, 668, 308)

-- The hangar on a PC, where the buttons start lower: it stays in its corner.
local pc: { Box } = { { x = 500, y = 0, width = 300, height = 90 } }
for at = 0, 3 do
	table.insert(pc, { x = 10, y = 188 + at * 50, width = 150, height = 44 })
end
local x, y = check("the hangar on a PC", pc, 1280, 720)
assert(x == 12 and y == 12, `in the corner: got {x}, {y}`)
x, y = check("nothing in the way", {}, 750, 338)
assert(x == 12 and y == 12, "in the corner without anything")

-- Lines under squads nearly as wide as the screen, in either order.
local wide, under = { x = 10, y = 8, width = 700, height = 40 }, { x = 10, y = 60, width = 172, height = 60 }
check("wide squads", { wide, under }, 750, 338)
check("wide squads, listed the other way around", { under, wide }, 750, 338)
