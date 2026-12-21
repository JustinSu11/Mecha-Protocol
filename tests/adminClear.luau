--!strict
-- The ADMIN button never covers the match lines, the clock or a squad. A playtest found it on top of the clock on a PC
-- and of the friendly squad on a phone (HANDOFF D144), so it stays out of the top strip: it goes 10 below what is in
-- its way, never beside it.
local ScreenFit = require("../src/shared/ScreenFit")

local admin = { x = 12, y = 12, width = 96, height = 44 }
-- The match lines on a 750 wide phone, from the handoff's measured layout: 172 wide and 82 high, 10 from the left.
local lines = { x = 10, y = 8, width = 172, height = 82 }
local squads = { x = 200, y = 8, width = 350, height = 40 }
assert(ScreenFit.below(admin, { lines, squads }, 10) == 100, "below the match lines")

-- With everything in the middle of a PC screen, ADMIN stays in its corner.
assert(ScreenFit.below(admin, { { x = 500, y = 12, width = 300, height = 90 } }, 10) == 12, "in the corner")
assert(ScreenFit.below(admin, {}, 10) == 12, "without a match")

-- Squads nearly as wide as the screen, with the match lines under them, in either order.
local wide = { x = 10, y = 8, width = 700, height = 40 }
local under = { x = 10, y = 60, width = 172, height = 60 }
assert(ScreenFit.below(admin, { wide, under }, 10) == 130, "below both")
assert(ScreenFit.below(admin, { under, wide }, 10) == 130, "below both, listed the other way around")
