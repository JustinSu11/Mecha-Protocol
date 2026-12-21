--!strict
-- The energy percent beside the aim mark stays on the screen. On a PC with the mouse at the right edge or past it, it
-- went off the screen in a playtest.
local ScreenFit = require("../src/shared/ScreenFit")

-- A readout 44 wide that wants to sit 49 to the right of the mark, on a screen 684 wide, 4 from each edge.
local function left(at: number): number
	return at + ScreenFit.offset(at, 49, 44, 684, 4)
end
-- In the middle it sits where it wants.
assert(left(300) == 349, "the readout moves when it fits")
-- Near or past the right edge, its right end stays 4 inside.
for _, at in { 640, 684, 900 } do
	assert(left(at) + 44 == 680, `the readout leaves the screen with the mark at {at}`)
end
-- Past the left edge, its left end stays 4 inside.
assert(left(-200) == 4, "the readout leaves the screen at the left")
-- A screen too small for it keeps it at the left edge rather than failing.
assert(ScreenFit.offset(10, 49, 44, 30, 4) == -6, "a tiny screen")
