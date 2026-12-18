local Thaw = require("../src/shared/Thaw")

-- Plays a thaw at 60 frames a second and returns how long the windows stay covered. `arrivals` are the moments at
-- which pieces of the arena arrive, in seconds after the server cleared its windows.
local function covered(arrivals: { number }): number
	local clock, last = 0, 0
	while true do
		for _, at in arrivals do
			if at <= clock then
				last = math.max(last, at)
			end
		end
		if Thaw.isOver(clock, clock - last) then
			return clock
		end
		clock += 1 / 60
	end
end

assert(covered({}) < 0.6, "Without late pieces the windows clear soon")
-- Measured in Studio: the last piece came about a second after the server started to clear its windows.
local late = covered({ 0.2, 0.5, 0.8, 1.01 })
assert(late > 1.01 and late < 1.6, `The windows cleared after {late} seconds`)
-- Pieces that never stop arriving can't hold the windows for good. A break lasts at least 10 seconds.
local endless: { number } = {}
for at = 1, 200 do
	endless[at] = at / 10
end
assert(math.abs(covered(endless) - Thaw.LONGEST) < 0.1, "A slow connection has to see out in the end")
print("ok: windows wait for the arena, but never for long")
