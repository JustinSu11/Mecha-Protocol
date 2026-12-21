--!strict
-- The ADMIN button never covers the match plate. On a phone held sideways the plate moves to the top left during a
-- fight, and a playtest found ADMIN on top of the time and the squads left. It sits 10 to the right of the plate, level
-- with its top, or below the plate when the right side has no room.
local ScreenFit = require("../src/shared/ScreenFit")

local admin = { x = 12, y = 12, width = 96, height = 44 }
-- The plate on a 750 wide phone, from the handoff's measured layout: 172 wide and 82 high, 10 from the left.
local plate = { x = 10, y = 8, width = 172, height = 82 }
local x, y = ScreenFit.clearOf(admin, plate, 746, 10)
assert(x == 192 and y == 8, `beside the plate: got {x}, {y}`)

-- With the plate in the middle of a PC screen, ADMIN stays in its corner.
x, y = ScreenFit.clearOf(admin, { x = 500, y = 12, width = 300, height = 90 }, 1280, 10)
assert(x == 12 and y == 12, `in the corner: got {x}, {y}`)

-- No plate, no move.
x, y = ScreenFit.clearOf(admin, nil, 746, 10)
assert(x == 12 and y == 12, "without a plate")

-- A plate nearly as wide as the screen: ADMIN goes below it, 10 under its bottom.
x, y = ScreenFit.clearOf(admin, { x = 10, y = 8, width = 700, height = 82 }, 746, 10)
assert(x == 12 and y == 100, `below the plate: got {x}, {y}`)
